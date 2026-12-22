"""Put edited blocks back into the ROM: in place when they fit, else in an expansion bank with their pointers rewritten.

    python -X utf8 tools/repack.py --move-all build/moved.sfc    test ROM: every block in $A0-$BF, the old copies blanked
                                                                 (its scenes must look like the original's)
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import lzss  # noqa: E402
from bps import snes_checksum  # noqa: E402

BANK = 0x8000
SIZE = 0x200000  # expanded: 2 MiB, banks $A0-$BF are new


def repack(rom, edits, move_all=False):
    """New ROM image with each block of `edits` ({cpu address: unpacked bytes}) packed into it.

    Old copies are blanked first, so a block that is not written back shows up at once. The ROM grows to 2 MiB only
    when a block moves."""
    known, out, end = lzss.blocks(), bytearray(rom), len(rom)
    for a, packed in zip(edits, lzss.pack_many(list(edits.items()))):
        start = lzss.off(a) - 2
        room = int.from_bytes(rom[start:start + 2], "little") + 2
        out[start:start + room] = b"\xFF" * room
        if move_all or len(packed) > room:
            if not known[a]:
                raise ValueError(f"block {a:06X} has no pointer, so it can't move ({len(packed)} > {room} bytes)")
            if len(packed) > BANK:
                raise ValueError(f"block {a:06X} packs to {len(packed)} bytes, more than a bank")
            if end % BANK + len(packed) > BANK:
                end += -end % BANK
            if end + len(packed) > SIZE:
                raise ValueError("the expansion banks are full")
            if len(out) < SIZE:
                out += b"\xFF" * (SIZE - len(out))
                out[0x7FD7] = 0x0B  # header: 2 MiB
            start = end
            end += len(packed)
        out[start:start + len(packed)] = packed
        new = lzss.cpu(start + 2)
        for addr_at, bank_at in known[a]:
            out[lzss.off(addr_at):lzss.off(addr_at) + 2] = (new & 0xFFFF).to_bytes(2, "little")
            out[lzss.off(bank_at)] = new >> 16
    return snes_checksum(out)[0]


def main():
    if len(sys.argv) != 3 or sys.argv[1] != "--move-all":
        sys.exit(__doc__)
    rom = lzss.ROM.read_bytes()
    moved = repack(rom, {a: lzss.unpack(rom, a) for a, refs in lzss.blocks().items() if refs}, move_all=True)
    Path(sys.argv[2]).write_bytes(moved)
    print(f"{sys.argv[2]}: {len(moved)} bytes")


if __name__ == "__main__":
    main()
