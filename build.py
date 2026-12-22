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
from lzss import ROM, off  # noqa: E402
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


def main():
    if sys.argv[1:] not in ([], ["--marker"]):
        sys.exit(__doc__)
    check()
    if sys.argv[1:]:
        out, lines, pictures = ROOT / "build/otoboke_marker.sfc", marker.lines(), marker.pictures()
    else:
        out, lines, pictures = ROOT / "build/otoboke_en.sfc", captions.english(), gfxtext.load()
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(build(ROM.read_bytes(), lines, pictures))
    print(f"built {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
