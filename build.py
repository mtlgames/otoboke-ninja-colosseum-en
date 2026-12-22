"""Build build/otoboke_en.sfc from the dump in rom/, the English captions (tools/captions.py), the English pictures in gfx/en/
(tools/gfxtext.py; needs Pillow) and their layouts (tools/layout.py).

    python -X utf8 build.py
    python -X utf8 build.py --marker    build/otoboke_marker.sfc instead: every text shows its id (tools/marker.py)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
import captions  # noqa: E402
import gfxtext  # noqa: E402
import marker  # noqa: E402
from check_rom import check  # noqa: E402
from layout import layouts  # noqa: E402
from lzss import ROM, blocks, off  # noqa: E402
from repack import repack  # noqa: E402


def build(rom, lines, pictures):
    """ROM image with the captions `lines` ({id: English}) and `pictures` ({region: image})."""
    blocks = gfxtext.edits(rom, pictures, gfxtext.english())
    patches = layouts(rom, pictures, blocks)
    more, strips = captions.captions(rom, lines)
    out = bytearray(rom)
    for at, data in (patches | more).items():
        out[off(at):off(at) + len(data)] = data
    return repack(bytes(out), blocks | strips)


def strings(built):
    """build/strings.tsv for textcover.py: what warp.lua logs when a text is reached. A caption is its table entry; a label is
    drawn from a block, so it counts as reached when the game unpacks that block (one row per copy)."""
    tables, known = {"98": (captions.TABLE98, 4), "81": (captions.TABLE81, 5)}, blocks()
    out = {}
    for table, entries, *_ in captions.BLOCKS.values():
        at, step = tables[table]
        out |= {f"cap{table}_{n:02d}": at + step * n for n in entries}
    for name, region in gfxtext.english().items():
        if name.startswith("cap"):
            continue
        for a in sorted({src[0] for p in region.pieces for src in p.srcs}):
            if known[a]:  # moved blocks: follow the pointer
                addr_at, bank_at = (off(x) for x in known[a][0])
                a, was = built[bank_at] << 16 | int.from_bytes(built[addr_at:addr_at + 2], "little"), a
            else:
                was = a
            out[f"{name}@{was:06X}"] = a
    return "".join(f"{i}\t{a:06X}\n" for i, a in out.items())


def main():
    if sys.argv[1:] not in ([], ["--marker"]):
        sys.exit(__doc__)
    check()
    if sys.argv[1:]:
        out, lines, pictures = ROOT / "build/otoboke_marker.sfc", marker.lines(), marker.pictures()
    else:
        out, lines, pictures = ROOT / "build/otoboke_en.sfc", captions.english(), gfxtext.load()
    out.parent.mkdir(exist_ok=True)
    built = build(ROM.read_bytes(), lines, pictures)
    out.write_bytes(built)
    if not sys.argv[1:]:
        (ROOT / "build/strings.tsv").write_text(strings(built), encoding="utf-8", newline="\n")
    print(f"built {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
