"""Where the English labels stand: sprite lists and tilemaps for the regions of gfx/regions_en.tsv that words are set from.

Each function runs when the English picture of its region is in the build. Everything fits in place of the Japanese one.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
import lzss  # noqa: E402

BLANK = 0x1EE0  # "nothing" in the map of the password and game over screens
MENU_LIST, MENU_OLD = 0x98A70F, 28  # sprites 0-27 are the four lines, 28-40 the copyright line; no room to grow
FACES_X = 0x83BB00  # x of the last password face on the game over menu: LDA #$00A0
OVER_LISTS = (0x92CAFC, 0x92CB89, 0x92CC16, 0x92CCA3, 0x92CD30)  # five frames of the bounce


def sprite(dx, dy, tile, attr, big=False):
    return bytes([int(big), dx & 0xFF, dy & 0xFF, tile & 0xFF, attr & 0xFE | tile >> 8])


def title_menu(rom, patches, block):
    """Four lines of words from the picture title_menu; x and y as in the original, 16x16 sprites."""
    vs, mode, one, two, scenario, password = (0xE8, 2), (0xC8, 3), (0xCE, 1), (0x1EA, 1), (0x1C6, 5), (0x1E0, 5)
    at = lzss.off(MENU_LIST)
    attr = rom[at + 4]
    out = b""
    for dy, words in ((-28, ((-64, vs), (-36, mode))),
                      (-8, ((-64, scenario), (16, mode), (64, one))),
                      (12, ((-64, scenario), (16, mode), (64, two))),
                      (32, ((-64, password),))):
        for x, (tile, n) in words:
            out += b"".join(sprite(x + 16 * i, dy, tile + 2 * i, attr) for i in range(n))
    assert len(out) == 5 * MENU_OLD
    patches[MENU_LIST] = out


def big_kana_over(rom, patches, block):
    """GAME OVER from 32x32 sprites; a wave runs through the letters, from the middle outwards like the original's."""
    letters = dict(zip("GAMEOVR", (0x40, 0x44, 0x48, 0x4C, 0x80, 0x84, 0x88)))
    attr = rom[lzss.off(OVER_LISTS[0]) + 4]
    wave = (0, 2, 5, 10, 16)  # how deep a letter hangs, by frame less its distance from the middle; 20 covers PASSWORD below
    for frame, at in enumerate(OVER_LISTS):
        out = b""
        for i, c in enumerate("GAMEOVER"):
            x = -118 + 28 * i + 12 * (i > 3)
            far = 3 - i if i < 4 else i - 4
            out += sprite(x, -16 + wave[max(0, frame - far)], letters[c], attr, big=True)
        patches[at] = out + b"\x80"


def cells(rows, at, tiles, attr):
    """Put 16x16 cells into a 32-wide map: `tiles` = their tile numbers, left to right."""
    row, col = at
    for i, t in enumerate(tiles):
        rows[row * 32 + col + i] = attr | t


def words_of(data):
    return [int.from_bytes(data[i:i + 2], "little") for i in range(0, len(data), 2)]


def edit_map(rom, block, address, change):
    rows = words_of(block(address))
    change(rows)
    block(address)[:] = b"".join(w.to_bytes(2, "little") for w in rows)


def big_kana_password(rom, patches, block):
    def change(rows):
        attr = rows[2 * 32 + 19] & 0xFC00
        cells(rows, (2, 18), [*range(0x00, 0x10, 2), *range(0x40, 0x48, 2)], attr)
        cells(rows, (3, 18), [*range(0x20, 0x30, 2), *range(0x60, 0x68, 2)], attr)
    edit_map(rom, block, 0x94B6D5, change)


def small_kana(rom, patches, block):
    patches[FACES_X] = b"\xA8"  # 8 pixels to the right, under the middle of PASSWORD as on the password screen
    password, go_on = [*range(0xC0, 0xCC, 2)], [*range(0xE0, 0xEC, 2)]
    wrong, end = [0xA8, 0xAA, 0xAC, 0xAE], [0xCC, 0xCE, 0xEC, 0xEE]

    def change(rows):
        attr = rows[5 * 32 + 5] & 0xFC00
        for row, cols in ((5, range(5, 11)), (10, range(4, 12)), (12, range(4, 12)), (11, range(18, 30))):
            for col in cols:
                rows[row * 32 + col] = BLANK
        cells(rows, (5, 5), password, attr)
        cells(rows, (10, 5), go_on, attr)
        cells(rows, (12, 6), end, attr)
        cells(rows, (11, 19), wrong + password, attr)
    edit_map(rom, block, 0x94B6D5, change)


def vs_units(rom, patches, block):
    """１回 gets the picture of the match card, so that it can say WIN and the others WINS."""
    def change(rows):
        for row, tile in ((11, 0x344), (12, 0x364)):
            cells(rows, (row, 24), [tile, tile + 2], rows[row * 32 + 24] & 0xFC00)
    edit_map(rom, block, 0x9493C8, change)


def vs_rounds_title(rom, patches, block):
    """The right half leaves the tiles it shares with the match card (勝負). The lower left cell of the question mark had
    the wrong palette, unseen because the Japanese one is empty there."""
    def change(rows):
        attr = rows[1 * 32 + 20] & 0xFC00
        cells(rows, (1, 24), range(0x88, 0x90, 2), attr)
        cells(rows, (2, 24), range(0xA8, 0xB0, 2), attr)
        cells(rows, (2, 28), [0x64], attr)
    edit_map(rom, block, 0x9493C8, change)


LAYOUTS = {f.__name__: f for f in (title_menu, big_kana_over, big_kana_password, small_kana, vs_units, vs_rounds_title)}


def layouts(rom, names, blocks):
    """Patches ({cpu address: bytes}) for the regions `names`; tilemaps are changed in `blocks` ({address: bytearray})."""
    def block(address):
        if address not in blocks:
            blocks[address] = bytearray(lzss.unpack(rom, address))
        return blocks[address]
    patches = {}
    for name in names:
        if name in LAYOUTS:
            LAYOUTS[name](rom, patches, block)
    return patches
