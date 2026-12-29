# Natural handwriting study — December 2026

## Scope

Qualitative analysis of four photographed, ruled-paper handwriting pages. This is a shape and spacing study, not personality analysis. The original pages are private; their text, images, names, sketches, and identifiers are intentionally excluded from this public repository. The test strings below are synthetic.

The photos have perspective distortion and uneven lighting; these observations are visual, not calibrated measurements or recovered pen trajectories.

## Observed characteristics

| Feature | Observation | Implication for Allograph |
| --- | --- | --- |
| Overall rhythm | Medium-sized, comparatively narrow lowercase letters with tall ascenders; size and width vary locally. | Preserve proportions; avoid uniform scaling of an entire word. |
| Baseline | Most letters sit near the ruled baseline, with small rises and drops within a line. | Use small correlated offsets, not unbounded independent jitter. |
| Slant | Mix of upright and gently right-leaning strokes; neighboring letters do not have identical inclination. | Keep the SLNT axis, but allow restrained, locally correlated variation. |
| Stroke | Mostly dark pen strokes, with changes in thickness and pressure at turns, overlaps, and retraced strokes. | Test PENW variation at the glyph level; do not simulate random speckles or imply actual measured pressure. |
| Spacing | Unequal gaps within words and between words. Short runs of joined letters are much tighter than separated ones. | Separate letter- and word-spacing behavior; make spacing depend on adjacent glyph shape. |
| Letter construction | Lowercase a/o loops are sometimes narrowly closed or slightly open; e varies between compact loops and more open forms; tall t crossbars vary in position and length. | Retain multiple structurally distinct forms rather than only affine distortion. |
| Repeated forms | Repeated t, l, i, m and n are recognizable but not mechanically identical. | Compare the V5 returning-letter strategy against V4's ordinary selection. |
| Connections | Writing mixes separated print-like letters with cursive fragments. Not every eligible pair is joined. | Select joins conditionally; preserve the writer's habit of breaking connections. |
| Capitals and punctuation | Capital letters can be much larger than adjacent lowercase; punctuation and i dots show placement variation. | Treat capitals and punctuation as first-class variation targets, not fallback shapes. |
| Layout | Lines use the page ruling as a guide; margins and paragraph starts shift slightly. | Keep line-level layout separate from glyph shaping and from intentional handwritten diagrams. |

## Suggested experiments

1. **Establish a baseline**: render a fixed synthetic paragraph in the checked-in V4 and existing V5 study, with identical font size, line height, axis values and browser rendering. Compare repeated-letter clumps, joins and word boundaries.
2. **Prefer correlated variation**: test a per-word or short-run slant/baseline/width trend rather than independent random perturbation of every glyph. Keep it deterministic for a given input and preset.
3. **Alternate by context**: expand the comparison to structural alternates for a, e, o, t, i, l, m and n; test recurrence within words and across word boundaries. The current V5 study advances through returning lowercase forms; evaluate whether it suppresses conspicuous repetitions without losing a consistent identity.
4. **Joining**: compare V4's optional er/of/ow/tt/es joins with additional context candidates only when a private, consenting source review supports them. Do not join every occurrence; make joined and unjoined alternatives coexist.
5. **Measure before tuning**: in a private local workspace, rectify the page perspective using ruling lines, estimate line spacing, mark letter bounding boxes and baselines, and collect distributions of widths, inter-letter gaps, ascender height and local slant. Record uncertainty in touching glyph segmentation. Use normalized ratios rather than pixels from an unrectified photo.
6. **Hold-out validation**: compare a different private line not used to choose alternate shapes. Ask whether it looks like natural variation from one hand rather than typographic randomness. Do not publish private crops or reconstructed journal lines.

## Starting V4 experiment

The following values are proposed **trial settings**, not extracted measurements. Allograph's seven axes are defined in the README and existing preview.

| Axis | Trial |
| --- | ---: |
| SPED | 60 |
| JOIN | 45 |
| PENW | 50 |
| SLNT | 3 |
| BASE | 40 |
| SPAC | 50 |
| NEAT | 35 |

Compare these against the existing Careful and Quick notes presets. Change one axis at a time to isolate effects. Verify output with the existing shaping checks and the local V4/V5 comparison pages.

## Synthetic stress text

```text
banana banana  minimum  little  letter
a e o a e o   tall till tell
the little kettle   yellow mellow
er of ow tt es   there were three
A small garden grows at noon.
123 456 789 0  . , ! ? ' -
```

Observe repeated-letter sequences, distinct word gaps, shape consistency, punctuation, and legibility at several sizes. The original private pages are not required for these public regression strings.

## Acceptance criteria

- Same input and settings produce reproducible output.
- Repeated letters show natural differences without obvious periodic patterns.
- Mixed joined/unjoined forms remain legible; line and word boundaries behave correctly.
- No overlapping or clipped glyphs, erratic baselines, or missing punctuation.
- Existing HarfBuzz shaping and V4 axis tests continue to pass for any future font change.
- No journal text or identifiable source image enters public Git history.

This document records observations and an experiment plan; no new font has been generated, and no numerical handwriting fit or rendering comparison has yet been run.
