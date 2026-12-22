# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started. Last build: identical to the dump (2026-12-23).
- **Done:**
  - Phase 0 (setup): `rom.sha1`, pre-commit hook, build/check/smoke, MesenCE qa-3, asar 1.91, flips 198. Original dump
    passes `--selfcheck`; the in-session guard canary was blocked; Enter in the Mesen window acts as Start. A fresh
    clone copies `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`.
  - Phase 1 (recon), index in `docs/re/README.md`. No earlier translation or official English found. **The game has no
    strings and no font: all Japanese is graphics** in 152 LZSS blocks (`tools/lzss.py`). 27 rows to redraw in
    `docs/re/graphics.tsv`; the 28 story captions are transcribed in `docs/re/text.md`.
  - Phase 2 (debug tool): `tools/debug/warp.lua` reaches 107 scenes from a cold boot (`tools/debug/scenes.tsv`): every
    menu, all VS cards, score sheets, winners and fallen portraits, all scenario stages and bosses, cutscenes, ending,
    credits. The 28 captions are scenes of their own (`cap98_01`...), so they stand in for the string viewer. The
    `reach` column of `graphics.tsv` names the scenes that show each row. No SRAM, so no save editor; `password_ok`
    covers the only way to resume.
  - Phase 3 (identity): `compress()` is a port of the original packer and gives all 152 blocks back byte for byte.
    `tools/repack.py` puts edited blocks back: in place when they fit, else into `$A0-$BF` with their pointers
    (`tools/blocks.tsv`) rewritten, header size and checksum set. `tests/test_repack.py` rebuilds the dump from the
    unpacked blocks. Proven in game too: with every used block moved and the old copies blanked
    (`repack.py --move-all`), all 107 scene shots equal the original's (`tools/cmp_states.py`).
  - Phase 4 (extract): `script/text.tsv` has 60 rows (28 captions, 32 labels: Japanese, speaker, box, note; `en` and
    `max` empty). `gfx/regions.tsv` maps them to 53 pictures; `tools/gfxtext.py` exports them and puts PNGs from
    `gfx/en/` into every copy, and `build.py` calls it. `tests/test_gfxtext.py`: byte-exact round trip, survey covered,
    captions match the game's tables, no stray copy of a label. It found two survey gaps, now fixed: the middle of
    ちゅどーん and a second copy of the VS labels. Struck-through test pictures showed up right in 6 scenes.
- **Next:** phase 5. Pick the caption font and draw captions from text (new tile strips and both placement tables, not PNGs
  drawn by hand); decide per label group whether English fits the letter stock or needs new sprite lists or tilemaps
  (`docs/re/graphics.md`, Drawing notes). Marker build = every region shows its id; measure each `box` of `text.tsv` in
  the game, fill `max`, write `docs/boxes.tsv`.
- **Speakers** in `text.tsv` are read off the pictures, not proven: which of the two girls talks is left open (`kunoichi`).
- **For phases 5-7:** captions can grow: a line holds 32 tiles, placement comes from two small tables. Labels are
  sprites or backgrounds: redraw inside the tile layout or write new sprite lists in expansion banks. `repack()` starts
  filling at `$A0:8000`, so place such lists after its blocks or from the top (`$BF`) down.
- **For phase 9:** warp.lua has no god mode; add one for the playtesters if they need it (RAM table in `engine.md`).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
