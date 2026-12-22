"""Labelled montage of tile data for reading by eye (needs Pillow): 16 tiles per row, pages of 32 rows.

    python -X utf8 tools/blocksheet.py OUT_PREFIX FILE[:HEXAT[:HEXLEN]].. [--fmt 4|2] [--pages 12] [--zoom 2] [--pal X.pal.bin:N]
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

DEMO = [0x000000, 0xFFFFFF, 0xC0C0C0, 0x808080, 0xFF4040, 0xFFA040, 0xFFFF40, 0x40FF40, 0x208020, 0x40FFFF, 0x4080FF,
        0x2020C0, 0xA040FF, 0xFF60C0, 0x804020, 0x404040]


def tile(data, at, bpp):
    rows = []
    for y in range(8):
        planes = [data[at + y * 2 + p % 2 + p // 2 * 16] for p in range(bpp)]
        rows.append([sum((pl >> (7 - x) & 1) << i for i, pl in enumerate(planes)) for x in range(8)])
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out")
    ap.add_argument("src", nargs="+")
    ap.add_argument("--fmt", type=int, default=4)
    ap.add_argument("--pages", type=int, default=12)
    ap.add_argument("--zoom", type=int, default=2)
    ap.add_argument("--pal")
    a = ap.parse_args()
    colours = [(c >> 16, c >> 8 & 255, c & 255) for c in DEMO]
    if a.pal:
        name, n = a.pal.rsplit(":", 1)
        raw = Path(name).read_bytes()[int(n) * 2 * 2 ** a.fmt:]
        words = [int.from_bytes(raw[i:i + 2], "little") for i in range(0, 2 * 2 ** a.fmt, 2)]
        colours = [((w & 31) << 3, (w >> 5 & 31) << 3, (w >> 10 & 31) << 3) for w in words]
    size, pages = 8 * a.fmt, []
    for spec in a.src:
        name, *rest = spec.split(":")
        data = Path(name).read_bytes()
        at = int(rest[0], 16) if rest else 0
        end = at + int(rest[1], 16) if len(rest) > 1 else len(data)
        while at + size <= end:
            page = Image.new("RGB", (128, 256), (60, 0, 60))
            for i in range(min(512, (end - at) // size)):
                for y, row in enumerate(tile(data, at + i * size, a.fmt)):
                    for x, v in enumerate(row):
                        page.putpixel((i % 16 * 8 + x, i // 16 * 8 + y), colours[v])
            pages.append((f"{Path(name).stem[-12:]}+{at:X}", page))
            at += 512 * size
    z = a.zoom
    for k in range(0, len(pages), a.pages):
        group = pages[k:k + a.pages]
        cols = min(6, len(group))
        sheet = Image.new("RGB", (cols * (128 * z + 6), (len(group) + cols - 1) // cols * (256 * z + 14)), (90, 90, 90))
        draw = ImageDraw.Draw(sheet)
        for i, (label, page) in enumerate(group):
            x, y = i % cols * (128 * z + 6), i // cols * (256 * z + 14)
            draw.text((x + 2, y), label, fill=(255, 255, 0))
            sheet.paste(page.resize((128 * z, 256 * z), Image.NEAREST), (x, y + 12))
        out = f"{a.out}_{k // a.pages + 1}.png"
        sheet.save(out)
        print(out)


if __name__ == "__main__":
    main()
