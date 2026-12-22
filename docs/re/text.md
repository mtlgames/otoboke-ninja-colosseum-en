# Text

**The game has no strings, no font and no text encoding.** Every word is a picture: a pre-drawn tile strip, a sprite
sheet or a background. The translation is a graphics job; `docs/re/graphics.tsv` is the full list.

- How far proven: **verified** for everything reached (each screen in `graphics.tsv` was opened in Mesen and its tiles
  found in a decompressed block). Relative search for kana over the raw ROM gives no real hit, and the intro caption and
  the title menu read no per-character data (`snes_romreads.lua`; the other screens were not logged).
- The credits use A-Z tiles (`$9B:A375`, rows 0-1) through a stored tilemap, already in English.

## Caption strips (story text)

One line of 2bpp 8x8 tiles per caption, drawn on BG3 below the picture. Two tables place them, both **verified** (the
decoded columns match the shots of the intro, the four cutscenes and the ending).

`$98:8648`, 4 bytes per entry, entry 0 = clear; routine `$98:85BB` (A = entry), used by the intro and the ending:

| byte | meaning |
|---|---|
| 0 | first tile |
| 1 | length in tiles |
| 2 | column (0-31) |
| 3 | row |

`$81:A6A8`, 5 bytes per entry, routine `$81:A65C` (A = entry), used by the four cutscenes: x px, y px, length in tiles,
u16 tilemap word of the first tile ($3C00 | tile). `$81:A638` clears the line.

Both write consecutive tile numbers into the map at `$7E:F000`, which the NMI uploads to VRAM word `$0800`.
Room for English: a caption block holds 256 tiles (intro, ending) or 80/32 (cutscenes; the upload size is set in code),
a screen line is 32 tiles, and the picture leaves rows 20-27 free.

| Entry | Block | Tiles | Col,row | Japanese |
|---|---|---|---|---|
| 98/1 | 99CAAB | 0-6 | 12,20 | ナニよ　アレ？ |
| 98/2 | 99CAAB | 16-36 | 6,20 | （ひでんのしょ）は　いただいて　　いくぞ！！ |
| 98/3 | 99CAAB | 48-54 | 10,20 | フハハハハハー |
| 98/4 | 99CAAB | 64-74 | 10,22 | ここまで　おいでーだ！ |
| 98/5 | 99CAAB | 80-89 | 10,20 | らん！　おいかける？ |
| 98/6 | 99CAAB | 96-101 | 10,22 | もちろん！！ |
| 81/0 | 90D26F | 0-5 | 13,20 | やったね！！ |
| 81/1 | 90D26F | 16-19 | 14,20 | えっ？！ |
| 81/2 | 90D2FD | 0-9 | 11,20 | さぁかんねんおしっ！ |
| 81/3 | 90D2FD | 16-27 | 10,20 | こ　これはおかえしします |
| 81/4 | 90D2FD | 32-35 | 14,20 | どれどれ |
| 81/5 | 90D2FD | 48-51 | 14,20 | ああっ！ |
| 81/6 | 90D2FD | 64-71 | 12,20 | なんなのョこれ！ |
| 81/7 | 90D4C1 | 0-10 | 11,20 | こんなのらくしょうョ！ |
| 81/8 | 90D4C1 | 16-30 | 6,20 | さぁ！！おとなしく　ひでんのしょ |
| 81/9 | 90D4C1 | 32-36 | 21,20 | をだすのよ (continues 81/8 on the same line) |
| 81/10 | 90D4C1 | 48-62 | 9,20 | ひ　ひでんのしょ　は　あそこに |
| 81/11 | 90D4C1 | 64-72 | 12,20 | さぁ！いくわよっ！ |
| 81/12 | 90D754 | 0-15 | 8,20 | さぁ！ひでんのしょをだしなさいっ！ |
| 81/13 | 90D754 | 16-24 | 13,20 | ああっ！！！！ |
| 98/8 | 99ED40 | 0-10 | 10,20 | ごっごめんなさいっっ！ |
| 98/9 | 99ED40 | 16-22 | 12,20 | うわぁぁぁぁっ |
| 98/10 | 99ED40 | 32-43 | 10,20 | ついに　とりもどしたね！ |
| 98/11 | 99ED40 | 48-54 | 9,20 | おやかたさま！ |
| 98/12 | 99ED40 | 64-77 | 9,22 | ぶじ　とりもどしてきました！ |
| 98/13 | 99ED40 | 80-81 | 15,20 | うむ |
| 98/14 | 99ED40 | 96-111 | 8,20 | そのけがはどうなさったのですか？ |
| 98/15 | 99ED40 | 112-123 | 8,22 | いや　ちょっとな・・・・ |

The table shows what the game draws: the strips of 98/3, 98/4, 81/2, 81/9 and 81/11 hold one more ッ or ！ that the
entry's length cuts off. `script/text.tsv` has the same lines with speakers and notes; `tests/test_gfxtext.py` compares
their tiles with both tables.

Entry 98/7 has length 0. Every other entry is drawn by the game and has its own warp scene (`cap98_10` = 98/10). Speakers: the blue-haired and the blonde kunoichi, the masked thief, the clan master in the ending.
らん (Ran) is the only character name in the game's text.
