"""Send the tour sheets that have no current verdict to the review agent (D8), beside the original's; safe while a tour runs.

    python -X utf8 tools/review_tour.py NAME [vqa.py options]    verdicts in work/qa/verdicts/NAME.tsv; prints the issues

Only sheets newer than the build go out. NAME must be new: an older file would be overwritten.
"""
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from skill import SCRIPTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
QA, BUILT = ROOT / "work/qa", ROOT / "build/otoboke_en.sfc"
AGENT = "claude:claude-opus-5-6:high"


def run(script, *args):
    return subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/{script}", *map(str, args)], cwd=ROOT, text=True, encoding="utf-8",
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    verdicts, chunks = QA / "verdicts", QA / "chunks"
    out = verdicts / f"{sys.argv[1]}.tsv"
    if out.exists():
        sys.exit(f"{out} exists: pick another name")
    r = run("qa_gate.py", "init", QA / "manifest.tsv", QA / "tour", "--glob", "*.png", "--build", BUILT)
    if r.returncode:
        sys.exit(r.stdout)
    r = run("qa_gate.py", "todo", QA / "manifest.tsv", verdicts, "--size", 100000)
    rows = [line.split("\t") for line in r.stdout.splitlines() if line.count("\t") == 1]
    rows = [(i, p) for i, p in rows if (ROOT / p).stat().st_mtime > BUILT.stat().st_mtime]
    if not rows:
        sys.exit("nothing to review:\n" + r.stdout[-500:])
    chunks.mkdir(parents=True, exist_ok=True)
    verdicts.mkdir(exist_ok=True)
    chunk = chunks / f"{sys.argv[1]}.txt"
    chunk.write_text("".join(f"{i}\t{p}\n" for i, p in rows), encoding="utf-8", newline="\n")
    print(f"{len(rows)} sheets", flush=True)
    r = run("vqa.py", AGENT, chunk, "--verdicts", verdicts, "--brief", ROOT / "docs/visual-qa-brief.md", "--glossary", ROOT / "glossary.md",
            "--jp", QA / "tour_jp", "--jobs", 4, *sys.argv[2:])
    print(r.stdout[-600:])
    print("\n".join(line for line in out.read_text(encoding="utf-8").splitlines() if "\tissue" in line))
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
