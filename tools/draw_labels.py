"""Draw the English label pictures: work/gfx/jp/ (tools/gfxtext.py extract) and the fonts in fonts/ -> gfx/en/<region>.png.

    python -X utf8 tools/draw_labels.py                 write them all (then look at them: the game's own size is small)
    python -X utf8 tools/draw_labels.py --sheet OUT.png [ZOOM]    the pictures in gfx/en/ on one page

One function per region, run at the region's English canvas (gfxtext.english()). The wording is that of script/text.tsv.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.append(str(Path(__file__).resolve().parent))
import gfxtext  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "gfx/en"
LILITA, KNEWAVE, BANGERS = (ROOT / f"fonts/{n}-Regular.ttf" for n in ("LilitaOne", "Knewave", "Bangers"))
KEPT = {"title_logo", "wallpaper", "vs_digits"}  # Japanese logo (D10), numerals
BIG = 400  # size that glyphs are cut from before they are scaled down

ROUND = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1)]
DROP = [(1, 0), (2, 0), (0, 1), (1, 1), (2, 1)]  # the black edge of the original labels: right and below
FIRE = (11, 12, 13, 14)

TINY = {"P": "##. #.# ##. #.. #..", "F": "### #.. ##. #.. #..", "T": "### .#. .#. .#. .#.", "U": "#.# #.# #.# #.# ###",
        "R": "##. #.# ##. #.# #.#", "K": "#.# #.# ##. #.# #.#", "A": ".#. #.# ### #.# #.#", "H": "#.# #.# ### #.# #.#",
        "O": "### #.# #.# #.# ###", "E": "### #.. ##. #.. ###", "V": "#...# #...# .#.#. .#.#. ..#..", "I": "# # # # #",
        "L": "#.. #.. #.. #.. ###"}
TALL = {"E": "### ### #.. #.. ##. ##. #.. #.. ### ###", "V": "#...# #...# #...# #...# .#.#. .#.#. .#.#. .#.#. ..#.. ..#..",
        "I": "# # # # # # # # # #", "L": "#.. #.. #.. #.. #.. #.. #.. #.. ### ###"}
# WIN and WINS have 32 pixels, the last 6 under the cursor star, too few for a font: glyphs by hand, "8*##" = eight rows.
# Letters much taller than wide, or a W with a full-height middle stroke, read as stripes.
WIN = {"W": "10*###....### 7*###.##.### 3*########## 2*.###..###.", "I": "22*###",
       "N": "4*###...### 4*####..### 3*#####.### 4*###.##### 4*###..#### 3*###...###"}
WINS = {"W": "8*##....## 6*##.##.## 2*######## 2*.##..##.", "I": "18*##",
        "N": "4*##...## 3*###..## 2*####.## 3*##.#### 3*##..### 3*##...##",
        "S": "1*.####. 1*###### 4*##..## 1*##.... 1*###... 1*#####. 1*.##### 1*...### 1*....## 4*##..## 1*###### 1*.####."}
# 1P and 2P on the title menu have 16 pixels each
NARROW = {"1": "1*..###. 2*.####. 8*...##.", "P": "1*#####. 1*###### 3*##..## 1*###### 1*#####. 4*##....",
          "2": "1*.####. 1*###### 1*##..## 2*....## 1*...### 1*..###. 1*.###.. 1*###... 2*######"}


def glyph(font, c, h, squeeze):
    """Mask of one capital, h pixels high, its natural width times `squeeze`."""
    f = ImageFont.truetype(str(font), BIG)
    _, top, _, bottom = f.getbbox("H")
    left, _, right, _ = f.getbbox(c)
    im = Image.new("L", (right - left, bottom - top))
    ImageDraw.Draw(im).text((-left, -top), c, font=f, fill=255)
    wide = max(1, round(im.width * h / im.height * squeeze))
    cut = 158 if h < 16 else 118  # small letters thinner, or their holes close (R turns into A)
    return im.resize((wide, h), Image.BOX).point(lambda v: 255 * (v >= cut))


def word(font, text, w, h, gap=2, space=5, squeeze=1.0, drop=lambda i: 0):
    """{(x, y)} of the ink of `text`, at most w wide; drop(i) lowers letter i."""
    def row():
        return [None if c == " " else glyph(font, c, h, squeeze) for c in text]

    def wide(gs):
        return sum(space if g is None else g.width + gap for g in gs) - gap
    while wide(gs := row()) > w:
        squeeze -= 0.01
    ink, x = set(), 0
    for i, g in enumerate(gs):
        if g is None:
            x += space
            continue
        ink |= {(x + a, b + drop(i)) for b in range(h) for a in range(g.width) if g.getpixel((a, b))}
        x += g.width + gap
    return ink


def tiny(text, step=(4, 0)):
    return {(i * step[0] + x, i * step[1] + y) for i, c in enumerate(text)
            for y, row in enumerate(TINY[c].split()) for x, v in enumerate(row) if v == "#"}


def shift(ink, x, y):
    return {(a + x, b + y) for a, b in ink}


def centred(ink, box):
    """Move ink to the middle of box (x, y, w, h)."""
    xs, ys = [a for a, _ in ink], [b for _, b in ink]
    x, y, w, h = box
    return shift(ink, x + (w - max(xs) + min(xs) - 1) // 2 - min(xs), y + (h - max(ys) + min(ys) - 1) // 2 - min(ys))


def paint(im, ink, colour, edge=None, around=ROUND):
    """Edge first, then ink; colour: a number or a function of (x, y). Pixels off the picture are an error."""
    if edge is not None:
        for p in {(x + a, y + b) for x, y in ink for a, b in around} - ink:
            if 0 <= p[0] < im.width and 0 <= p[1] < im.height:  # an edge may be cut, ink may not
                im.putpixel(p, edge)
    for x, y in ink:
        im.putpixel((x, y), colour(x, y) if callable(colour) else colour)


def bands(colours, top, h):
    """Colour by row: the band of `colours` that y falls in."""
    return lambda x, y: colours[min(len(colours) - 1, max(0, (y - top) * len(colours) // h))]


def erase(im, ink):
    """Fill the pixels `ink` with the colour of the nearest pixel outside it."""
    ring = [(d, e) for d in range(-24, 25) for e in range(-24, 25)]
    ring.sort(key=lambda p: (p[0] ** 2 + p[1] ** 2, p))
    old = im.copy()
    for x, y in ink:
        for d, e in ring:
            p = x + d, y + e
            if p not in ink and 0 <= p[0] < im.width and 0 <= p[1] < im.height:
                im.putpixel((x, y), old.getpixel(p))
                break
        else:
            raise ValueError(f"nothing to fill {x},{y} with")


def pixels(im, colours, box=None):
    x0, y0, x1, y1 = box or (0, 0, *im.size)
    return {(x, y) for x in range(x0, x1) for y in range(y0, y1) if im.getpixel((x, y)) in colours}


def title_menu(im, jp):
    def put(text, x, y, w=0):
        ink = shift(word(LILITA, text, w, 11, gap=2, space=5) if w else by_hand(NARROW, text, 2), x + 1, y + 2)
        dark = [*ROUND, (2, 1), (1, 2), (2, 2)]
        paint(im, ink, lambda a, b: 14 if (a, b - 1) not in ink else 11 if (a, b + 1) not in ink else 3, 1, dark)
    put("VS", 0, 0, 22)
    put("MODE", 32, 0, 42)
    put("1P", 80, 0)  # one sprite each: the menu's list has no room for more
    put("2P", 96, 0)
    put("SCENARIO", 0, 16, 74)
    put("PASSWORD", 0, 32, 75)


def caution(im, jp):
    wall = {}  # clean copies of the wall behind the text, 32 pixels wide: tiles 80-83, 90-93, A0-A3, B0-B3 of the block
    block = gfxtext.lzss.unpack(gfxtext.lzss.ROM.read_bytes(), 0x949EE3)
    for r in range(4):
        for c in range(4):
            wall[c, r] = gfxtext.get(block, 4, 0x80 + 16 * r + c)
    for y in range(64):
        for x in range(128):
            im.putpixel((x, y), wall[x // 8 % 4, (y // 8 + 1) % 4][y % 8 * 8 + x % 8])
    for n, (text, colour) in enumerate((("UNPLUG ALL", 6), ("DEVICES EXCEPT", 6), ("CONTROLLERS AND", 4),
                                        ("MULTIPLAYER 5", 5))):
        paint(im, centred(word(LILITA, text, 124, 12, gap=2, space=6), (0, 16 * n, 128, 16)), colour, 9,
              [(1, 0), (0, 1), (1, 1)])


def intro_boom(im, jp):
    for i, (c, x) in enumerate(zip("BOOM", (2, 11, 5, 13))):
        ink = shift(word(LILITA, c, 18, 10, squeeze=1.5), x, 1 + 12 * i)
        paint(im, ink, (14, 14, 13, 12)[i], 1)


def intro_pfft(im, jp):
    im.paste(jp)
    erase_box = pixels(im, {7, 8}, (0, 6, 16, 18))
    for p in erase_box:
        im.putpixel(p, 0)
    ink = {(x, y + 8 + x // 4) for x, y in tiny("PFFT")}
    paint(im, ink, 7, 8, [(0, 1)])


def vs_players_title(im, jp):
    im.paste(jp.crop((160, 0, 192, 32)), (160, 0))
    label(im, "HOW MANY PLAYERS", (0, 0, 160, 32), gap=2, space=6)


def vs_rounds_title(im, jp):
    label(im, "HOW MANY WINS", (0, 0, 128, 32), gap=2, space=6)


def label(im, text, box, colours=FIRE, h=27, left=False, **kw):
    """Fiery letters with a black edge to the right and below, two pixels in from the box."""
    x, y, w, high = box
    ink = word(LILITA, text, w - 4, h, **kw)
    ink = shift(ink, x + 1, y + (high - h) // 2) if left else shift(centred(ink, box), -1, 0)
    paint(im, ink, bands(colours, y, high) if isinstance(colours, tuple) else colours, 6, DROP)


def by_hand(glyphs, text, gap):
    ink, at, heights = set(), 0, set()
    for c in text:
        rows = [row for part in glyphs[c].split() for n, row in [part.split("*")] for _ in range(int(n))]
        ink |= {(at + x, y) for y, row in enumerate(rows) for x, v in enumerate(row) if v == "#"}
        at += len(rows[0]) + gap
        heights.add(len(rows))
    assert len(heights) == 1, text
    return ink


def wins(im, glyphs, text, x, y, gap):
    paint(im, shift(by_hand(glyphs, text, gap), x, y), 4, 6, [(1, 0), (0, 1), (1, 1)])


def vs_units(im, jp):
    label(im, "P", (0, 0, 32, 32), 4, left=True)
    wins(im, WIN, "WIN", 32, 5, 2)
    wins(im, WINS, "WINS", 64, 7, 1)


def vs_card_match(im, jp):
    label(im, "MATCH", (0, 0, 56, 32), left=True)  # not the whole 64 pixels: keeps the line near the middle


def score_rounds(im, jp):
    wins(im, WIN, "WIN", 1, 5, 2)
    label(im, "MATCH", (32, 0, 56, 32), left=True)


def vs_ok(im, jp):
    im.paste(4, (0, 0, *im.size))
    label(im, "OK", (0, 0, 64, 32), 5, h=26, gap=4, squeeze=1.2)


def score_edges(im, jp):
    for x, text, colours in ((0, "START", (10, 10, 9, 8, 7)), (16, "MASTER", (14, 14, 13, 12, 12, 11))):
        step = 128 / len(text)
        for i, c in enumerate(text):
            h = int(step) - 4
            ink = centred(word(LILITA, c, 13, h, squeeze=1.1), (x, round(i * step), 16, int(step)))
            paint(im, ink, colours[i], 6)


def big_kana_over(im, jp):
    for i, c in enumerate("GAMEOVR"):
        label(im, c, (32 * i, 0, 28, 32), h=28, squeeze=1.25)


def big_kana_password(im, jp):
    label(im, "PASSWORD", (0, 0, 192, 32), h=28, gap=4, squeeze=1.1)


def small_kana(im, jp):
    for text, box in (("PASSWORD", (4, 0, 88, 16)), ("CONTINUE", (4, 16, 88, 16)), ("WRONG", (0, 32, 58, 16)),
                      ("END", (64, 32, 64, 16))):  # WRONG and PASSWORD share a line: room for a space between them
        label(im, text, box, h=13, gap=3)


def winner_yusho(im, jp):
    ink = centred(word(LILITA, "WINNER", 92, 38, gap=3), (0, 0, 128, 48))  # centred, yet clear of the cell cut out at x 112
    paint(im, ink, bands(tuple(range(2, 10)), 4, 40), 1)


def winner_menkyo(im, jp):
    ink = centred(word(LILITA, "NINJA MASTER", 218, 38, gap=3, space=10), (0, 0, 224, 48))
    paint(im, ink, bands(tuple(range(2, 10)), 4, 40), 1)


def face(im, jp, text, at, step, old):
    im.paste(jp)
    ink = pixels(im, {1}, old)
    for p in ink:
        im.putpixel(p, 15)
    paint(im, shift(tiny(text, step), *at), 1, 15)


def out_1(im, jp):
    face(im, jp, "URK", (2, 13), (0, 6), (1, 13, 7, 31))


def out_3(im, jp):
    face(im, jp, "AAH", (2, 13), (0, 6), (1, 19, 5, 31))


def out_4(im, jp):
    face(im, jp, "OH", (24, 25), (4, 0), (25, 25, 31, 31))


def stage8_scroll(im, jp):
    im.paste(jp)
    dark, todo = pixels(im, {15, 8, 9}), [(24, 19), (118, 20)]  # one ink pixel of each kana
    ink = set()
    while todo:
        x, y = p = todo.pop()
        if p in dark and p not in ink:
            ink.add(p)
            todo += [(x + a, y + b) for a, b in ROUND]
    if any(x == 0 or y == 0 for x, y in ink):
        raise ValueError("the scroll's kana run into its background")
    erase(im, ink)
    for c, x, y in (("D", 23, 18), ("U", 64, 27), ("D", 104, 20)):
        paint(im, shift(word(BANGERS, c, 32, 38, squeeze=1.3), x, y), 15, 9, [(1, 0), (0, 1)])  # Knewave's U is a "u"


def stage16_helmet(im, jp):
    im.paste(jp)
    erase(im, pixels(im, {9, 2, 1}))
    ink = centred(word(LILITA, "EVIL", 40, 17, gap=3, squeeze=1.2), (0, 10, 48, 20))
    paint(im, ink, 9, 14)


def intro_helmet(im, jp):
    """The word fills the black of the helmet up to the scroll (outline 4)."""
    im.paste(jp)
    for y in range(8, 32):
        end = next((x for x in range(15, 32) if jp.getpixel((x, y)) == 4), 32)
        rim = 5 if y < 18 else 6 if y < 27 else 7 if y < 30 else 8  # grey (5) to the left of it
        for x in range(end):
            if jp.getpixel((x, y)) in {11, 13, 14} or x > 7 and y > 11 and jp.getpixel((x, y)) == 5:
                im.putpixel((x, y), 5 if x < rim and y > 16 else 8)
    ink = {(8 + x, 9 + y) for x, c in ((0, "E"), (4, "V"), (10, "I"), (12, "L")) for x, y in
           {(x + a, y) for y, row in enumerate(TALL[c].split()) for a, v in enumerate(row) if v == "#"}}
    paint(im, ink, bands((13, 14), 9, 14))


def ending_helmet(im, jp):
    im.paste(jp)
    erase(im, pixels(im, {10}) | pixels(im, {5}, (6, 6, 17, 16)))
    for c, x in zip("EVIL", (4, 8, 14, 16)):
        paint(im, shift(tiny(c), x, 8), 10)


def ending_boom(im, jp):
    im.paste(jp.crop((0, 8, 112, 80)))
    erase(im, pixels(im, {6, 7}))
    for i, c in enumerate("KABOOM"):
        paint(im, shift(word(KNEWAVE, c, 22, 21), 1 + 17 * i, 1 + 9 * i), 6, 7)


def ending_end(im, jp):
    paint(im, centred(word(KNEWAVE, "THE END", 120, 34, gap=3, space=12), (0, 0, 128, 48)), 15, 1)


def draw():
    out, pals = {}, gfxtext.palettes()
    for name, region in gfxtext.english().items():
        if name.startswith("cap") or name in KEPT:
            continue
        im = Image.new("P", gfxtext.size(region))
        im.putpalette([v for c in pals[region.pal] for v in c])
        path = gfxtext.JP / f"{name}.png"  # vs_card_match is an English region only
        globals()[name](im, Image.open(path) if path.exists() else None)
        out[name] = im
    return out


def sheet(out, zoom):
    x = y = low = 0
    page = Image.new("RGB", (1200, 3000), (30, 30, 30))
    for name, im in gfxtext.load(OUT).items():
        im = im.convert("RGB").resize((im.width * zoom, im.height * zoom), Image.NEAREST)
        if x + im.width > page.width:
            x, y = 0, low
        ImageDraw.Draw(page).text((x, y), name, fill=(255, 255, 0))
        page.paste(im, (x, y + 12))
        x, low = x + im.width + 8, max(low, y + im.height + 16)
    page.crop((0, 0, page.width, low)).save(out)


def main():
    if sys.argv[1:2] == ["--sheet"] and len(sys.argv) > 2:
        return sheet(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    if sys.argv[1:]:
        sys.exit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, im in draw().items():
        im.save(OUT / f"{name}.png")
        print(name, im.size)


if __name__ == "__main__":
    main()
