"""Check the desktop and web fonts using HarfBuzz and FontTools."""

from io import BytesIO
from itertools import permutations
from pathlib import Path
from string import ascii_lowercase

import uharfbuzz as hb
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parents[1] / "fonts"
AXES = {
    "SPED": (0, 40, 100),
    "JOIN": (0, 50, 100),
    "PENW": (0, 50, 100),
    "SLNT": (-10, 0, 10),
    "BASE": (0, 30, 100),
    "SPAC": (0, 50, 100),
    "NEAT": (0, 50, 100),
}


def shape(font, text, **features):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features)
    names = [font.get_glyph_name(info.codepoint) for info in buf.glyph_infos]
    return names, sum(pos.x_advance for pos in buf.glyph_positions)


def check_web_font(desktop, web_path):
    # WOFF2 changes the head checksum, timestamp and transform flag.
    with TTFont(web_path, recalcTimestamp=False) as web:
        assert web.flavor == "woff2"
        assert set(web.keys()) == set(desktop.keys())
        for tag in desktop.reader.tables:
            if tag != "head":
                assert desktop.getTableData(tag) == web.getTableData(tag), (
                    web_path,
                    tag,
                )
        assert web["head"].unitsPerEm == desktop["head"].unitsPerEm


def check_variations(font):
    axes = {
        axis.tag: (axis.min_value, axis.default_value, axis.max_value)
        for axis in font.face.axis_infos
    }
    assert axes == AXES, axes

    def measure(tag, value):
        font.set_variations({tag: value})
        glyph = font.get_nominal_glyph(ord("a"))
        return font.get_glyph_extents(glyph), font.get_glyph_h_advance(glyph)

    for tag, (low, _, high) in axes.items():
        assert measure(tag, low) != measure(tag, high), tag
    font.set_variations({})
    for pair in ("er", "of", "ow", "tt", "es"):
        plain, _ = shape(font, pair)
        joined, _ = shape(font, pair, dlig=True)
        assert len(plain) == 2 and len(joined) == 1, (pair, plain, joined)


def check_study(v4):
    # HarfBuzz needs the decompressed font for shaping.
    with TTFont(FONTS / "AllographV5-Study.woff2", recalcTimestamp=False) as web:
        assert web.flavor == "woff2"
        with TTFont(FONTS / "AllographV4-Regular.ttf") as original:
            for tag in ("cmap", "glyf", "hmtx", "GPOS", "fvar", "gvar"):
                assert web.getTableData(tag) == original.getTableData(tag), tag
        data = BytesIO()
        web.flavor = None
        web.save(data)
    study = hb.Font(hb.Face(data.getvalue()))
    check_variations(study)

    checked = 0
    for x, y in permutations(ascii_lowercase, 2):
        text = (x + y) * 8
        old, _ = shape(v4, text)
        new, _ = shape(study, text)
        if len(old) != len(text):  # th or ht creates a standard ligature.
            assert new == old, text
            continue
        assert len(new) == len(text)
        assert len(set(new[::2])) == len(set(new[1::2])) == 8, text
        checked += 1
    assert checked == 648
    for text in ("nnnnnnnn", "a a", "a.a", "0123456789", "11:22 $12.50?!"):
        assert shape(study, text) == shape(v4, text), text
    for text in ("hahaha", "banana", "minimum"):
        assert shape(study, text, calt=False) == shape(v4, text, calt=False)
        assert shape(study, text)[0] != shape(v4, text)[0]
    print(f"PASS: V5 study ({checked} alternating pairs)")


def main():
    widths = []
    for version, count in enumerate((100, 182, 409, 415), start=1):
        path = FONTS / f"AllographV{version}-Regular.ttf"
        with TTFont(path, recalcTimestamp=False) as desktop:
            if version >= 3:
                web = (
                    path.with_suffix(".woff2")
                    if version == 3
                    else FONTS / "AllographV4.woff2"
                )
                check_web_font(desktop, web)
            assert desktop["name"].getDebugName(1) == f"Allograph V{version}"
            assert len(desktop.getGlyphOrder()) == count
            assert set(range(32, 127)) <= set(desktop.getBestCmap())

        font = hb.Font(hb.Face(path.read_bytes()))
        widths.append(shape(font, "handwriting")[1])
        if version >= 2:
            if version == 2:
                repeated, _ = shape(font, "nnnnnnnn")
                assert len(set(repeated)) >= 3, repeated
                letters, _ = shape(font, "haha")
                assert letters[0] != letters[2] and letters[1] != letters[3], letters
            else:
                # V3 and V4 select forms by context, which can repeat for "haha".
                repeated, _ = shape(font, "nnnnnnnnnnnn")
                assert len(set(repeated)) == 8, repeated
                words, _ = shape(font, "banana banana")
                assert words[:6] != words[7:], words
            text = "the different handwriting all"
            glyphs, width = shape(font, text)
            for name in ("th", "ff", "ing", "ll"):
                assert any(g.startswith(name + ".liga") for g in glyphs), glyphs
            assert width != shape(font, text, kern=False)[1]
        if version == 4:
            check_variations(font)
            check_study(font)
        print(f"PASS: V{version} ({count} glyphs)")
    assert widths[0] != widths[1]


if __name__ == "__main__":
    main()
