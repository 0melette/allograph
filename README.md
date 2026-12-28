# allograph

Allograph turns handwriting samples into OpenType fonts. Try typing `banana banana` and look at the three a’s in each word. Contextual alternates change their shapes as you type.

## try it

Open [web/index.html](web/index.html) in a browser from a local copy of the repo. It works offline. Edit the V4 sheet to compare the same passage in V3 and, optionally, V2. Switch between **Careful** and **Quick notes** or adjust the seven sliders. **Copy CSS** copies the V4 settings.

| Version | Glyphs | What changes | Files |
| --- | ---: | --- | --- |
| V1 | 100 | Original letterforms | [TTF](fonts/AllographV1-Regular.ttf) |
| V2 | 182 | Contextual alternates, ligatures and kerning | [TTF](fonts/AllographV2-Regular.ttf) |
| V3 | 409 | Eight forms per lowercase letter and variable word spacing | [TTF](fonts/AllographV3-Regular.ttf) · [WOFF2](fonts/AllographV3-Regular.woff2) |
| V4 | 415 | Seven adjustable axes and optional joins for `er`, `of`, `ow`, `tt` and `es` | [TTF](fonts/AllographV4-Regular.ttf) · [WOFF2](fonts/AllographV4.woff2) |

Install a TTF for desktop use. On a website, link [allograph.css](web/allograph.css) and use the `handwritten` (V3) or `handwritten-v4` class. Keep the `web` and `fonts` folders side by side. For a personal browser override, install V3 and scope [stylus.css](web/stylus.css) to the sites you choose.

## v5 letter study

Open [the comparison](web/v5-study.html) locally and try `hahaha`, `banana` and `minimum`. The experimental web font uses V4’s outlines and seven axes. When a lowercase letter returns after a different lowercase letter, the second pass through `calt` advances three positions through the returning letter’s eight forms. A space or ligature breaks the pattern.

Run `python src/build_v5_study.py` to rebuild [the study font](fonts/AllographV5-Study.woff2) from the checked-in V4 TTF. Verify it with `python tests/check_shaping.py`. The main lab still uses V4.

## v4 controls

| Axis | Range | Default |
| --- | --- | ---: |
| Writing speed `SPED` | 0–100 | 40 |
| Joining `JOIN` | 0–100 | 50 |
| Nib width `PENW` | 0–100 | 50 |
| Slant `SLNT` | −10–10 | 0 |
| Baseline variation `BASE` | 0–100 | 30 |
| Spacing `SPAC` | 0–100 | 50 |
| Neatness `NEAT` | 0–100 | 50 |

Speed and neatness simulate changes in letter shape. The joining axis continuously changes outlines. With ligatures enabled, the preview also switches on standard ligatures (`liga`) at 30 and discretionary joins (`dlig`) at 70. The copied CSS includes these switches.

## build and test

Tested with Python 3.13. Run these commands in a virtual environment from the repo root.

```bash
python -m pip install -r requirements.txt
python tests/check_shaping.py
```

To reproduce the V3 desktop font, start with the **checked-in V2**. The build also accepts explicit input and output paths.

```bash
python src/build_v3.py
python tests/check_shaping.py
```

To experiment from the original glyph data, run `python src/build_v1.py`, then `python src/build_v2.py` before building V3. This overwrites the desktop fonts. Small outline differences can carry through from the earlier builds. After changing V3, refresh the web font before testing.

```bash
fonttools ttLib.woff2 compress fonts/AllographV3-Regular.ttf -o fonts/AllographV3-Regular.woff2
```

V4 ships as the original variable TTF and WOFF2. Its source generator is missing. The tests compare the desktop and web font tables, check actual text shaping with HarfBuzz and exercise both ends of every V4 axis.

## license

- Code and examples use the [MIT License](LICENSE).
- Fonts and glyph data use the [SIL Open Font License 1.1](OFL.txt).
