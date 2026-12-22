"""Build build/otoboke_en.sfc from the dump in rom/ and the English pictures in gfx/en/ (tools/gfxtext.py; needs Pillow).

    python -X utf8 build.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
from check_rom import check  # noqa: E402
from gfxtext import edits  # noqa: E402
from lzss import ROM  # noqa: E402
from repack import repack  # noqa: E402

OUT = ROOT / "build" / "otoboke_en.sfc"


def main():
    check()
    OUT.parent.mkdir(exist_ok=True)
    rom = ROM.read_bytes()
    OUT.write_bytes(repack(rom, edits(rom)))
    print(f"built {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
