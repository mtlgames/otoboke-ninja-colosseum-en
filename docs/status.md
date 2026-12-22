# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started. Last build: identity copy of the dump (2026-12-23).
- **Done:**
  - Phase 0 (setup): `rom.sha1`, pre-commit hook, build/check/smoke, MesenCE qa-3, asar 1.91, flips 198. Original dump
    passes `--selfcheck`; the in-session guard canary was blocked; Enter in the Mesen window acts as Start. A fresh
    clone copies `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`.
  - Phase 1 (recon), index in `docs/re/README.md`. No earlier translation or official English found. **The game has no
    strings and no font: all Japanese is graphics** in 152 LZSS blocks (`tools/lzss.py`, codec round-trips all of them).
    27 rows to redraw in `docs/re/graphics.tsv`; the 28 story captions are transcribed in `docs/re/text.md`.
- **Next:** phase 2. Warps already work by poking the scene bytes from a state in play (`docs/re/engine.md`,
  `tools/debug/modes.lua --var FORCE=...`): cutscenes 4/8/12/16, ending, game over, winner, score sheet, controller
  warning. Turn them into `tools/debug/warp.lua` + `scenes.tsv` that start from a cold boot, and add:
  - password result, VS setup menus (four screens), the match card, the four winners (only the first was seen);
  - all scenario stages by `$0728`, and a player losing a life (`portrait_out` has not been seen on screen).
  - "String viewer": there are no string ids. The equivalent is showing any caption entry of the two tables.
- **For phases 4-7:** extract = captions and labels as rows (id, block, tiles, Japanese) plus PNGs, not a script dump.
  Captions can grow: a line holds 32 tiles, placement comes from two small tables. Labels are sprites or backgrounds:
  redraw inside the tile layout or write new sprite lists in expansion banks (`$A0-$BF`, grow to 2 MiB).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
