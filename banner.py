"""Pixel skyline with a lunar phase, flickering lights and a windblown scarf."""

from datetime import datetime, timezone
import math
import random
from PIL import Image, ImageDraw

epoch = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
days = (datetime.now(timezone.utc) - epoch).total_seconds() / 86400
angle = round(8 * days / 29.53059) % 8 * math.pi / 4
rng = random.Random(98)
r = rng.randint
ink = "#080922"
cyan = "#4cfff2"
pink = "#ff477e"
sky = Image.new("RGB", (480, 136))
for y in range(136):
    for x in range(480):
        a = max(0, 1 - math.hypot(x - 363, y - 73) / 205) ** 1.7
        b = max(0, 1 - math.hypot(x - 362, y - 53) / 79)
        sky.putpixel(
            (x, y),
            (
                int(17 + 17 * y / 136 + 145 * a + 68 * b),
                int(12 + 11 * y / 136 + 29 * a + 47 * b),
                int(48 + 42 * y / 136 + 100 * a),
            ),
        )
d = ImageDraw.Draw(sky)


def box(x, y, w, h, c):
    d.rectangle((x, y, x + w - 1, y + h - 1), c)


def poly(c, *coords):
    d.polygon(coords, c)


stars = []
for i in range(310):
    x, y = r(0, 479), r(0, 105)
    if x < 227 and 27 < y < 91:
        continue
    color = rng.choice(["#7462af", "#9f83c7", "#d096ce"])
    if x < 242 and 27 < y < 91:
        continue
    box(x, y, 1, 1, color)
    if i % 6 == 0:
        stars.append((x, y))
for x, y in [
    (18, 23),
    (98, 14),
    (199, 20),
    (243, 45),
    (297, 13),
    (425, 26),
    (461, 9),
    (267, 66),
]:
    box(x - 2, y, 5, 1, "#ffdaf1")
    box(x, y - 3, 1, 7, "#ffffff")
for y in range(-43, 44):
    for x in range(-43, 44):
        z = 43**2 - x * x - y * y
        if z < 0:
            continue
        light = x * math.sin(angle) - math.sqrt(z) * math.cos(angle) > 0
        c = ("#ffe1ac" if y < 7 else "#ffb194") if light else "#8e509e"
        if z < 150:
            c = "#ff98ad"
        if y > 5 and y % 6 in range(1 + y // 16):
            c = "#e8649d"
        box(363 + x, 55 + y, 1, 1, c)
for i in range(22):
    x, y = r(242, 460), r(40, 81)
    box(x, y, r(8, 42), 1, rng.choice(["#f984ad", "#f7aaae", "#af579c"]))
windows = []
for layer, col in enumerate(["#683680", "#372266", "#1b1647", ink]):
    x = 0
    while x < 480:
        w = r(5, 12) + layer * 2
        y = int(
            85
            + layer * 12
            + r(-20, 13)
            + max(0, min(36, (275 - x) * 0.7))
            - max(0, (x - 402) * 0.41)
        )
        if y < 136:
            box(x, y, w, 136 - y, col)
            if r(0, 2):
                box(x + 2, y - 4, 3, 5, col)
                box(x + 3, y - 10, 1, 9, col)
                if layer > 0:
                    box(x + 3, y - 10, 1, 1, pink)
            if layer > 0:
                c = (
                    rng.choice([cyan, pink, "#9873ee", "#ffaa9f"])
                    if x > 221
                    else "#443181"
                )
                if r(0, 3) == 0:
                    box(x + 1, y + 1, 1, r(6, 19), c)
                for wy in range(y + 3, 135, 4):
                    for wx in range(x + 2, min(479, x + w - 1), 4):
                        if r(0, 3) == 0:
                            box(wx, wy, 2, 1, c)
                            if x > 227 and layer > 1:
                                windows.append((wx, wy, c))
        x += w + r(0, 3)
# rooftop
box(314, 119, 121, 18, ink)
box(307, 116, 134, 6, ink)
box(307, 116, 134, 1, "#ad60bc")
box(316, 123, 96, 1, "#362562")
for x in [318, 332, 401, 415]:
    box(x, 124, 2, 9, "#302158")
# cat watching the skyline
poly(ink, 344, 117, 348, 95, 355, 86, 376, 86, 386, 98, 389, 117)
poly("#524598", 346, 114, 350, 97, 357, 94, 352, 109)
poly("#998bff", 383, 99, 386, 112, 381, 105)
poly("#272357", 357, 103, 374, 101, 378, 114, 354, 114)
box(363, 106, 8, 2, cyan)
box(365, 108, 4, 2, cyan)
d.line([(383, 114), (395, 111), (402, 102), (409, 101), (413, 105)], ink, 5)
box(409, 102, 3, 3, cyan)
poly(ink, 342, 77, 339, 44, 355, 56, 373, 56, 389, 44, 387, 79, 380, 90, 351, 90)
poly("#95a2f5", 342, 49, 354, 59, 344, 67)
poly("#95a2f5", 386, 49, 375, 60, 385, 67)
poly("#272357", 344, 54, 352, 61, 345, 65)
poly("#272357", 384, 54, 376, 61, 383, 65)
d.rounded_rectangle((341, 55, 387, 93), 15, ink)
d.rounded_rectangle((344, 58, 384, 90), 13, "#6452ac")
d.rounded_rectangle((345, 58, 383, 87), 12, "#95a2f5")
d.rounded_rectangle((347, 62, 381, 89), 11, "#272357")
d.rounded_rectangle((349, 66, 379, 90), 9, ink)
poly("#e9f7ff", 346, 67, 349, 61, 355, 58, 373, 58, 380, 62, 382, 67, 375, 63, 353, 63)
box(359, 59, 11, 3, ink)
box(361, 59, 7, 2, cyan)
for x in [343, 385]:
    for k, c in [(8, ink), (6, cyan), (4, "#272357")]:
        d.ellipse((x - k, 76 - k, x + k, 76 + k), c)
    box(x - 1, 74, 2, 5, cyan)
frames = []
for f in range(32):
    phase = math.tau * f / 32
    frame = sky.copy()
    d = ImageDraw.Draw(frame)
    for i, (x, y) in enumerate(stars):
        if (
            (x - 363) ** 2 + (y - 55) ** 2 > 45**2
            and y < 55
            and math.sin(phase + i) > 0.6
        ):
            box(x, y, 1, 1, "#ffffff")
    for i, (x, y, c) in enumerate(windows):
        if (x < 302 or x > 442) and (i * 13 + f) % 32 < 5:
            box(x, y, 2, 1, "#312052")
    # fluttering scarf
    for i in range(86):
        x = 354 - i
        y = round(
            91
            - i * 0.17
            + (3 + i * 0.04) * math.sin(i * 0.101 - phase) * min(1, i / 37)
        )
        w = 9 - i // 18
        if i > 73:
            y -= int((i - 73) * 0.45)
            w = max(1, w - (i - 73) // 4)
        if i == 0:
            continue
        box(x, y - 1, 1, w + 2, ink)
        box(x, y, 1, w, "#b12062")
        box(x, y, 1, max(1, w - 2), pink)
        if i < 66:
            box(x, y, 1, 1, "#ffac9b")
    poly(ink, 344, 86, 364, 90, 384, 86, 382, 96, 358, 104, 345, 98)
    box(343, 90, 6, 7, pink)
    poly(pink, 346, 88, 363, 92, 382, 88, 380, 95, 360, 101, 347, 97)
    poly("#b12062", 348, 93, 358, 96, 379, 94, 360, 101)
    d.line((347, 88, 363, 92, 380, 89), "#ffac9b")
    frames.append(frame)

title = Image.open("title.png")


def render(frame):
    im = frame.resize(title.size, Image.Resampling.NEAREST)
    im.paste(title, mask=title)
    return im


first = render(frames[0])
first.save("banner.png")
palette = first.quantize(256)
palette.save(
    "banner.gif",
    save_all=True,
    append_images=[
        render(frame).quantize(palette=palette, dither=0) for frame in frames[1:]
    ],
    duration=140,
    loop=0,
    optimize=True,
)
