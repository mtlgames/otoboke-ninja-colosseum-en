"""Compare the proof shots of two scene_states.py runs pixel for pixel; exit 1 when a scene is missing or differs.

    python -X utf8 tools/cmp_states.py work/states work/states_moved
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops

a, b = map(Path, sys.argv[1:3])
bad = []
names = sorted(p.name for p in a.glob("*.png"))
for name in names:
    if not (b / name).is_file():
        bad.append(f"{name}: missing in {b}")
        continue
    x, y = (Image.open(d / name).convert("RGB") for d in (a, b))
    box = ImageChops.difference(x, y).getbbox() if x.size == y.size else "size"
    if box:
        bad.append(f"{name}: differs in {box}")
print("\n".join(bad + [f"{len(names)} scenes, {len(bad)} differ"]))
sys.exit(bool(bad) or not names)
