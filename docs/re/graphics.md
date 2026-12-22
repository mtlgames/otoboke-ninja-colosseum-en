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

Not seen on screen yet: the fallen-player portraits (`portrait_out`, found in the tilesets only), the winner screen of
characters 2-4 and scenario stages past the first. The stage tilesets were read as sheets and show no other lettering,
except a wooden post in `$84:A8AB` (bytes 5060-50FF and below) with yellow marks too small to read: **guess**, decoration.

Unused letters: `$8E:DD1A` also holds や, な, し for a やりなおし label nothing was seen to draw.
