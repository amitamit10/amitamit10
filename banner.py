"""Pixel skyline with a lunar phase, flickering lights and a hooded android."""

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
        a = max(0, 1 - math.hypot(x - 342, y - 73) / 205) ** 1.7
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
        box(342 + x, 55 + y, 1, 1, c)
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
portrait = Image.open("hood.png").convert("RGBA")
frames = []
for f in range(32):
    phase = math.tau * f / 32
    frame = sky.copy()
    d = ImageDraw.Draw(frame)
    for i, (x, y) in enumerate(stars):
        if (
            (x - 342) ** 2 + (y - 55) ** 2 > 45**2
            and y < 55
            and math.sin(phase + i) > 0.6
        ):
            box(x, y, 1, 1, "#ffffff")
    for i, (x, y, c) in enumerate(windows):
        if (x < 302 or x > 442) and (i * 13 + f) % 32 < 5:
            box(x, y, 2, 1, "#312052")
    frame.paste(portrait, (326, 8), portrait)
    # Sweep the highlight along the two edges of the visor.
    if f < 16:
        for step in range(5):
            x = 42 + 3*f + step
            y = round(65 - abs(x - 68)*0.21)
            box(326+x,8+y,1,3,"#ffffff")
    frames.append(frame)

title = Image.open("title.png")


def render(frame):
    im = frame.resize(title.size, Image.Resampling.NEAREST)
    im.paste(title, mask=title)
    return im


first = render(frames[0])
first.save("skyline.png")
palette = first.quantize(256)
palette.save(
    "skyline.gif",
    save_all=True,
    append_images=[
        render(frame).quantize(palette=palette, dither=0) for frame in frames[1:]
    ],
    duration=140,
    loop=0,
    optimize=True,
)
