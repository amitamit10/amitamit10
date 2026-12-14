"""Add a faint, stationary paper texture to the original Summit colors."""

import numpy as np
from PIL import Image


def print_effect(source, avatar=False):
    w, h = source.size
    rng = np.random.default_rng(724)
    grain = rng.normal(0, 3 if avatar else 4, (h // 2, w // 2)).astype("float32")
    grain = Image.fromarray(grain).resize((w, h), Image.Resampling.BILINEAR)
    pixels = np.asarray(source, dtype=float) + np.asarray(grain)[:, :, None]
    return Image.fromarray(pixels.clip(0, 255).astype("uint8"))
