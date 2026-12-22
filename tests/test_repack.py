"""Unpack everything, repack it with no edits: the original ROM comes back, in place and through the pointer writer."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import lzss  # noqa: E402
from repack import repack  # noqa: E402


@pytest.fixture(scope="module")
def rom():
    if not lzss.ROM.is_file():
        pytest.skip("needs the ROM in rom/")
    return lzss.ROM.read_bytes()


@pytest.fixture(scope="module")
def unpacked(rom):
    return {a: lzss.unpack(rom, a) for a in lzss.blocks()}


def test_identity(rom, unpacked):
    assert len(unpacked) == 152
    assert repack(rom, unpacked) == rom


def test_moved_blocks_follow_their_pointers(rom, unpacked):
    known = lzss.blocks()
    used = {a: d for a, d in unpacked.items() if known[a]}
    out = repack(rom, used, move_all=True)
    assert len(out) == 0x200000 and out[0x7FD7] == 0x0B
    changed = {o for o in range(len(rom)) if out[o] != rom[o]}
    for a, data in used.items():
        for addr_at, bank_at in known[a]:
            o, b = lzss.off(addr_at), lzss.off(bank_at)
            new = out[b] << 16 | int.from_bytes(out[o:o + 2], "little")
            assert new >> 16 in range(0xA0, 0xC0)
            assert lzss.decompress(out, lzss.off(new), cut=a == lzss.CUT) == data, f"{a:06X}"
            changed -= {o, o + 1, b}
        start = lzss.off(a) - 2
        changed -= set(range(start, start + 2 + int.from_bytes(rom[start:start + 2], "little")))
    assert changed <= {0x7FD7, 0x7FDC, 0x7FDD, 0x7FDE, 0x7FDF}  # size byte and checksum


def test_grown_block_moves_and_the_rest_stays(rom, unpacked):
    a = 0x99CAAB  # intro captions
    noise = bytes((i * i >> 3) & 0xFF for i in range(len(unpacked[a])))
    out = repack(rom, {a: noise})
    (addr_at, bank_at), = lzss.blocks()[a]
    assert out[lzss.off(bank_at)] == 0xA0
    assert lzss.decompress(out, 0x100002) == noise


def test_block_without_pointer_cannot_move(rom, unpacked):
    a = next(a for a, refs in lzss.blocks().items() if not refs)
    with pytest.raises(ValueError):
        repack(rom, {a: bytes(range(256)) * 128})
