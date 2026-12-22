# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: the skill's `tools/skill.py` ignores arguments and exits 0, so `python tools/skill.py emu.py ... --smoke` reads as a pass without running anything. This repo's copy runs the named script.
- setup.md: the template's `.gitignore` ignores `tools/emu-config/` through `tools/*/`; add `!tools/emu-config/`.
