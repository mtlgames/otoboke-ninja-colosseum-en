"""LZSS blocks of Otoboke Ninja Colosseum (game routine $81:860A; docs/re/compression.md).

Block in ROM: u16 n | u32 unpacked size | LZSS stream (n counts the u32 and the stream). Game pointers aim at the u32.
Stream: Okumura LZSS, 4096-byte zero-filled ring, write position starts at $FEE, flag bits LSB first (1 = literal),
match = pos low | pos high<<4 | (len-3), length 3-18. A block never crosses a 32 KB bank.

    python -X utf8 tools/lzss.py extract [--out work/blocks]    every block to <bank><addr>.bin + index.tsv
    python -X utf8 tools/lzss.py --selftest                     round trip over every block; docs/re/graphics.tsv names real blocks
"""
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROM = ROOT / "rom/Otoboke Ninja Colosseum (Japan).sfc"


def off(cpu):
    return (cpu & 0x7F0000) >> 1 | cpu & 0x7FFF


def cpu(o):
    return 0x800000 | (o >> 15) << 16 | 0x8000 | o & 0x7FFF


def decompress(rom, at):
    """Block whose u32 size field is at file offset `at`; returns its unpacked bytes, ValueError when it isn't one."""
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
    short = at == 0x0A03C6 and len(out) == 1524  # $94:83C6 (2048 bytes) is cut off in the original ROM
    if y != end or len(out) != size and not short:
        raise ValueError(f"bad block at {at:06X}: {len(out)}/{size} bytes, stream end {y:06X} expected {end:06X}")
    return bytes(out)


def compress(data):
    """Whole block (u16 n, u32 size, stream), greedy with one-step lazy matching."""
    buf = bytes(0xFEE) + data  # the zeroed ring in front of the data: position p of buf sits in ring slot p & $FFF
    index, stream, items = {}, bytearray(), []
    n = len(buf)

    def add(p):
        index.setdefault(buf[p:p + 3], []).append(p)

    add(0xFEE - 18)  # shortcut: one position of the zero prefix is enough, a run of zeros copies itself onward

    def best(p):
        found = (0, 0)
        limit = min(18, n - p)
        if limit < 3:
            return found
        for q in reversed(index.get(buf[p:p + 3], ())):
            if p - q > 4096 - 18:
                break
            k = 3
            while k < limit and buf[q + k] == buf[p + k]:
                k += 1
            if k > found[0]:
                found = (k, q)
                if k == limit:
                    break
        return found

    p = 0xFEE
    while p < n:
        length, q = best(p)
        add(p)
        if length >= 3 and length < 18 and best(p + 1)[0] > length:
            length = 0
        if length >= 3:
            items.append(bytes([q & 0xFF, (q >> 4) & 0xF0 | length - 3]))
            for k in range(1, length):
                add(p + k)
            p += length
        else:
            items.append(buf[p:p + 1])
            p += 1
    for i in range(0, len(items), 8):
        group = items[i:i + 8]
        stream.append(sum(1 << b for b, it in enumerate(group) if len(it) == 1))
        stream += b"".join(group)
    return (len(stream) + 4).to_bytes(2, "little") + len(data).to_bytes(4, "little") + bytes(stream)


def blocks(rom):
    """[(offset of the u32, compressed n, unpacked bytes)]: a scan for blocks that decode exactly, not only those
    the code names, since most are reached through pointer tables."""
    found, o = [], 0
    while o < len(rom) - 8:
        size = int.from_bytes(rom[o + 2:o + 6], "little")
        n = int.from_bytes(rom[o:o + 2], "little")
        if n > 8 and 32 <= size <= 0x10000 and size >= n * 0.8 - 8:
            try:
                data = decompress(rom, o + 2)
            except ValueError:
                pass
            else:
                found.append((o + 2, n, data))
                o += 2 + n
                continue
        o += 1
    return found


def main():
    rom = ROM.read_bytes()
    found = blocks(rom)
    if sys.argv[1:] == ["--selftest"]:
        assert len(found) == 152, len(found)
        with ProcessPoolExecutor(4) as pool:
            packed = list(pool.map(compress, [data for _, _, data in found], chunksize=4))
        for (at, _, data), p in zip(found, packed):
            assert decompress(p, 2) == data, f"{at:06X}"
        # every survey row names real blocks
        known = {f"{cpu(at):06X}" for at, _, _ in found}
        rows = (ROOT / "docs/re/graphics.tsv").read_text(encoding="utf-8").splitlines()
        for row in rows[1:]:
            cols = row.split("\t")
            assert len(cols) == len(rows[0].split("\t")), row
            assert set(cols[1].split()) <= known, row
        print(f"{len(found)} blocks round-trip, packed {sum(n for _, n, _ in found)} bytes originally, "
              f"{sum(len(p) - 2 for p in packed)} by compress(); {len(rows) - 1} survey rows ok")
        return
    out = Path(sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else ROOT / "work/blocks")
    out.mkdir(parents=True, exist_ok=True)
    # pointer immediates and 3-byte table entries that name each block
    rows = ["cpu\toffset\tpacked\tunpacked\trefs"]
    for at, n, data in found:
        a = cpu(at)
        (out / f"{a:06X}.bin").write_bytes(data)
        lo, bank = (a & 0xFFFF).to_bytes(2, "little"), a >> 16
        refs = [cpu(m.start()) for m in re.finditer(re.escape(b"\xA2" + lo + bytes([0xA9, bank])), rom)]
        refs += [cpu(m.start()) for m in re.finditer(re.escape(bytes([0xA9, bank, 0xA2]) + lo), rom)]
        refs += [cpu(m.start()) for m in re.finditer(re.escape(lo + bytes([bank])), rom)]
        rows.append(f"{a:06X}\t{at:06X}\t{n}\t{len(data)}\t{' '.join(f'{r:06X}' for r in refs)}")
    (out / "index.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(found)} blocks -> {out}")


if __name__ == "__main__":
    main()
