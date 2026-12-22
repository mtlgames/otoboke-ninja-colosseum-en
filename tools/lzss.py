"""LZSS blocks of Otoboke Ninja Colosseum (game routine $81:860A; docs/re/compression.md).

Block in ROM: u16 n | u32 unpacked size | LZSS stream (n counts the u32 and the stream). Game pointers aim at the u32.
Stream: Okumura LZSS, 4096-byte zero-filled ring, write position starts at $FEE, flag bits LSB first (1 = literal),
match = pos low | pos high<<4 | (len-3), length 3-18. A block never crosses a 32 KB bank.

    python -X utf8 tools/lzss.py extract [--out work/blocks]    every block to <bank><addr>.bin + index.tsv
    python -X utf8 tools/lzss.py map                            scan the ROM again and rewrite tools/blocks.tsv
    python -X utf8 tools/lzss.py --selftest                     blocks.tsv matches a fresh scan, every block packs back to
                                                                its original bytes, docs/re/graphics.tsv names real blocks
"""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "rom/Otoboke Ninja Colosseum (Japan).sfc"
MAP = ROOT / "tools/blocks.tsv"  # cpu address of each block and the pointers that name it: "<addr16 at>/<bank byte at>"
TABLES = ((0x898000, 17), (0x948000, 16), (0x94B658, 41), (0x84A891, 8))  # 3-byte pointers (addr16, bank): address, count
CUT = 0x9483C6  # this block is cut off in the original ROM: 1524 bytes come out, its size field says 2048
CUT_SIZE = 2048


def off(cpu):
    return (cpu & 0x7F0000) >> 1 | cpu & 0x7FFF


def cpu(o):
    return 0x800000 | (o >> 15) << 16 | 0x8000 | o & 0x7FFF


def decompress(rom, at, cut=False):
    """Block whose u32 size field is at file offset `at`; returns its unpacked bytes, ValueError when it isn't one.
    cut: accept a stream that ends before the stated size."""
    n = int.from_bytes(rom[at - 2:at], "little")
    size = int.from_bytes(rom[at:at + 4], "little")
    end = at + n
    if not (4 < n and 0 < size <= 0x10000 and end <= (at | 0x7FFF) + 1):
        raise ValueError(f"no block at {at:06X}")
    ring, r, out, y, flags = bytearray(4096), 0xFEE, bytearray(), at + 4, 0
    while len(out) < size:
        flags >>= 1
        if not flags & 0x100:
            if y >= end:
                break
            flags = rom[y] | 0xFF00
            y += 1
        if y + (not flags & 1) >= end:
            break
        if flags & 1:
            chunk = rom[y:y + 1]
            y += 1
            out += chunk
            ring[r] = chunk[0]
            r = (r + 1) & 0xFFF
        else:
            pos, length = rom[y] | (rom[y + 1] & 0xF0) << 4, (rom[y + 1] & 15) + 3
            y += 2
            for k in range(length):
                c = ring[(pos + k) & 0xFFF]
                out.append(c)
                ring[r] = c
                r = (r + 1) & 0xFFF
    if y != end or len(out) != size and not cut:
        raise ValueError(f"bad block at {at:06X}: {len(out)}/{size} bytes, stream end {y:06X} expected {end:06X}")
    return bytes(out)


def compress(data, size=None):
    """Whole block (u16 n, u32 size, stream). A port of the encoder in Okumura's LZSS.C (1989), binary search tree
    included: which of several equal matches it picks decides the bytes, and this gives the original ones for every
    block. size: only for CUT, whose size field is larger than its data."""
    N, F, NIL = 4096, 18, 4096
    text = bytearray(N + F - 1)
    left, right, parent = [NIL] * (N + 1), [NIL] * (N + 257), [NIL] * (N + 1)

    def replace(old, new):
        """Hang node `new` where `old` was."""
        up = parent[old]
        parent[new] = up
        if right[up] == old:
            right[up] = new
        else:
            left[up] = new
        parent[old] = NIL

    def insert(r):
        """Add the string at r to the tree; returns (position, length) of its longest match."""
        key = bytes(text[r:r + F])
        diff, p, pos, length = 1, N + 1 + key[0], 0, 0
        left[r] = right[r] = NIL
        while True:
            side = right if diff >= 0 else left
            if side[p] == NIL:
                side[p] = r
                parent[r] = p
                return pos, length
            p = side[p]
            i, diff = 1, 0
            while i < F:
                diff = key[i] - text[p + i]
                if diff:
                    break
                i += 1
            if i > length:
                pos, length = p, i
                if i == F:
                    break
        left[r], right[r] = left[p], right[p]
        parent[left[p]] = parent[right[p]] = r
        replace(p, r)
        return pos, length

    def delete(p):
        if parent[p] == NIL:
            return
        if right[p] == NIL:
            q = left[p]
        elif left[p] == NIL:
            q = right[p]
        else:
            q = left[p]
            if right[q] != NIL:
                while right[q] != NIL:
                    q = right[q]
                right[parent[q]] = left[q]
                parent[left[q]] = parent[q]
                left[q] = left[p]
                parent[left[p]] = q
            right[q] = right[p]
            parent[right[p]] = q
        replace(p, q)

    s, r, read, ahead = 0, N - F, min(F, len(data)), min(F, len(data))
    text[r:r + ahead] = data[:ahead]
    for i in range(1, F + 1):
        insert(r - i)
    pos, length = insert(r)
    items = []
    while ahead:
        length = min(length, ahead)
        if length < 3:
            length = 1
            items.append(bytes([text[r]]))
        else:
            items.append(bytes([pos & 0xFF, pos >> 4 & 0xF0 | length - 3]))
        for _ in range(length):
            delete(s)
            if read < len(data):
                text[s] = data[read]
                if s < F - 1:
                    text[s + N] = data[read]
                read += 1
            else:
                ahead -= 1
            s, r = (s + 1) % N, (r + 1) % N
            if ahead:
                pos, length = insert(r)
    stream = bytearray()
    for i in range(0, len(items), 8):
        group = items[i:i + 8]
        stream.append(sum(1 << b for b, it in enumerate(group) if len(it) == 1))
        stream += b"".join(group)
    return (len(stream) + 4).to_bytes(2, "little") + (size or len(data)).to_bytes(4, "little") + bytes(stream)


def scan(rom):
    """[(offset of the u32, packed size n)]: every place that decodes exactly, not only those the code names (~10 s)."""
    found, o = [], 0
    while o < len(rom) - 8:
        size = int.from_bytes(rom[o + 2:o + 6], "little")
        n = int.from_bytes(rom[o:o + 2], "little")
        if n > 8 and 32 <= size <= 0x10000 and size >= n * 0.8 - 8:
            try:
                decompress(rom, o + 2, cut=o + 2 == off(CUT))
            except ValueError:
                pass
            else:
                found.append((o + 2, n))
                o += 2 + n
                continue
        o += 1
    return found


def make_map(rom):
    """blocks.tsv as text. A pointer is an immediate pair (LDX #addr, LDA #bank, either order) or an entry of TABLES."""
    entries = [off(t) + 3 * i for t, count in TABLES for i in range(count)]
    rows = ["cpu\tpointers"]
    for at, _ in scan(rom):
        a = cpu(at)
        lo, bank = (a & 0xFFFF).to_bytes(2, "little"), bytes([a >> 16])
        refs = [(m.start() + 1, m.start() + 4) for m in re.finditer(re.escape(b"\xA2" + lo + b"\xA9" + bank), rom)]
        refs += [(m.start() + 3, m.start() + 1) for m in re.finditer(re.escape(b"\xA9" + bank + b"\xA2" + lo), rom)]
        refs += [(e, e + 2) for e in entries if rom[e:e + 3] == lo + bank]
        rows.append(f"{a:06X}\t{' '.join(f'{cpu(x):06X}/{cpu(b):06X}' for x, b in refs) or '-'}")
    return "\n".join(rows) + "\n"


def blocks():
    """{cpu address: [(cpu address of the addr16, cpu address of the bank byte)]} from blocks.tsv."""
    rows = [line.split("\t") for line in MAP.read_text(encoding="utf-8").splitlines()[1:]]
    return {int(a, 16): [tuple(int(x, 16) for x in p.split("/")) for p in refs.split() if p != "-"] for a, refs in rows}


def unpack(rom, a):
    """Unpacked bytes of the block at cpu address a."""
    return decompress(rom, off(a), cut=a == CUT)


def pack(item):
    """(cpu address, unpacked bytes) -> whole packed block."""
    a, data = item
    return compress(data, CUT_SIZE if a == CUT else None)


def pack_many(items):
    """pack() over a list, in parallel when it pays off."""
    if len(items) < 4:
        return [pack(i) for i in items]
    with ProcessPoolExecutor(8) as pool:
        return list(pool.map(pack, items))


def main():
    rom = ROM.read_bytes()
    if sys.argv[1:] == ["map"]:
        MAP.write_text(make_map(rom), encoding="utf-8", newline="\n")
        print(f"{len(blocks())} blocks -> {MAP}")
        return
    known = blocks()
    data = {a: unpack(rom, a) for a in known}
    if sys.argv[1:] == ["--selftest"]:
        assert len(known) == 152, len(known)
        assert MAP.read_text(encoding="utf-8") == make_map(rom), "tools/blocks.tsv is out of date: run `lzss.py map`"
        for a, p in zip(data, pack_many(list(data.items()))):
            assert p == rom[off(a) - 2:off(a) - 2 + len(p)], f"{a:06X} packs differently"
            assert len(p) == int.from_bytes(p[:2], "little") + 2, f"{a:06X}"
        # every survey row names real blocks
        rows = (ROOT / "docs/re/graphics.tsv").read_text(encoding="utf-8").splitlines()
        for row in rows[1:]:
            cols = row.split("\t")
            assert len(cols) == len(rows[0].split("\t")), row
            assert {int(c, 16) for c in cols[1].split()} <= set(known), row
        print(f"{len(known)} blocks pack back byte for byte; {len(rows) - 1} survey rows ok")
        return
    out = Path(sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else ROOT / "work/blocks")
    out.mkdir(parents=True, exist_ok=True)
    rows = ["cpu\toffset\tpacked\tunpacked\tpointers"]
    for a, refs in known.items():
        o = off(a)
        (out / f"{a:06X}.bin").write_bytes(data[a])
        rows.append(f"{a:06X}\t{o:06X}\t{int.from_bytes(rom[o - 2:o], 'little')}\t{len(data[a])}\t"
                    f"{' '.join(f'{x:06X}/{b:06X}' for x, b in refs) or '-'}")
    (out / "index.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(known)} blocks -> {out}")


if __name__ == "__main__":
    main()
