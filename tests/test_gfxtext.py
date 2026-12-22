"""The extracted text pictures: they go back byte for byte, and no Japanese tile lies outside them."""
import sys
from collections import Counter
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import gfxtext  # noqa: E402
import lzss  # noqa: E402
from repack import repack  # noqa: E402

# Label tiles that also turn up outside the regions, looked at one by one: (block, tile) -> reason
WAIVED = {
    (0x99CAAB, 55): "last ッ of 98/3, cut off by the caption's length: never shown",
    (0x99CAAB, 75): "second ！ of 98/4, cut off the same way",
    (0x90D2FD, 10): "second ！ of 81/2, cut off the same way",
    (0x90D4C1, 31): "shadow of the last ょ of 81/8, cut off the same way",
    (0x90D4C1, 37): "！ of 81/9, cut off the same way",
    (0x90D4C1, 73): "second ！ of 81/11, cut off the same way",
    **{(0x949EE3, t): "wall texture, no text" for t in (128, 129, 131, 144, 176, 177, 178, 179)},
}


@pytest.fixture(scope="module")
def rom():
    if not lzss.ROM.is_file():
        pytest.skip("needs the ROM in rom/")
    return lzss.ROM.read_bytes()


@pytest.fixture(scope="module")
def blocks(rom):
    return {a: lzss.unpack(rom, a) for a in lzss.blocks()}


@pytest.fixture(scope="module")
def regions():
    return gfxtext.regions()


def test_pictures_go_back_byte_for_byte(rom, blocks, regions, tmp_path):
    assert gfxtext.extract(rom, tmp_path) == len(regions)
    edits = gfxtext.edits(rom, gfxtext.load(tmp_path), regions)
    assert set(edits) == {b for r in regions.values() for p in r.pieces for b, _, _ in p.srcs}
    for b, data in edits.items():
        assert data == blocks[b], f"{b:06X}"
    assert repack(rom, edits) == rom


def test_every_tile_is_written_from_its_picture(rom, blocks, regions, tmp_path):
    """Inverted pictures change every tile of the regions, every copy, and nothing else."""
    gfxtext.extract(rom, tmp_path)
    for path in tmp_path.glob("*.png"):
        region = regions[path.stem]
        im = Image.open(path)
        im.load()
        for x, y, _ in gfxtext.cells(region):
            box = (x * 8, y * 8, x * 8 + 8, y * 8 + 8)
            tile = im.crop(box)
            tile.putdata([v ^ (1 << region.bpp) - 1 for v in tile.tobytes()])
            im.paste(tile, box)
        im.save(path)
    edits = gfxtext.edits(rom, gfxtext.load(tmp_path), regions)
    allowed = {}
    for region in regions.values():
        for _, _, srcs in gfxtext.cells(region):
            for b, t in srcs:
                at = gfxtext.places(region.bpp, t)
                allowed.setdefault(b, set()).update(at if region.bpp == 8 else (o for row in at for o in row))
    for b, data in edits.items():
        assert {o for o in range(len(data)) if data[o] != blocks[b][o]} == allowed[b], f"{b:06X}"


def test_bad_pictures_are_refused(rom, regions, tmp_path):
    w, h = gfxtext.size(regions["title_menu"])
    bad = {
        "an unknown region": ("nothing.png", Image.new("P", (8, 8))),
        "the wrong size": ("title_menu.png", Image.new("P", (w + 8, h))),
        "true colour": ("title_menu.png", Image.new("RGB", (w, h))),
        "too many colours": ("title_menu.png", Image.new("P", (w, h), 16)),
        "ink on no tile": ("title_menu.png", Image.new("P", (w, h), 1)),
    }
    for why, (name, im) in bad.items():
        folder = tmp_path / why
        folder.mkdir()
        im.save(folder / name)
        with pytest.raises(ValueError):
            gfxtext.edits(rom, gfxtext.load(folder), regions)


def test_regions_and_text_cover_the_survey(regions):
    survey = {r["id"]: r for r in gfxtext.tsv(ROOT / "docs/re/graphics.tsv")}
    seen = {}
    for name, r in regions.items():
        for row in r.rows:
            seen.setdefault(row, set()).update(b for p in r.pieces for b, _, _ in p.srcs)
    assert set(seen) == set(survey)
    for row, found in seen.items():
        assert {int(b, 16) for b in survey[row]["blocks"].split()} <= found, row
    text = gfxtext.tsv(ROOT / "script/text.tsv")
    assert max(Counter(t["id"] for t in text).values()) == 1
    assert all(t["jp"] for t in text)
    assert {n for t in text for n in t["regions"].split()} == set(regions)


def test_captions_match_the_tables_of_the_game(rom, regions):
    a, b = lzss.off(0x988648), lzss.off(0x81A6A8)
    lengths = {f"cap98_{n:02d}": (rom[a + 4 * n], rom[a + 4 * n + 1]) for n in range(16)}
    lengths |= {f"cap81_{n:02d}": (rom[b + 5 * n + 3], rom[b + 5 * n + 2]) for n in range(14)}
    for name in ("cap98_00", "cap98_07"):
        assert name not in regions
        del lengths[name]
    assert set(lengths) == {n for n in regions if n.startswith("cap")}
    for name, (first, length) in lengths.items():
        assert [srcs[0][1] for _, _, srcs in gfxtext.cells(regions[name])] == list(range(first, first + length)), name


def test_no_label_tile_outside_the_regions(blocks, regions):
    """Caption strips hold nothing else, no tile is in two regions, and no block has an unlisted copy of a label."""
    owner, art = {}, {2: {}, 4: {}}
    for name, r in regions.items():
        for _, _, srcs in gfxtext.cells(r):
            for b, t in srcs:
                assert (b, t) not in owner, f"{name} and {owner[b, t]} share {b:06X} tile {t}"
                owner[b, t] = name
                if r.bpp != 8:
                    size = 8 * r.bpp
                    raw = blocks[b][t * size:t * size + size]
                    if len(set(gfxtext.get(raw, r.bpp, 0))) > 2:  # flat or two-colour tiles recur by chance
                        art[r.bpp][raw] = name
    strips = {b for (b, _), n in owner.items() if n.startswith("cap")}
    stray = {(b, t): "caption strip" for b in strips for t in range(len(blocks[b]) // 16)
             if any(blocks[b][t * 16:t * 16 + 16]) and (b, t) not in owner}
    for b, data in blocks.items():
        if b not in strips:
            for t in range(len(data) // 32):
                if data[t * 32:t * 32 + 32] in art[4] and (b, t) not in owner:
                    stray[b, t] = art[4][data[t * 32:t * 32 + 32]]
    stray = {k: v for k, v in stray.items() if k not in WAIVED}
    assert not stray, "\n".join(f"{b:06X} tile {t}: {n}" for (b, t), n in sorted(stray.items()))
