from print_effect import print_effect
from birds import sky_only, flock
from PIL import Image, ImageDraw
import math, numpy as np

base = Image.open("summit-wide.png").convert("RGB")
base = print_effect(sky_only(base))
rgb = np.asarray(base, dtype=float)
y, x = np.indices(rgb.shape[:2])
sky = np.clip((rgb[:, :, 0] - 185) / 30, 0, 1) * np.clip(
    (rgb[:, :, 1] - 175) / 30, 0, 1
)
# Keep the paper grain, type and ink unchanged.
strength = np.clip((np.hypot((x - 368) / 455, (y - 203) / 178) - 0.9) * 2, 0, 1)
strength *= 1 - 0.87 * np.exp(-(((x - 1100) / 320) ** 2))
strength[(x < 16) | (x >= 1584) | (y < 16) | (y >= 404)] = 0
alpha = Image.fromarray(
    (sky * strength * (1 - 0.92 * np.clip((y - 265) / 75, 0, 1)) * 106).astype("uint8")
)
tinted = Image.composite(Image.new("RGB", base.size, "#57716b"), base, alpha)
palette = Image.new("RGB", (1600, 840))
palette.paste(base)
palette.paste(tinted, (0, 420))
palette = palette.quantize(96)
frames = []
for i in range(48):
    t = i * math.tau / 48
    mask = Image.new("1", (400, 105))
    d = ImageDraw.Draw(mask)
    for j in range(-8, 25):
        path = []
        for v in range(-15, 420):
            u = (
                j * 6
                + 15 * math.sin(v * 0.033 + j * 0.19)
                + 4 * math.sin(v * 0.074 - j * 0.11)
                + 3 * math.sin(t + v * 0.038 + j * 0.37)
            )
            u += 20 * math.exp(-(((v - 92) / 78) ** 2)) * math.tanh((u - 51) / 24)
            path.append((v + round(6 * math.sin(u * 0.041 + v * 0.021 + t)), round(u)))
        d.line(path, 1)
    mask = mask.resize(base.size, 0)
    frame = Image.composite(tinted, base, mask)
    flock(frame, t)
    frames.append(frame.quantize(palette=palette, dither=0))
    if not i:
        frame.save("poster-static.png")
frames[0].save(
    "poster.gif",
    save_all=True,
    append_images=frames[1:],
    duration=140,
    loop=0,
    optimize=True,
)
