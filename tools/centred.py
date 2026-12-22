"""Measure the centred texts of docs/centred.tsv on the first frame of each tour scene with the skill's inkbox.py; exit 1 when one is off.

    python -X utf8 tools/centred.py [work/qa/cover]
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from skill import SCRIPTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
cover = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "work/qa/cover")


def measure(line):
    scene, rect, args, _ = line.split("\t")
    r = subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/inkbox.py", str(cover / scene / "f000000.png"), rect, *args.split()],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, f"{scene}: {(r.stdout + r.stderr).strip()[-200:]}"


lines = [s for s in (ROOT / "docs/centred.tsv").read_text(encoding="utf-8").splitlines() if s and s[0] != "#"]
with ThreadPoolExecutor(8) as pool:
    results = list(pool.map(measure, lines))
print("\n".join(text for _, text in results))
bad = sum(code != 0 for code, _ in results)
print(f"{len(results)} texts, {bad} off")
sys.exit(bool(bad) or not results)
