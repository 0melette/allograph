"""Load isolated, binary glyph masks. No notebook images are required."""
from pathlib import Path
import numpy as np
path = Path(__file__).resolve().parents[1] / "data" / "glyphs" / "alternates.npz"
with np.load(path, allow_pickle=False) as data:
    _masks = {k: data[k].astype(bool) for k in data.files}
samples = {k: k for k in _masks}

def maskfor(key):
    return _masks[key].copy()
