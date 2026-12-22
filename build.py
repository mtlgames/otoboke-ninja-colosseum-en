"""Build build/otoboke_en.sfc from the dump in rom/. No edits exist yet, so the output is a copy of the original.

    python -X utf8 build.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT / "tools"))
from check_rom import check  # noqa: E402

SRC = ROOT / "rom" / "Otoboke Ninja Colosseum (Japan).sfc"
OUT = ROOT / "build" / "otoboke_en.sfc"


def main():
    check()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(SRC.read_bytes())
    print(f"built {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
