# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| text.md | no strings in this game; caption strips, their placement tables, all captions transcribed | verified |
| compression.md | LZSS format, block pointers, free space | verified; the in-ROM free space is a guess and unused |
| engine.md | scene bytes and warps, sprite lists, main loop | verified, a few steps only read in code |
| graphics.md, graphics.tsv | every Japanese element: block, tiles, how to reach it | verified on screen except the rows it names |
