# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate, not started. Last build: identical to the dump, no English in it yet (2026-12-23).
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
  - Phase 5 (engine and marker build): captions are typeset from `en` of `script/text.tsv` with `gfx/font8.txt`
    (`tools/captions.py`: new strips, both placement tables, colours per scene). Labels that English lays out differently have
    their cut in `gfx/regions_en.tsv` and their sprite lists and tilemaps in `tools/layout.py`, all in place, no new code in the
    ROM. `build.py --marker` shows every id at full box size: all 107 scenes toured, every box framed, the glyph torture lines
    (cap98_12, 14, 15) read right; the 27 scenes without text look like the original's (in 12 stages the enemies stand
    elsewhere, probably because loading takes a few frames more or less). Budgets: `max` in `script/text.tsv`, notes
    and shots in `docs/boxes.tsv`, gate `tools/box_gate.py`.
- **Next:** phase 6. Fill `en` for the captions (all of a block or none; `python -X utf8 tools/captions.py` lists widths and
  fails on overflow) and the labels, glossary first; then draw the label pictures into `gfx/en/<region>.png` (`region` names
  and canvas sizes from `gfxtext.english()`, i.e. `regions_en.tsv` over `regions.tsv`; palettes and style from
  `work/gfx/jp/`). `tools/batches.py` still has to be copied from the skill and set up. Wording the layouts were cut for:
  VS MODE / SCENARIO MODE 1P, 2P / PASSWORD; HOW MANY PLAYERS? with "2P"; HOW MANY WINS? with WIN (1) and WINS (2-5); match card
  "3 WIN MATCH"; score edges START and one vertical word for 免許皆伝; GAME OVER from the letters G A M E O V R; PASSWORD,
  CONTINUE, WRONG, END. `vs_digits` gets no picture (numerals stay); the wallpaper copies the logo.
- **Speakers** in `text.tsv` are read off the pictures, not proven: which of the two girls talks is left open (`kunoichi`).
- **For phase 9:** warp.lua has no god mode; add one for the playtesters if they need it (RAM table in `engine.md`).
- **Open bugs:** none.
- **Waiting on the user:** nothing.
