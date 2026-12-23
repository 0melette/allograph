# allograph

experiments in context-aware typography and handwriting synthesis.

handwriting is contextual. the shape of a letter, its spacing and the way it connects to other letters can vary throughout a piece of writing.

| feature | description |
|---|---|
| `calt` | contextual alternates |
| `liga` | ligatures |
| `kern` | pairwise spacing adjustments |

## build

```bash
pip install -r requirements.txt
python src/build_v1.py
python src/build_v2.py
```

## license

- code: [mit](LICENSE)
- fonts and glyph data: [sil open font license 1.1](OFL.txt)
