"""One-command check (pre-commit hook): every test file in tests/, then batches check (or lint once phase 6 passes), all at once."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
steps = [[sys.executable, "-X", "utf8", "-m", "pytest", "-q", str(p.relative_to(ROOT))]
         for p in sorted((ROOT / "tests").rglob("test_*.py"))]
if (ROOT / "script").is_dir() and (ROOT / "tools" / "batches.py").is_file():
    status = ROOT / "docs" / "status.json"
    p6 = False
    if status.is_file():
        phases = json.loads(status.read_text(encoding="utf-8")).get("phases", [])
        p6 = any(p.get("phase") == 6 and p.get("passes") for p in phases)
    steps.append([sys.executable, "-X", "utf8", "tools/batches.py", "lint" if p6 else "check"])
runs = [(cmd, subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)) for cmd in steps]
bad = []
for cmd, run in runs:
    sys.stdout.buffer.write(run.communicate()[0])
    sys.stdout.flush()
    if run.returncode:
        bad.append(" ".join(cmd[3:]))
if bad:
    sys.exit("check failed: " + "; ".join(bad))
print("check ok")
