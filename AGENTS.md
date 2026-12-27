# Otoboke Ninja Colosseum (SNES) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `<skill>/SKILL.md`, where `python tools/skill.py` prints the skill folder). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)
- Build:    `python -X utf8 build.py`        -> build/otoboke_en.sfc (checks the dump against `rom.sha1` first)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Smoke:    `python -X utf8 tools/skill.py emu.py build/otoboke_en.sfc --out work/qa/smoke --route tools/routes/boot.txt --smoke` (`tools/skill.py NAME.py ARGS` runs any skill script)
- Warp:     `python -X utf8 tools/skill.py emu.py build/otoboke_en.sfc --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='name'" --frames 14000 --smoke` (stops by itself at the scene, shot in `final.png`; `--var STAY=1 --shot-every 60 --sheet` plays on; scenes and captions: `tools/debug/scenes.tsv`; never ask the user to play to a scene)
- Scenes:   `python -X utf8 tools/skill.py scene_states.py regen tools/debug/scenes.tsv --rom build/otoboke_en.sfc --warp tools/debug/warp.lua --out work/states --jobs 8 --frames 14000` (all states and proof shots after a font, code or graphics change; `--resume` continues a stopped run)
- QA tour:  `python -X utf8 tools/tour.py build/otoboke_en.sfc [SCENE ..] [--resume]` (all scenes and the flows of `tools/debug/flows.tsv`, sheets in `work/qa/tour/`; `--jp` = the original); then `tools/centred.py`, `textcover.py` and `qa_gate.py` as in the phase 8 check of `docs/status.json`
- Marker:   `python -X utf8 build.py --marker` -> build/otoboke_marker.sfc (every text shows its id); `python -X utf8 tools/box_gate.py` checks boxes and caption widths; `python -X utf8 tools/captions.py` lists caption widths
- Release:  `python -X utf8 tools/release.py --version X.Y` (all gates, patch, re-apply, zip in `release/`; `--force` overwrites; never publish without the user)
- Playtest: `python -X utf8 tools/skill.py play.py SESSION --rom ROM --script tools/debug/cheat.lua --wait 900` (Select wins the stage, boss or match); brief `docs/playtester-brief.md`, reports in `docs/bugs.md`
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original ROM: `rom/Otoboke Ninja Colosseum (Japan).sfc` (1 MiB LoROM, no header, no SRAM; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`). Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Emulator: this repo's own copy in `tools/mesen/` (MesenCE `qa-3`, https://github.com/mtlgames/MesenCE/releases/download/qa-3/Mesen_qa-3_Windows.zip; gitignored). Assembler `tools/asar/` (v1.91), patcher `tools/flips/` (v198). All three: `python -X utf8 tools/skill.py fetch_emu.py mesen|asar|flips`.
- Text: `script/text.tsv` (one row per caption or label; `max` = pixels, notes in `docs/boxes.tsv`). Captions are typeset from its `en` column (`tools/captions.py`, `gfx/font8.txt`). Labels are pictures: `gfx/regions.tsv` maps them to tiles, `gfx/regions_en.tsv` + `tools/layout.py` where English is laid out differently, `python -X utf8 tools/gfxtext.py extract` writes the originals to `work/gfx/jp/`, `python -X utf8 tools/draw_labels.py` draws the English ones into `gfx/en/` (committed; look at them with `--sheet OUT.png`). Text edits: `python -X utf8 tools/batches.py fix FILE` (id, tab, English), then redraw if it was a label. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
