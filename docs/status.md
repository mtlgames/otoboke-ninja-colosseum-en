# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build, not started. Last build: identity copy of the dump (2026-12-23).
- **Done:**
  - Phase 0 (setup): `rom.sha1`, pre-commit hook, build/check/smoke, MesenCE qa-3, asar 1.91, flips 198. Original dump
    passes `--selfcheck`; the in-session guard canary was blocked; Enter in the Mesen window acts as Start. A fresh
    clone copies `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`.
  - Phase 1 (recon), index in `docs/re/README.md`. No earlier translation or official English found. **The game has no
    strings and no font: all Japanese is graphics** in 152 LZSS blocks (`tools/lzss.py`, codec round-trips all of them).
    27 rows to redraw in `docs/re/graphics.tsv`; the 28 story captions are transcribed in `docs/re/text.md`.
  - Phase 2 (debug tool): `tools/debug/warp.lua` reaches 107 scenes from a cold boot (`tools/debug/scenes.tsv`): every
    menu, all VS cards, score sheets, winners and fallen portraits, all scenario stages and bosses, cutscenes, ending,
    credits. The 28 captions are scenes of their own (`cap98_01`...), so they stand in for the string viewer. The
    `reach` column of `graphics.tsv` names the scenes that show each row. No SRAM, so no save editor; `password_ok`
    covers the only way to resume.
- **Next:** phase 3. Unpack all blocks and repack: the build must give the dump back byte for byte (keep the original
  packed bytes for blocks nobody edited, `compress()` packs differently from the original).
- **For phases 4-7:** extract = captions and labels as rows (id, block, tiles, Japanese) plus PNGs, not a script dump.
  Captions can grow: a line holds 32 tiles, placement comes from two small tables. Labels are sprites or backgrounds:
  redraw inside the tile layout or write new sprite lists in expansion banks (`$A0-$BF`, grow to 2 MiB).
- **For phase 9:** warp.lua has no god mode; add one for the playtesters if they need it (RAM table in `engine.md`).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
