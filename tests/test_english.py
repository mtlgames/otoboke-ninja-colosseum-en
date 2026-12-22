"""English captions and labels: the font, the budgets, the tiles they take and where the ROM changes."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path += [str(ROOT), str(ROOT / "tools")]
import build  # noqa: E402
import captions  # noqa: E402
import draw_labels  # noqa: E402
import gfxtext  # noqa: E402
import layout  # noqa: E402
import lzss  # noqa: E402
import marker  # noqa: E402
from repack import repack  # noqa: E402


@pytest.fixture(scope="module")
def rom():
    if not lzss.ROM.is_file():
        pytest.skip("needs the ROM in rom/")
    return lzss.ROM.read_bytes()


def test_font_has_every_printable_character_once():
    assert set(captions.FONT) == {chr(c) for c in range(32, 127)}
    shapes = {c: tuple(rows) for c, rows in captions.FONT.items()}
    assert len(set(shapes.values())) == len(shapes)


def test_long_lines_are_refused(rom):
    lines = marker.lines()
    with pytest.raises(ValueError, match="more than 240"):
        captions.captions(rom, lines | {"cap98_01": "W" * 41})
    with pytest.raises(ValueError, match="is full"):
        captions.captions(rom, lines | {f"cap81_{n:02d}": "W" * 40 for n in range(2, 7)})
    with pytest.raises(ValueError, match="have no English"):
        captions.captions(rom, {"cap98_01": "What was that?"})


def test_a_caption_covers_the_one_it_replaces():
    place = captions.layout({"cap81_04": "Let me see that...", "cap81_05": "Ah!", "cap81_06": "What?"})
    assert place["cap81_04"] == place["cap81_05"] == place["cap81_06"]


def test_english_regions_take_free_tiles_only(rom):
    """Tiles of the Japanese label itself or blank ones, and no tile twice."""
    jp, seen = {}, {}
    for name, r in gfxtext.regions().items():
        jp |= {bt: name for _, _, srcs in gfxtext.cells(r) for bt in srcs}
    for name, r in gfxtext.english().items():
        for _, _, srcs in gfxtext.cells(r):
            for b, t in srcs:
                assert (b, t) not in seen, f"{name} and {seen[b, t]} share {b:06X} tile {t}"
                seen[b, t] = name
                if (b, t) not in jp:
                    assert not any(lzss.unpack(rom, b)[t * 32:t * 32 + 32]), f"{name}: {b:06X} tile {t} is in use"
    assert not {(0x8FDAD0, t) for t in (0x12E, 0x12F, 0x13E, 0x13F)} & set(seen)  # fills the winner's background


@pytest.mark.parametrize("texts", [lambda: (captions.english(), gfxtext.load()),
                                   lambda: (marker.lines(), marker.pictures())], ids=["english", "marker"])
def test_only_edited_blocks_and_tables_change(rom, texts, monkeypatch):
    """No byte outside the edited blocks, their pointers and the known tables; every block, moved or not, unpacks through
    each of its pointers to its edit or to the original."""
    edits = {}
    monkeypatch.setattr(build, "repack", lambda image, new: edits.update(new) or repack(image, new))
    out = build.build(rom, *texts())
    ok = {0x7FD7, *range(0x7FDC, 0x7FE0)}  # header: size and checksum
    for a, refs in lzss.blocks().items():
        if a in edits:
            at = lzss.off(a)
            ok |= {*range(at - 2, at + int.from_bytes(rom[at - 2:at], "little"))}
            ok |= {lzss.off(p) + i for p, q in refs for i in range(2)} | {lzss.off(q) for p, q in refs}
        for p, q in refs:
            new = out[lzss.off(q)] << 16 | int.from_bytes(out[lzss.off(p):lzss.off(p) + 2], "little")
            data = lzss.decompress(out, lzss.off(new), cut=a == lzss.CUT)
            assert data == (edits[a] if a in edits else lzss.unpack(rom, a)), f"{a:06X}"
    for at, size in ((captions.TABLE98, 64), (captions.TABLE81, 70), (captions.FILLS, 8), (layout.MENU_LIST, 140), (layout.FACES_X, 1),
                     *((a, 141) for a in layout.OVER_LISTS)):
        ok |= {*range(lzss.off(at), lzss.off(at) + size)}
    assert not [hex(i) for i in range(len(rom)) if out[i] != rom[i] and i not in ok]


def test_title_menu_keeps_the_copyright_line(rom):
    """Sprites 28-40 of the menu's list and its end byte."""
    out, at = build.build(rom, captions.english(), gfxtext.load()), lzss.off(layout.MENU_LIST)
    assert rom[at + 205] == 0x80
    assert out[at + 140:at + 206] == rom[at + 140:at + 206]


def test_every_text_is_english(rom):
    """Each region has its picture in gfx/en/, redrawn, unless draw_labels.KEPT says otherwise; all of it builds."""
    pictures, jp = gfxtext.load(), gfxtext.regions()
    labels = {n for n in gfxtext.english() if not n.startswith("cap")}
    assert set(pictures) == labels - draw_labels.KEPT
    assert len(captions.english()) == 28
    blocks = {b: lzss.unpack(rom, b) for r in jp.values() for p in r.pieces for b, _, _ in p.srcs}
    pals = gfxtext.palettes()
    for name in set(pictures) & set(jp):
        assert pictures[name].tobytes() != gfxtext.render(name, jp[name], blocks, pals).tobytes(), name
    build.build(rom, captions.english(), pictures)


def test_no_english_leaves_the_rom_alone(rom):
    assert build.build(rom, {}, {}) == rom
