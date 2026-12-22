# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- setup.md: the skill's `tools/skill.py` ignores arguments and exits 0, so `python tools/skill.py emu.py ... --smoke` reads as a pass without running anything. This repo's copy runs the named script.
- setup.md: the template's `.gitignore` ignores `tools/emu-config/` through `tools/*/`; add `!tools/emu-config/`.
- pipeline.md §Recon: a small action game can have no strings at all. When relative search finds nothing and the ROM is mostly LZSS, unpack every block and read the tile sheets before looking for a font.
- pipeline.md §Recon: scanning every offset for size-prefixed LZSS blocks finds them all when "stream end and unpacked size both match exactly" is required; accepting short output let 39 false blocks in.
- graphics.md §Survey: Mode 7 graphics are 8bpp with map and tiles interleaved, so planar sheets show stripes. Take the odd bytes and render 64-byte linear tiles; a sound effect was hidden there.
- emulator-qa.md §Agent playtest: `play.py` with `--state` starts a session only without presses; send the first presses in a second call.
