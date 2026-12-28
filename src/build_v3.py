"""Generate Allograph V3 from V2: deterministic, context-shaped glyph variation."""

import argparse
import math
import random
from pathlib import Path

import numpy as np
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.pens.basePen import BasePen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables.otBase import USE_HARFBUZZ_REPACKER

fonts = Path(__file__).resolve().parents[1] / "fonts"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "v2", type=Path, nargs="?", default=fonts / "AllographV2-Regular.ttf"
)
parser.add_argument(
    "output", type=Path, nargs="?", default=fonts / "AllographV3-Regular.ttf"
)
args = parser.parse_args()
font = TTFont(args.v2, recalcTimestamp=False)
# Keep the original layout table packing even when uharfbuzz is installed for tests.
font.cfg[USE_HARFBUZZ_REPACKER] = False
glyf, metrics = font["glyf"], font["hmtx"]
order = list(font.getGlyphOrder())
cmap = font.getBestCmap()
for tag in ("GSUB", "GPOS"):
    if tag in font:
        del font[tag]
ligatures = {s: s + ".liga" for s in ("th", "ff", "ing", "ll")}


def add_variant(source, name, seed):
    rng = random.Random(seed)
    # Stable affine and smoothly correlated outline variation. No pointwise noise.
    sx = rng.uniform(0.935, 1.065)
    sy = rng.uniform(0.955, 1.045)
    sh = rng.uniform(-0.045, 0.045)
    rotation = math.radians(rng.uniform(-1.8, 1.8))
    c, s = math.cos(rotation), math.sin(rotation)
    dx, dy = 0, rng.randint(-24, 24)
    xx, xy = sx * c, sx * s
    yx, yy = sh * c - sy * s, sh * s + sy * c
    p = TTGlyphPen(None)
    glyf[source].draw(TransformPen(p, (xx, xy, yx, yy, dx, dy)), glyf)
    g = p.glyph()
    # Mild bend across the height; use the same field for every contour.
    amp, phase = rng.uniform(-9, 9), rng.uniform(0, math.pi)
    if g.numberOfContours > 0:
        for i, (x, y) in enumerate(g.coordinates):
            g.coordinates[i] = (round(x + amp * math.sin(y / 260 + phase)), round(y))
    g.recalcBounds(glyf)
    left = rng.randint(24, 34)
    right = rng.randint(24, 34)
    g.coordinates.translate((left - g.xMin, 0))
    g.recalcBounds(glyf)
    glyf[name] = g
    metrics[name] = (g.xMax + right, g.xMin)
    order.append(name)


forms = {}
for i, ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
    base = cmap[ord(ch)]
    old = [base] + [base + f".alt{k}" for k in range(1, 4)]
    fs = old.copy()
    for k in range(4, 8):
        name = base + f".v3_{k}"
        add_variant(old[(k - 4 + i) % 4], name, 300000 + i * 97 + k)
        fs.append(name)
    forms[base] = fs
for i, base in enumerate(
    [cmap[ord(c)] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"]
    + list(ligatures.values())
):
    fs = [base]
    for k in range(1, 4):
        name = base + f".v3_{k}"
        add_variant(base, name, 400000 + i * 97 + k)
        fs.append(name)
    forms[base] = fs
forms["space"] = ["space"]
for k, width in enumerate((177, 205, 220), 1):
    name = f"space.v3_{k}"
    glyf[name] = TTGlyphPen(None).glyph()
    metrics[name] = (width, 0)
    forms["space"].append(name)
    order.append(name)
font.setGlyphOrder(order)
glyf.glyphOrder = order
font["maxp"].numGlyphs = len(order)
font["head"].fontRevision = 3
nm = font["name"]
for i, s in {
    1: "Allograph V3",
    2: "Regular",
    3: "Allograph V3 Regular 3.0",
    4: "Allograph V3 Regular",
    5: "Version 3.0",
    6: "AllographV3-Regular",
    16: "Allograph V3",
    17: "Regular",
}.items():
    for p, e, l in ((1, 0, 0), (3, 1, 1033)):
        nm.setName(s, i, p, e, l)


def cl(glyphs):
    return "[" + " ".join(glyphs) + "]"


f = ["languagesystem DFLT dflt;", "languagesystem latn dflt;"]
f.append("@Input = " + cl(forms) + ";")
for k in range(8):
    f.append(f"@To{k} = " + cl([fs[k % len(fs)] for fs in forms.values()]) + ";")
    f.append(f"@P{k} = " + cl([fs[k] for fs in forms.values() if len(fs) > k]) + ";")
for label, letters in [
    ("Tall", "bdfhkltijABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    ("Round", "acdegopq0689"),
    ("Other", "mnrsvuwxyz123457"),
]:
    f.append("@" + label + " = " + cl([cmap[ord(c)] for c in letters]) + ";")
f.append("feature liga {")
for seq, name in sorted(ligatures.items(), key=lambda x: -len(x[0])):
    f.append("sub " + " ".join(cmap[ord(c)] for c in seq) + " by " + name + ";")
f.append("} liga;")
f.extend(["feature calt {", "lookup Flow {"])
# All context rules act on the unshaped glyph; the previous phase is the state.
# Odd increments avoid adjacent repeats and traverse eight distinct lowercase forms.
for k in range(8):
    for cls, step in (("Tall", 3), ("Round", 5), ("Other", 7)):
        f.append(f"sub @P{k} @Input' @{cls} by @To{(k + step) % 8};")
    f.append(f"sub @P{k} @Input' by @To{(k + 3) % 8};")
# Seed word or run starts using the next letter's geometry.
f += [
    "sub @Input' @Tall by @To2;",
    "sub @Input' @Round by @To5;",
    "sub @Input' @Other by @To1;",
    "} Flow;",
    "} calt;",
]

# Sample actual quadratic curves for optical clearance. Glyph outlines are
# flattened only for measuring spacing; outlines stored in the font stay intact.
levels = np.arange(-310, 951, 14, dtype=float)


class ProfilePen(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.left = np.full(len(levels), np.inf)
        self.right = np.full(len(levels), -np.inf)
        self.start = None
        self.last = None

    def _moveTo(self, p):
        self.start = self.last = np.array(p, dtype=float)

    def _lineTo(self, p):
        p = np.array(p, dtype=float)
        a, b = self.last, p
        if a[1] != b[1]:
            lo, hi = sorted((a[1], b[1]))
            mask = (levels >= lo) & (levels < hi)
            x = a[0] + (levels[mask] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            self.left[mask] = np.minimum(self.left[mask], x)
            self.right[mask] = np.maximum(self.right[mask], x)
        self.last = p

    def _qCurveToOne(self, control, end):
        a = self.last.copy()
        b = np.array(control)
        c = np.array(end)
        for u in np.linspace(0, 1, 9)[1:]:
            self._lineTo((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u**2 * c)

    def _curveToOne(self, c1, c2, end):
        a = self.last.copy()
        b = np.array(c1)
        c = np.array(c2)
        d = np.array(end)
        for u in np.linspace(0, 1, 13)[1:]:
            self._lineTo(
                (1 - u) ** 3 * a
                + 3 * (1 - u) ** 2 * u * b
                + 3 * (1 - u) * u**2 * c
                + u**3 * d
            )

    def _closePath(self):
        if self.start is not None:
            self._lineTo(self.start)

    def _endPath(self):
        pass


ks = list(
    dict.fromkeys(
        [n for base, fs in forms.items() if base != "space" for n in fs]
        + [cmap[ord(c)] for c in "'.,:;!?-"]
    )
)
gs = font.getGlyphSet()
left = []
right = []
for n in ks:
    pen = ProfilePen(gs)
    gs[n].draw(pen)
    left.append(pen.left)
    right.append(pen.right)
left = np.array(left)
right = np.array(right)
f += ["lookup OpticalKern useExtension {"]
pairs = 0
for i, a in enumerate(ks):
    if i and i % 24 == 0:
        f.append("subtable;")
    with np.errstate(invalid="ignore"):
        gap = metrics[a][0] + left - right[i]
        valid = np.isfinite(gap)
        mins = np.where(valid, gap, np.inf).min(axis=1)
    for j, b in enumerate(ks):
        if not np.isfinite(mins[j]):
            continue
        goal = 26 if a in (cmap[39], cmap[46]) or b in (cmap[39], cmap[46]) else 44
        adjust = round((goal - mins[j]) * 0.72 / 4) * 4
        adjust = int(np.clip(adjust, -76, 48))
        if abs(adjust) >= 8:
            f.append(f"pos {a} {b} {adjust};")
            pairs += 1
f += ["} OpticalKern;", "feature kern {lookup OpticalKern;} kern;"]
addOpenTypeFeaturesFromString(font, "\n".join(f))
args.output.parent.mkdir(parents=True, exist_ok=True)
font.save(args.output)
check = TTFont(args.output)
assert set(range(32, 127)) <= set(check.getBestCmap())
print(
    "glyphs",
    len(check.getGlyphOrder()),
    "kerning pairs",
    pairs,
    "bytes",
    args.output.stat().st_size,
)
print(
    "OpenType",
    [
        (tag, [rec.FeatureTag for rec in check[tag].table.FeatureList.FeatureRecord])
        for tag in ("GSUB", "GPOS")
    ],
)
