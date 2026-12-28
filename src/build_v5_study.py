"""Build the optional V5 letter study from the original V4 binary."""

from pathlib import Path
from string import ascii_lowercase

from fontTools.otlLib.builder import (
    buildCoverage,
    buildLookup,
    buildSingleSubstSubtable,
)
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables as ot

FONTS = Path(__file__).resolve().parents[1] / "fonts"
FAMILY = "Allograph Rhythm Study"


def add_returning_letters(font):
    """For x y x, advance three forms from the previous x when y is different."""
    cmap = font.getBestCmap()
    forms = {}
    for letter in ascii_lowercase:
        base = cmap[ord(letter)]
        forms[letter] = (
            [base]
            + [f"{base}.alt{i}" for i in range(1, 4)]
            + [f"{base}.v3_{i}" for i in range(4, 8)]
        )

    gsub = font["GSUB"].table
    lookups = gsub.LookupList.Lookup
    glyph_ids = font.getReverseGlyphMap()
    # One single-substitution lookup per destination form, shared by all letters.
    first_target = len(lookups)
    for i in range(8):
        mapping = {glyph: group[i] for group in forms.values() for glyph in group}
        lookups.append(buildLookup([buildSingleSubstSubtable(mapping)]))

    rules = []
    for letter, variants in forms.items():
        other = [g for key, group in forms.items() if key != letter for g in group]
        middle = buildCoverage(other, glyph_ids)
        current = buildCoverage(variants, glyph_ids)
        for i, previous in enumerate(variants):
            rule = ot.ChainContextSubst()
            rule.Format = 3
            # OpenType stores backtrack coverage nearest first.
            rule.BacktrackCoverage = [middle, buildCoverage([previous], glyph_ids)]
            rule.InputCoverage = [current]
            rule.LookAheadCoverage = []
            action = ot.SubstLookupRecord()
            action.SequenceIndex = 0
            action.LookupListIndex = first_target + (i + 3) % len(variants)
            rule.SubstLookupRecord = [action]
            rules.append(rule)

    # Apply after V4's own contextual selection. Spaces and ligatures break the rule.
    calt = next(
        r.Feature for r in gsub.FeatureList.FeatureRecord if r.FeatureTag == "calt"
    )
    calt.LookupListIndex.append(len(lookups))
    calt.LookupCount = len(calt.LookupListIndex)
    lookups.append(buildLookup(rules))
    gsub.LookupList.LookupCount = len(lookups)


def main():
    dest = FONTS / "AllographV5-Study.woff2"
    with TTFont(FONTS / "AllographV4-Regular.ttf", recalcTimestamp=False) as font:
        add_returning_letters(font)
        names = {
            1: FAMILY,
            3: FAMILY + " Regular",
            4: FAMILY + " Regular",
            6: "AllographRhythmStudy-Regular",
            16: FAMILY,
        }
        for key, value in names.items():
            for platform in ((1, 0, 0), (3, 1, 1033)):
                font["name"].setName(value, key, *platform)
        font.flavor = "woff2"
        font.save(dest)
    print("Built", dest.name)


if __name__ == "__main__":
    main()
