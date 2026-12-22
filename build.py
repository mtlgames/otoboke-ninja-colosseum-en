"""Build build/otoboke_en.sfc from the dump in rom/. No edits exist yet, so the output equals the original.

    python -X utf8 build.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
from check_rom import check  # noqa: E402
from lzss import ROM  # noqa: E402
from repack import repack  # noqa: E402

OUT = ROOT / "build" / "otoboke_en.sfc"


def edits():
    """{cpu address: unpacked bytes} of every translated block."""
    return {}


def main():
    check()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(repack(ROM.read_bytes(), edits()))
    print(f"built {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
