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

The floor emblem of the last arena (scene `boss17`) carries a brush mark, read as 吽, a mantra syllable, under pillars that
never go away, in a ring of mirrored squiggles. Scenery, kept (D12). Phase 1 missed it. The thief's helmet has its 悪 in far
shots too, 7 to 9 px of scribble (cave: `$99:B444`; ending: `$9B:D785`, two copies of each pose), kept (D13). In phase 8 the
review agent looked through every stage, boss, VS arena and story picture of the original for writing: nothing else.

Unused letters: `$8E:DD1A` also holds や, な, し for a やりなおし label nothing was seen to draw. The boxed marks between the
heads in `$9A:A8D0` are the artist's and never on screen; `$9C:E428` is an unused palette test.

## Pictures (phase 4)

`gfx/regions.tsv` cuts the survey into 55 regions, each one picture laid out as on the screen (sprite lists and tilemaps
read from the game). `tools/gfxtext.py` exports them and puts edited ones back, into every copy; its docstring has the
format. Checked by `tests/test_gfxtext.py`: byte-exact round trip, every survey row covered, and no identical tile of a
label in any of the 152 blocks outside its region. A redrawn copy (other pixels) would escape that search, so all graphics
blocks were read by eye a second time in phase 4.

Drawing notes:
- Regions built from shared letters (`title_menu`, `vs_units`, `vs_digits`, `vs_rounds_title`, `big_kana_*`, `small_kana`)
  are letter stocks, not finished words. English cuts them into words instead: `gfx/regions_en.tsv` (its rows replace those
  of `regions.tsv`) says which tiles hold which word, `tools/layout.py` writes the sprite lists and tilemaps, all in place of
  the originals. **Verified** with the marker build (`build.py --marker`: each region shows its name in a frame).
- Sizes, with the scene that shows each: `docs/boxes.tsv`. The digits 1-5 (`vs_digits`, top of `score_rounds`) stay as
  they are: draw no English picture for `vs_digits`.
- The VS setup screens load `$88:E5E8` over rows 48-63 of `$88:B063` in VRAM, so 人, 勝負 and one 回 on the background are the
  tiles that the match card uses as sprites. English: 1回 and the card share one unit picture (`vs_units`), the title of the
  rounds screen has its own right half.
- Tilemaps: `$94:93C8` VS setup (left page players, right page rounds, lower half character select), `$94:B6D5` left page
  game over menu, right page password. Both screens use 16x16 cells, so words sit on a 16 px grid.
- Blank parts of three Japanese pictures are in use elsewhere, so English must stay off them (`regions_en.tsv` leaves the
  first two out): the upper right 16x16 cell of 優勝 fills the winner screen's background, the top 8 px of ちゅどーん show
  below the thief before the blast, and the left piece of the スカ scroll appears mirrored at the right end.
- The game over lists `$92:CAFC`-`$92:CD30` are five frames of a wave; English uses one 32x32 sprite per letter.
- `caution`: every tile is free. Nine of them look like the wall's (tiles 80-83, 90, B0-B3) but its map `$94:B179` uses them
  only inside the picture.
- `title_logo` and `wallpaper` stay Japanese (docs/decisions.md D10). Everything else is drawn by `tools/draw_labels.py`.
