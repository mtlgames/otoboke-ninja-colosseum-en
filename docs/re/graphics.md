# Graphics text survey

The list is `graphics.tsv` (one row per element: block, tiles, how it is drawn, how to reach it, Japanese). `blocks` are
the CPU addresses `tools/lzss.py extract` uses as file names; rows and columns count 8x8 tiles, 16 per row.

How it was made:
- **Static:** every one of the 152 LZSS blocks rendered with `tools/blocksheet.py` (4bpp, the caption blocks 2bpp) and
  read by eye; the ROM outside the blocks holds no tiles. `$99:B444` and `$95:C1B5` are Mode 7 (map and tiles
  interleaved) and `$80:95D7`, `$80:9DEF`, `$80:A5FE` belong to the INTEC logo.
- **On screen:** intro, title, menu, VS setup to winner, scenario play, pause, password, game over, all four cutscenes,
  ending and credits, by play or by the warps in `engine.md`.

Already English, no work: INTEC logos, Push Start, copyright line, GAME START, COM/MAN, TIME, PAUSE, 1up, OH!, CAUTION,
credits.

Every row is reachable from a cold boot by a named scene (`tools/debug/scenes.tsv`; the captions one by one as `cap...`).
Phase 2 added what recon had not seen on screen: the fallen-player portraits in all eight VS tilesets, the four winners,
and every scenario stage and boss. The stages show no other lettering, except a wooden post in `$84:A8AB` (bytes
5060-50FF and below) with yellow marks too small to read: **guess**, decoration.

Unused letters: `$8E:DD1A` also holds や, な, し for a やりなおし label nothing was seen to draw.
