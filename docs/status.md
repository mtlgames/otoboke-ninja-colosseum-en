# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release, passed on 2026-12-23: v1.0 built and verified (patched ROM SHA-1 22c126d9). Published on
  2026-12-24 (D14): https://github.com/mtlgames/otoboke-ninja-colosseum-en/releases/tag/v1.0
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
  - Phase 6 (translate): 28 captions and 33 labels in `script/text.tsv` (`tools/batches.py`), glossary, synopsis, voice table.
    Reviewed by claude:claude-opus-5-6:high: batch approved, both story chapters `ok` (`work/qa/story/`, not in git), Minors
    settled in `docs/polish.md`. 24 label pictures drawn by `tools/draw_labels.py` into `gfx/en/` and already in the build.
    54 cold-boot scenes looked at in `work/states_en/`; 8 of them again after the last fixes. The harness's review then
    failed the phase; fixed since: the title menu overwrote the last sprite of the copyright line (28 sprites for the four
    lines, not 29; 1P and 2P are one sprite each, and a test holds the rest of the list), the cursor star covered the S of
    WINS (narrower letters), and the survey had missed 悪 on the helmet in the ending (row `ending_helmet`, now EVIL).
    Chapter 02 was regenerated with that row and reviewed again: `ok`. After any edit of `script/text.tsv`, run
    `batches.py chapters` and `qa_gate.py init` before the phase 6 check, or it passes on the old chapter files.
  - Phase 7 (insert, fit, check): `tests/test_english.py` does `romdiff.py`'s job on the English and the marker build, tighter:
    only the edited blocks, their pointers and the known tables may change, and every block a pointer reaches unpacks to its
    edit or to the original. It runs in `tools/check.py`, so in the pre-commit hook too.
  - Phase 8 (QA): `tools/tour.py` boots all 108 scenes and 12 played-out flows (intro, cutscenes, ending with credits, match, round,
    time up, stage clear, game over) cold, on the English build and on the original (`--jp`). `textcover.py` counts a label as reached
    when the game unpacks its block: all 88 reached, none waived. `tools/centred.py` measures 37 centred texts.
    `tools/review_tour.py NAME` sends sheets without a verdict to the review agent (claude:claude-opus-5-6:high), beside the
    original's. It found, and these are fixed: a third 悪 on the thief's helmet in the intro (row `intro_helmet`, now EVIL), WIN and
    WINS read as stripes (redrawn), WINNER and the match headings off the middle, two-coloured EVIL, and the faces on the game over
    menu 8 px left of PASSWORD (one operand, `layout.FACES_X`). The light stripes over the stage 8 scroll came from the warp, not
    the game: cutscene warps now go through the boss. No stress saves: the game has no save, names or variable text.
  - Phase 9 (release): `tools/release.py --version 1.0` passes and writes `release/Otoboke_Ninja_Colosseum_EN_v1.0.zip` (patch and
    `docs/release-readme.txt`). Three agent playtesters played the scenario to the credits, two-player mode, game over with
    passwords, and VS (`docs/bugs.md`: one small overlap, fixed). `tools/debug/cheat.lua` lets a tester win with Select.
  - Human QA: the owner played the release build on 2026-12-24 and filed no reports ("all good").
- **Next:** only player bug reports (GitHub issues). `tools/clean.py` ran after publishing: fetch the emulator, asar and flips
  again (`fetch_emu.py`), copy `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`, and rebuild; `textcover.py`
  needs a new tour. Any later change of graphics or code makes every sheet stale: run the tour again (10 to 25 minutes), then `review_tour.py` with a new name (sheets with the same pixels keep
  their verdict), then the release with `--force` or a new version.
- `gfx/en/` keeps pieces of the original art where a label sits in a picture (faces, helmet, scroll, blast, question mark).
- **Speakers** in `text.tsv` are read off the pictures, not proven: which of the two girls talks is left open (`kunoichi`).
- **Open bugs:** none.
- **Waiting on the user:** nothing. The owner was told that the title logo (D10), the brush mark 吽 (D12) and the tiny helmet
  marks (D13) stay Japanese, and had v1.0 published that way.
