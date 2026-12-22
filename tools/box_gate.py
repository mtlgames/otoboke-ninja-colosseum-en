"""Width gate: every text has a box measured in the game (docs/boxes.tsv, with a shot of the marker build) and the English fits.

    python -X utf8 tools/box_gate.py [--shots STATES_DIR]    --shots: first copy the shots that boxes.tsv names from there

Captions are measured here, in pixels. Labels are pictures, and build.py refuses one that is larger than its region.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import captions  # noqa: E402
import lzss  # noqa: E402
from gfxtext import tsv  # noqa: E402
from skill import SKILL  # noqa: E402

BOXES = ROOT / "docs/boxes.tsv"


def group(text):
    return f"caption_{text['id'][3:5]}" if text["box"] == "caption" else text["id"]


def main():
    if sys.argv[1:2] == ["--shots"] and len(sys.argv) == 3:
        for row in BOXES.read_text(encoding="utf-8").splitlines()[1:]:
            shot = ROOT / row.split("\t")[3]
            shot.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(Path(sys.argv[2]) / shot.name, shot)
    elif sys.argv[1:]:
        sys.exit(__doc__)
    text = tsv(ROOT / "script/text.tsv")
    if unmeasured := [t["id"] for t in text if not t["max"]]:
        sys.exit(f"no max in script/text.tsv: {' '.join(unmeasured)}")
    captions.captions(lzss.ROM.read_bytes(), captions.english())  # raises on a caption that doesn't fit
    out = ROOT / "work/box_text.tsv"
    out.parent.mkdir(exist_ok=True)
    out.write_text("".join(f"{t['id']}\t{group(t)}\t{t['jp']}\t{t['en']}\n" for t in text), encoding="utf-8", newline="\n")
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/boxes.py"), str(out), str(BOXES),
                             "--root", str(ROOT)]).returncode)


if __name__ == "__main__":
    main()
