# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- emulator-qa.md §Agent playtest: a "Select wins this" cheat (poke the step after a stage, a boss or a match) let one tester see a whole action game in 43 calls. Poke only players still in: a second knock-out broke the players-left count and the round never ended.
- pipeline.md §Release: `release.py` refuses to overwrite its own output, so the check in `status.json` that a harness runs again needs `--force`.

- translation.md §Story pass: `qa_gate.py check` hashes the chapter files, not the script, so a row added after the pass goes unnoticed until `batches.py chapters` and `qa_gate.py init` run again.
- setup.md: the skill's `tools/skill.py` ignores arguments and exits 0, so `python tools/skill.py emu.py ... --smoke` reads as a pass without running anything. This repo's copy runs the named script.
- setup.md: the template's `.gitignore` ignores `tools/emu-config/` through `tools/*/`; add `!tools/emu-config/`.
- pipeline.md §Recon: a small action game can have no strings at all. When relative search finds nothing and the ROM is mostly LZSS, unpack every block and read the tile sheets before looking for a font.
- pipeline.md §Recon: scanning every offset for size-prefixed LZSS blocks finds them all when "stream end and unpacked size both match exactly" is required; accepting short output let 39 false blocks in.
- graphics.md §Survey: Mode 7 graphics are 8bpp with map and tiles interleaved, so planar sheets show stripes. Take the odd bytes and render 64-byte linear tiles; a sound effect was hidden there.
- emulator-qa.md §Agent playtest: `play.py` with `--state` starts a session only without presses; send the first presses in a second call.
- emulator-qa.md §Debug tool: `scene_states.py` lets the warp script end the run (`L.stop()` once the scene has settled): one generous `--frames` cap then fits every scene, short scenes stay short and the proof shot lands on the right frame.
- emulator-qa.md §Debug tool: forcing a scene straight from the title kept the title's colour math and tinted it; enter through a step that resets the PPU, and compare one warped screen with the same screen reached normally.
- emulator-qa.md §Debug tool: a boss may reuse the VRAM of the stage before it: a direct warp shows garbage tiles that look like a broken build. Load the stage before, then run its stage-clear step.
- pipeline.md §Identity: when a stream is Okumura LZSS (ring start $FEE), port the stock LZSS.C encoder, binary tree included, before trying greedy variants: it gave all 152 original blocks byte for byte here, where a nearest-longest greedy search did not.
- pipeline.md §Identity: a pointer writer passes an identity test without doing anything. Build a ROM with every block moved and the old copies blanked, warp to every scene and compare the proof shots with the original run (`tools/cmp_states.py`).
- graphics.md §Survey: rows named by eye missed part of a word (a 2-tile strip stored 20 rows further on) and a second copy of a label sheet. Lay each label out as on the screen (sprite list, tilemap from a VRAM dump) and search every block for its tiles before calling the survey done.
- graphics.md §Edit and re-import: indexed PNGs whose pixel value is the colour number need no palette matching and round-trip byte for byte; palettes are then for viewing only.
- pipeline.md §Marker: a game whose text is all pictures gets a marker build too: frame every region on its last pixel and write its name inside. It showed which of two identical copies of a tile sheet a screen really reads (one is loaded over the other in VRAM).
- pipeline.md §Marker: pre-drawn captions may be drawn over each other without clearing: a shorter English line leaves the ends of the last one standing. List the clears next to the draws, pad the rest.
- graphics.md §Edit and re-import: check the palette bits of every map cell a label covers, also the cells that are empty in Japanese: one had the wrong palette and nobody could see it.
- platform-snes.md: the metasprite format's size bit may be unused by the label you replace: one 32x32 sprite per letter instead of four 16x16 let a longer word fit the original list.
- emulator-qa.md §Debug tool: don't rebuild a ROM while `scene_states.py` tours it; with a full machine-wide slot queue, tour the scenes that show text first and the rest in a second run.
- pipeline.md §Extract: transcribe captions from a zoomed emulator shot, not only from the tile strip: the game's own length table cut the last character off five lines.
- translation.md §Review: `batches.py pairs` prefers `work/tl/bNNN.out.tsv` over the script, so after `fix` a second review reads the old English: delete the merged out file first.
- graphics.md §Lettering: cut small caps (under 16 px) from a big render with BOX and a threshold near 160, larger ones near 118; one threshold for all closed the hole of R into an A at 11 px.
- graphics.md §Survey: a tile that looks the same as a wall tile is not shared until a tilemap says so; read the map before keeping text off it.
- translation.md §Review: `qa_gate.py verdict` reads any bullet under "#### Critical"/"#### Important" as a finding, so "None." followed by praise bullets became `issue`; tell reviewers to write only "None." there.
- emulator-qa.md §Debug tool: a warp that skips the scene before a cutscene can show stripes of stale tiles; both ROMs show them, so "same as the original" passes it. Play one natural entry on the original before calling it the game's own.
- emulator-qa.md §Hooks: `SHOTS`, `MASH` and the like are globals of the emu.py driver and `--var` refuses them: name a warp script's own variables otherwise (`TAKE`, `TAP`).
- emulator-qa.md §Reading screenshots: `sheet.py --div 2` drops every other column, so 1-pixel vertical lines vanish from the sheet; look for them at `--div 1`.
- emulator-qa.md §Text coverage: a game whose text is all pictures can still use `textcover.py`: log the address each unpack routine gets and list every label under the block that holds it.
- emulator-qa.md §Long runs: with several projects on one machine emu.py fails to start with 0xC0000142 (too many processes on the desktop) although it queues for slots: the queue waits in processes. Keep the tour's own pool at about 5 and make it resumable.
- emulator-qa.md §Visual QA: reviewers report "wrong palette" where checkerboard dithering is scaled down in the sheet (left and right alias differently). Diff the two shots pixel by pixel before looking for a palette bug, and name the areas in the brief.
- graphics.md §Survey: writing as part of scenery slipped past two read-throughs of the tile sheets three times (a kanji on a helmet, small and tilted copies of it, a floor emblem). Look at every scene of the original at 2x with "is there any writing in the picture?" as the only question.
- graphics.md §Lettering: in 26 px, letters 18 px high read better than 22; letters much taller than wide turn into stripes, and a W needs its middle stroke to stop halfway.
- graphics.md §Edit and re-import: when a new sprite list replaces part of an old one, assert that the rest of the list equals the original; a test that allows the range you counted yourself repeats your miscount (one sprite of a copyright line was lost that way).
