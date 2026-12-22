"""Story captions from text: typeset `en` of script/text.tsv with gfx/font8.txt into new tile strips and placement tables.

    python -X utf8 tools/captions.py    list each caption with its width in pixels; exit 1 if one doesn't fit

A caption is one line of 8x8 tiles, centred on the screen (tables: docs/re/text.md). Budget: MAX_PX pixels a line, and the
strips of one block share its tiles.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import lzss  # noqa: E402
from gfxtext import GFX, ROOT, put, tsv  # noqa: E402

MAX_PX = 240  # 30 of the 32 columns: the outer ones may hide behind a TV's edge
SPACE = 3

# block: (table, entries, first strip tile, tiles that the game uploads, (ink, shadow) colour in the scene's palette, 0 =
# none). The tile that clears a line stays blank: 15 for table 98 (the game's own), 0 for table 81 (FILLS).
BLOCKS = {0x99CAAB: ("98", range(1, 7), 16, 256, (2, 3)), 0x99ED40: ("98", range(8, 16), 16, 256, (3, 2)),
          0x90D26F: ("81", range(0, 2), 1, 128, (2, 0)), 0x90D2FD: ("81", range(2, 7), 1, 128, (3, 2)),
          0x90D4C1: ("81", range(7, 12), 1, 128, (3, 2)), 0x90D754: ("81", range(12, 14), 1, 128, (3, 2))}
TABLE98, TABLE81, FILLS = 0x988648, 0x81A6A8, 0x81A654
COVERS = {"cap98_10": "cap98_09", "cap98_14": "cap98_13",  # the game doesn't clear the line between these
          "cap81_05": "cap81_04", "cap81_06": "cap81_05", "cap81_08": "cap81_07"}
SECOND_LINE = {"cap81_09"}  # Japanese: behind cap81_08 on the same line


def font(path=GFX / "font8.txt"):
    glyphs = {" ": ["." * SPACE] * 8}
    for block in path.read_text(encoding="utf-8").rstrip("\n").split("\n\n"):
        chars, *rows = [line.split() for line in block.split("\n")]
        if len(rows) != 8 or any(len(r) != len(chars) for r in rows):
            raise ValueError(f"font8.txt: block {''.join(chars)} is not 8 rows of {len(chars)} glyphs")
        for i, c in enumerate(chars):
            glyphs[c] = [r[i] for r in rows]
            if c == " " or len({len(r) for r in glyphs[c]}) != 1:
                raise ValueError(f"font8.txt: glyph {c}: rows differ in width")
    return glyphs


FONT = font()


def width(s):
    """Pixels of a line, without the empty column behind the last glyph."""
    for c in s:
        if c not in FONT:
            raise ValueError(f"no glyph for {c!r} in {s!r}")
    return sum(len(FONT[c][0]) + 1 for c in s) - 1


def ink(s):
    """{(x, y)} of the lit pixels."""
    out, at = set(), 0
    for c in s:
        out |= {(at + x, y) for y, row in enumerate(FONT[c]) for x, v in enumerate(row) if v == "#"}
        at += len(FONT[c][0]) + 1
    return out


def layout(lines):
    """{id: (first column, number of tiles)}: centred, widened to cover the line it replaces."""
    out = {}
    for name, s in sorted(lines.items()):
        x = 128 - width(s) // 2
        lo, hi = x // 8, (x + width(s)) // 8 + 1  # + 1 pixel of shadow
        if name in COVERS:
            col, n = out[COVERS[name]]
            lo, hi = min(lo, col), max(hi, col + n)
        out[name] = lo, hi - lo
    return out


def captions(rom, lines):
    """({cpu address: bytes} to patch, {block: unpacked bytes}) for {id: English}; a block is all English or untouched."""
    place, patches, blocks = layout(lines), {}, {}
    for block, (table, entries, tile, tiles, (bright, shade)) in BLOCKS.items():
        names = [f"cap{table}_{n:02d}" for n in entries]
        if not any(n in lines for n in names):
            continue
        if missing := [n for n in names if n not in lines]:
            raise ValueError(f"captions {' '.join(missing)} have no English, but others of their block do")
        data = bytearray(tiles * 16)
        for n, name in zip(entries, names):
            if width(lines[name]) > MAX_PX:
                raise ValueError(f"{name}: {width(lines[name])} pixels, more than {MAX_PX}: {lines[name]}")
            col, size = place[name]
            if tile + size > tiles:
                raise ValueError(f"{name}: block {block:06X} is full, shorten its captions by {tile + size - tiles} tiles")
            x0 = 128 - width(lines[name]) // 2 - col * 8
            lit = {(x + x0, y) for x, y in ink(lines[name])}
            dark = {(x + 1, y + d) for x, y in lit for d in (0, 1)} - lit
            for t in range(size):
                put(data, 2, tile + t, [bright if (t * 8 + x, y) in lit else shade if (t * 8 + x, y) in dark
                                        else 0 for y in range(8) for x in range(8)])
            if table == "98":
                at = TABLE98 + 4 * n
                patches[at] = bytes([tile, size, col])
            else:
                at = TABLE81 + 5 * n
                y = 22 * 8 if name in SECOND_LINE else rom[lzss.off(at) + 1]
                patches[at] = bytes([col * 8, y, size]) + (0x3C00 | tile).to_bytes(2, "little")
            tile += size
        blocks[block] = bytes(data)
        if table == "81":  # one fill word per cutscene, in the order of the entries
            order = [b for b, v in BLOCKS.items() if v[0] == "81"].index(block)
            patches[FILLS + 2 * order] = b"\x00\x1C"
    return patches, blocks


def english():
    return {r["id"]: r["en"] for r in tsv(ROOT / "script/text.tsv") if r["box"] == "caption" and r["en"]}


def main():
    lines = english()
    for name, s in lines.items():
        print(f"{name}\t{width(s)}\t{s}")
    captions(lzss.ROM.read_bytes(), lines)


if __name__ == "__main__":
    main()
