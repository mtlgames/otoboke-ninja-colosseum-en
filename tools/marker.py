"""Marker build: every caption and every label shows its own id, at the full size of its box.

    python -X utf8 build.py --marker    -> build/otoboke_marker.sfc

A label's picture gets a frame on the last pixel of each piece and the region's name inside; captions run to the last pixel
their block leaves them. On screen: Japanese = text nobody extracted, a cut frame = a box measured wrong.
"""
import sys
from pathlib import Path

from PIL import Image

sys.path.append(str(Path(__file__).resolve().parent))
import captions  # noqa: E402
import gfxtext  # noqa: E402

FOX = "The quick brown fox jumps over the lazy dog. "
TORTURE = {  # every glyph once, double spaces too
    "cap98_12": "abcdefghijklmnopqrstuvwxyz  0123456789",
    "cap98_14": "ABCDEFGHIJKLMNOPQRSTUVWXYZ  AVATAR  jgpqy",
    "cap98_15": "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~",
}


def fill(start, px):
    s, rest = start, FOX * 3
    while captions.width(s + rest[0]) <= px:
        s, rest = s + rest[0], rest[1:]
    return s.rstrip()


def lines():
    out = {}
    for table, entries, tile, tiles, _ in captions.BLOCKS.values():
        room = tiles - tile
        for i, n in enumerate(entries):
            size = min(30, room // (len(entries) - i))
            name = f"cap{table}_{n:02d}"
            out[name] = TORTURE.get(name) or fill(f"[{name}] ", size * 8 - 9)
            room -= captions.layout(out)[name][1]
    return out


def colours(pal):
    """(ink, ground): the brightest and the darkest colour of a palette, 0 (transparent) aside."""
    by_light = sorted(range(1, len(pal)), key=lambda i: 3 * pal[i][0] + 6 * pal[i][1] + pal[i][2])
    return by_light[-1], by_light[0]


def picture(name, region, pal):
    im = Image.new("P", gfxtext.size(region))
    lit, dark = colours(pal[:1 << region.bpp])
    for n, p in enumerate(region.pieces):
        x0, y0, w, h = p.x * 8, p.y * 8, p.w * 8, p.h * 8
        im.paste(lit, (x0, y0, x0 + w, y0 + h))
        im.paste(dark, (x0 + 1, y0 + 1, x0 + w - 1, y0 + h - 1))
        x, y = 2, 2
        for c in (f"{n + 1}:" if len(region.pieces) > 1 else "") + name:
            glyph = captions.FONT[c]
            if x + len(glyph[0]) > w - 1:
                x, y = 2, y + 8
            if y + 8 > h:
                break
            for gy, row in enumerate(glyph):
                for gx, v in enumerate(row):
                    if v == "#":
                        im.putpixel((x0 + x + gx, y0 + y + gy), lit)
            x += len(glyph[0]) + 1
    return im


def pictures():
    pals = gfxtext.palettes()
    return {n: picture(n, r, pals[r.pal]) for n, r in gfxtext.english().items() if not n.startswith("cap")}
