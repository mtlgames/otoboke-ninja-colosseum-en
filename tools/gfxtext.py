"""Text drawn as graphics, to PNG and back (needs Pillow). The game has no strings: every word is a region of tiles.

    python -X utf8 tools/gfxtext.py extract [OUTDIR]    gfx/regions.tsv -> work/gfx/jp/<region>.png (original art, not in git)
    python -X utf8 tools/gfxtext.py sheet OUT.png [NAME ..]    labelled montage of the regions (or of those named)

An English picture is gfx/en/<region>.png, indexed ("P") like the extracted one: a pixel's value is its colour number,
0 (purple) = transparent. It is as large as the extracted one, or as the region's row in gfx/regions_en.tsv where English
needs another cut (tools/layout.py sets the words of those). build.py writes every picture there into its blocks. Captions
are not drawn by hand: tools/captions.py.

gfx/regions.tsv: region, rows (ids in docs/re/graphics.tsv), bpp (2, 4, or m7 = Mode 7), pal (gfx/palettes.tsv), pieces, notes.
A piece is SRC[=SRC..]/w,h@X,Y in 8x8 tiles: SRC = BLOCK:x,y in the 16-tile-wide sheet of an unpacked block, @X,Y = its
place on the picture. More than one SRC = identical copies in the ROM; an edit goes to all of them.
"""
import sys
from collections import namedtuple
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.append(str(Path(__file__).resolve().parent))
import lzss  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GFX = ROOT / "gfx"
JP = ROOT / "work/gfx/jp"
CLEAR = (70, 0, 90)

Region = namedtuple("Region", "rows bpp pal pieces notes")
Piece = namedtuple("Piece", "srcs w h x y")  # srcs: [(block, x, y), ..]


def tsv(path):
    lines = [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()]
    for n, line in enumerate(lines, 1):
        if len(line) != len(lines[0]):
            raise ValueError(f"{path.name}:{n}: {len(line)} columns, not {len(lines[0])}")
    return [dict(zip(lines[0], line)) for line in lines[1:]]


def pair(s):
    a, b = s.split(",")
    return int(a), int(b)


def piece(s):
    srcs, rest = s.split("/")
    size, at = rest.split("@")
    srcs = [src.split(":") for src in srcs.split("=")]
    return Piece([(int(b, 16), *pair(xy)) for b, xy in srcs], *pair(size), *pair(at))


def english():
    """The regions that English pictures are drawn for: a row of regions_en.tsv replaces the Japanese one of that name."""
    return regions() | regions(GFX / "regions_en.tsv")


def regions(path=GFX / "regions.tsv"):
    out = {}
    for r in tsv(path):
        if r["region"] in out:
            raise ValueError(f"region {r['region']} is listed twice")
        out[r["region"]] = Region(r["rows"].split(), 8 if r["bpp"] == "m7" else int(r["bpp"]), r["pal"],
                                  [piece(p) for p in r["pieces"].split()], r["notes"])
    return out


def palettes():
    out = {}
    for r in tsv(GFX / "palettes.tsv"):
        raw = bytes.fromhex(r["bgr555"])
        words = [int.from_bytes(raw[i:i + 2], "little") for i in range(0, len(raw), 2)]
        out[r["pal"]] = [CLEAR] + [tuple((w >> s & 31) * 255 // 31 for s in (0, 5, 10)) for w in words[1:]]
    return out


def places(bpp, t):
    """Byte offset of each bit plane of each pixel row of tile t; for Mode 7 (map and pixels interleaved), of each pixel."""
    if bpp == 8:
        return [(t * 64 + i) * 2 + 1 for i in range(64)]
    return [[t * 8 * bpp + p // 2 * 16 + y * 2 + p % 2 for p in range(bpp)] for y in range(8)]


def get(data, bpp, t):
    at = places(bpp, t)
    if bpp == 8:
        return bytes(data[o] for o in at)
    return bytes(sum((data[o] >> (7 - x) & 1) << p for p, o in enumerate(row)) for row in at for x in range(8))


def put(data, bpp, t, px):
    at = places(bpp, t)
    if bpp == 8:
        for o, v in zip(at, px):
            data[o] = v
        return
    for y, row in enumerate(at):
        for p, o in enumerate(row):
            data[o] = sum((px[y * 8 + x] >> p & 1) << (7 - x) for x in range(8))


def cells(region):
    """(picture tile x, y, [(block, tile number) of each copy]) for every tile of the region."""
    for p in region.pieces:
        for y in range(p.h):
            for x in range(p.w):
                yield p.x + x, p.y + y, [(b, (sy + y) * 16 + sx + x) for b, sx, sy in p.srcs]


def size(region):
    return 8 * max(p.x + p.w for p in region.pieces), 8 * max(p.y + p.h for p in region.pieces)


def render(name, region, blocks, pals):
    im = Image.new("P", size(region))
    im.putpalette([v for c in pals[region.pal] for v in c])
    for x, y, srcs in cells(region):
        tiles = {get(blocks[b], region.bpp, t) for b, t in srcs}
        if len(tiles) != 1:
            raise ValueError(f"{name}: the copies of tile {x},{y} differ: {[(f'{b:06X}', t) for b, t in srcs]}")
        im.paste(Image.frombytes("P", (8, 8), tiles.pop()), (x * 8, y * 8))
    return im


def insert(name, region, im, blocks):
    """Write picture `im` into the bytearrays in `blocks`, every copy."""
    if im.mode != "P":
        raise ValueError(f"{name}: save it as an indexed PNG (mode P), not {im.mode}")
    if im.size != size(region):
        raise ValueError(f"{name}: {im.size} pixels, not {size(region)}")
    if im.getextrema()[1] >= 1 << region.bpp:
        raise ValueError(f"{name}: colour {im.getextrema()[1]}, but it has only {1 << region.bpp}")
    rest = im.copy()
    for x, y, srcs in cells(region):
        box = (x * 8, y * 8, x * 8 + 8, y * 8 + 8)
        for b, t in srcs:
            put(blocks[b], region.bpp, t, im.crop(box).tobytes())
        rest.paste(0, box)
    if rest.getbbox():
        raise ValueError(f"{name}: pixels at {rest.getbbox()} lie on no tile of the region")


def load(folder=GFX / "en"):
    out = {}
    for path in sorted(folder.glob("*.png")):
        with Image.open(path) as im:
            im.load()
            out[path.stem] = im
    return out


def edits(rom, pictures, known):
    """{cpu address: unpacked bytes} of every block that one of `pictures` ({region: image}) changes."""
    blocks = {}
    for name, im in pictures.items():
        if name not in known:
            raise ValueError(f"{name}: no such region in gfx/regions.tsv or regions_en.tsv")
        for p in known[name].pieces:
            for b, _, _ in p.srcs:
                if b not in blocks:
                    blocks[b] = bytearray(lzss.unpack(rom, b))
        insert(name, known[name], im, blocks)
    return blocks


def extract(rom, folder):
    folder.mkdir(parents=True, exist_ok=True)
    known, pals = regions(), palettes()
    blocks = {b: lzss.unpack(rom, b) for r in known.values() for p in r.pieces for b, _, _ in p.srcs}
    for name, region in known.items():
        render(name, region, blocks, pals).save(folder / f"{name}.png")
    return len(known)


def sheet(out, names):
    ims = [(n, Image.open(JP / f"{n}.png").convert("RGB")) for n in names]
    ims = [(n, im.resize((im.width * 2, im.height * 2), Image.NEAREST)) for n, im in ims]
    x = y = low = 0
    page = Image.new("RGB", (1200, sum(im.height + 16 for _, im in ims)), (30, 30, 30))
    draw = ImageDraw.Draw(page)
    for n, im in ims:
        wide = max(im.width, 8 * len(n)) + 10
        if x + wide > page.width:
            x, y = 0, low
        draw.text((x, y), n, fill=(255, 255, 0))
        page.paste(im, (x, y + 12))
        x, low = x + wide, max(low, y + im.height + 16)
    page.crop((0, 0, page.width, low)).save(out)


def main():
    if sys.argv[1:2] == ["extract"]:
        folder = Path(sys.argv[2]) if len(sys.argv) > 2 else JP
        print(f"{extract(lzss.ROM.read_bytes(), folder)} pictures -> {folder}")
    elif sys.argv[1:2] == ["sheet"] and len(sys.argv) > 2:
        sheet(sys.argv[2], sys.argv[3:] or list(regions()))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
