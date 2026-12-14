"""Fixed paper grain and two-colour halftone overprint for Summit."""

import numpy as np
from PIL import Image


def print_effect(source, avatar=False):
    rgb = np.asarray(source, dtype=float)
    h, w = rgb.shape[:2]
    y, x = np.indices((h, w))
    rng = np.random.default_rng(724)

    def noise(scale):
        a = rng.standard_normal((h // scale, w // scale)).astype("float32")
        return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BILINEAR))

    grain = noise(1) * 10 + noise(2) * 14 + noise(4) * 7 + noise(19) * 4
    # Separate the warm ink from the paper and cool mountain layers.
    levels = np.array([0, 43, 87, 130, 172, 216, 231, 255])
    inks = np.array(
        [
            [8, 27, 29],
            [12, 43, 46],
            [26, 73, 75],
            [78, 121, 115],
            [156, 173, 147],
            [238, 218, 176],
            [248, 228, 190],
            [248, 228, 190],
        ]
    )
    lum = rgb[:, :, 1]
    result = np.stack([np.interp(lum, levels, c) for c in inks.T], axis=2)
    rust = rgb[:, :, 0] - lum > 48
    result[rust] = [222, 64, 30]
    if not avatar:
        # Slight plate offset behind the name, like a screen print.
        name = (x < 490) & (y < 238) & (lum < 120)
        offset = np.roll(name, (5, 6), (0, 1)) & ~name
        result[offset] = [227, 100, 54]
        result[rust & (x < 790)] = [164, 49, 22]
    pitch = 6 if avatar else 7
    dots = np.cos((x + y) * 6.283 / pitch) + np.cos((x - y) * 6.283 / pitch)
    ink = lum < 200
    grain += np.where(ink, (dots > 1.08) * 34 - 6, (dots > 1.48) * -19)
    grain += np.where(ink & (noise(2) > 1.94), 85, 0)
    grain -= np.where(~ink & (noise(2) > 2.08), 62, 0)
    if not avatar:
        grain *= 1 - 0.42 * np.exp(-(((x - 392) / 440) ** 4) - ((y - 265) / 54) ** 2)
    result += grain[:, :, None]
    if not avatar:
        border = (np.minimum(x, w - 1 - x) < 16) | (np.minimum(y, h - 1 - y) < 16)
        result[border] = np.array([250, 234, 203]) + grain[border, None] * 0.52
    return Image.fromarray(result.clip(0, 255).astype("uint8"))
