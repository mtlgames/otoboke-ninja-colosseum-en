"""QA tour: every scene of tools/debug/scenes.tsv and every flow of flows.tsv from a cold boot, as sheets for the reviewers.

    python -X utf8 tools/tour.py build/otoboke_en.sfc [SCENE ..]    sheets in work/qa/tour/, logs in work/qa/cover/
    python -X utf8 tools/tour.py --jp [SCENE ..]                    the original, for comparison: work/qa/tour_jp/, cover_jp/

--resume skips the scenes whose sheet is newer than the ROM (a stopped run goes on where it was).
A sheet is up to 3 frames under each other at double size. Exit 1 when a scene is not reached.
"""
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from lzss import ROM  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
QA, DEBUG = ROOT / "work/qa", ROOT / "tools/debug"


def rows(name):
    return [line.split("\t") for line in (DEBUG / name).read_text(encoding="utf-8").splitlines() if line and line[0] != "#"]


def skill(*args):
    return subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/skill.py"), *map(str, args)], cwd=ROOT,
                          capture_output=True, text=True, encoding="utf-8")


def tour(rom, suffix, scene, flag, shots, every, tap="-"):
    """None, or what went wrong."""
    run, sheets = QA / f"cover{suffix}" / scene, QA / f"tour{suffix}"
    shutil.rmtree(run, ignore_errors=True)
    more = ["--var", f"TAP={tap}"] if tap != "-" else []
    if flag:
        addr, val = flag.split("=")
        more += ["--var", f"SCENE_FLAG=0x{addr}", "--var", f"SCENE_VAL=0x{val}"]
    r = skill("emu.py", rom, "--out", run, "--script", DEBUG / "warp.lua", "--var", f"SCENE='{scene}'", "--var", f"TAKE={shots}",
              "--var", f"EVERY={every}", "--frames", 14000 + shots * every, *more)
    if r.returncode:
        return f"{scene}: emu.py exit {r.returncode}: {(r.stdout + r.stderr)[-300:]}"
    log = (run / "log.txt").read_text(encoding="utf-8")
    if ("SCENE_OK" if flag else "WARP ") not in log or len(list(run.glob("f[0-9]*.png"))) != shots:
        return f"{scene}: not reached"
    for old in sheets.glob(f"{scene}.sheet*.png"):
        old.unlink()
    r = skill("sheet.py", run, "--cols", 1, "--zoom", 2, "--max", 3, "--out", sheets / f"{scene}.sheet.png")
    return f"{scene}: sheet.py: {r.stderr[-300:]}" if r.returncode else None


def main():
    args = [a for a in sys.argv[1:] if a != "--resume"]
    resume = len(args) < len(sys.argv) - 1
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    jp = args[0] == "--jp"
    rom, suffix = (ROM, "_jp") if jp else (Path(args[0]).resolve(), "")
    jobs = [(s, None, int(n), int(e), m) for s, n, e, m in rows("flows.tsv")]  # the longest first
    jobs += [(s[0], s[1], 3, 40) for s in rows("scenes.tsv")]
    if unknown := set(args[1:]) - {j[0] for j in jobs}:
        sys.exit(f"no such scene: {' '.join(sorted(unknown))}")
    jobs = [j for j in jobs if not args[1:] or j[0] in args[1:]]
    for d in ("cover", "tour"):
        (QA / f"{d}{suffix}").mkdir(parents=True, exist_ok=True)
    if resume:
        jobs = [j for j in jobs if not any(s.stat().st_mtime > rom.stat().st_mtime
                                           for s in (QA / f"tour{suffix}").glob(f"{j[0]}.sheet*.png"))]
    if not jp:
        shutil.copy(ROOT / "build/strings.tsv", QA / "cover")
    with ThreadPoolExecutor(5) as pool:  # more, beside another project's runs, and Windows refuses to start processes
        bad = [b for b in pool.map(lambda j: tour(rom, suffix, *j), jobs) if b]
    print("\n".join(bad + [f"{rom.name}: {len(jobs)} scenes, {len(bad)} failed"]))
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
