from print_effect import print_effect

"""Animate ink birds over the original Summit prints."""

import math
import numpy as np
from PIL import Image, ImageDraw


def sky_only(image, avatar=False):
    # Replace just the original ink strokes with matching paper or solar grain.
    pixels = np.array(image)
    x, y, radius = (320, 233, 182) if avatar else (1150, 173, 130)
    disk = Image.new("1", image.size)
    ImageDraw.Draw(disk).ellipse((x - radius, y - radius, x + radius, y + radius), 1)
    left, top = (120, 114) if avatar else (1000, 70)
    region = pixels[top : top + 64, left : left + 162]
    mask = region[:, :, 0] < 100
    inside = np.asarray(disk)[top : top + 64, left : left + 162]
    rng = np.random.default_rng(29)
    for on, color in [(False, (233, 226, 207)), (True, (208, 78, 60))]:
        sel = mask & (inside == on)
        region[sel] = np.clip(
            np.array(color) + rng.normal(0, 7, (sel.sum(), 1)), 0, 255
        )
    return Image.fromarray(pixels)


def flock(frame, t, avatar=False):
    # The flock follows a shallow oval, with staggered wingbeats and glides.
    d = ImageDraw.Draw(frame)
    ink = "#172b30"
    cx, cy = (195, 147) if avatar else (1084, 105)
    offsets = [(-62, -14), (-31, -3), (0, 21), (31, -1), (62, -9)]
    for j, (dx, dy) in enumerate(offsets):
        beat = math.sin(5 * t + 1.71 * j + 0.52 * math.sin(t + j))
        lift = math.sin(t + j * 0.48)
        x = cx + dx + (39 if avatar else 57) * math.sin(t) + 4 * lift
        y = cy + dy - 13 * math.cos(t) + 4 * lift + 1.1 * beat
        scale = 1 + 0.12 * math.cos(t) + 0.08 * math.sin(j * 2)

        def point(a, b):
            return round(x + a * scale), round(y + b * scale)

        for side in [-1, 1]:
            elbow = -3 - 2 * beat
            tip = -3 - 6 * beat + side * math.cos(t)
            d.polygon(
                [
                    point(0, 0),
                    point(side * 6, elbow - 1),
                    point(side * (13 - 2 * beat**2), tip),
                    point(side * 6, elbow + 2),
                    point(0, 3),
                ],
                fill=ink,
            )
        d.ellipse([point(-2, 0), point(2, 3)], fill=ink)


if __name__ == "__main__":
    sky = print_effect(
        sky_only(Image.open("avatar-source.png").convert("RGB"), True), True
    )
    palette = sky.quantize(48)
    frames = []
    for i in range(48):
        frame = sky.copy()
        flock(frame, i * math.tau / 48, True)
        if not i:
            frame.save("poster-avatar.png")
        frames.append(frame.quantize(palette=palette, dither=0))
    frames[0].save(
        "poster-avatar.gif",
        save_all=True,
        append_images=frames[1:],
        duration=140,
        loop=0,
    )
