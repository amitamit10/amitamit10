"""Render the original pixel art with the approximate current lunar phase."""

from datetime import datetime, timezone
import math
from PIL import Image, ImageDraw

# Eight phases, using a known new moon and the mean synodic month.
epoch = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
days = (datetime.now(timezone.utc) - epoch).total_seconds() / 86400
angle = round(8 * days / 29.53059) % 8 * math.pi / 4
base = Image.open("sky.png").convert("RGB")
draw = ImageDraw.Draw(base)
for y in range(-13, 14):
    for x in range(-13, 14):
        left, top = 4 * (354 + x), 4 * (40 + y)
        if base.getpixel((left, top)) != (255, 241, 206):
            continue
        depth = math.sqrt(max(0, 14**2 - x * x - y * y))
        if x * math.sin(angle) - depth * math.cos(angle) <= 0:
            draw.rectangle((left, top, left + 3, top + 3), "#594882")
base.save("banner.png")

frames = []
stars = [
    (x, y)
    for y in range(3, 45)
    for x in range(5, 470)
    if base.getpixel((4 * x, 4 * y))
    in [(255, 234, 206), (93, 106, 176), (136, 138, 205)]
]
for i in range(13):
    ImageDraw.Draw(base).rectangle(
        (
            4 * (423 + int(3 * math.sin(i / 4))),
            4 * (72 - i),
            4 * (423 + int(3 * math.sin(i / 4))) + 7,
            4 * (72 - i) + 3,
        ),
        base.getpixel((418 * 4, 4 * (72 - i))),
    )
palette = base.quantize(240)
for f in range(32):
    t = f * math.pi / 16
    im = base.copy()
    d = ImageDraw.Draw(im)
    for j, (x, y) in enumerate(stars[::3]):
        a = (1 + math.sin(t * (1 + j % 2) + j * 7)) / 2
        d.rectangle(
            (4 * x, 4 * y, 4 * x + 3, 4 * y + 3),
            tuple(int(k + a * (255 - k)) for k in (53, 58, 115)),
        )
    for y in range(99, 132):
        a = round(math.sin(t * 2 + y * 3) * 2) * 4
        im.paste(base.crop((322 * 4, 4 * y, 378 * 4, 4 * y + 4)), (322 * 4 + a, 4 * y))
    for i in range(14):
        x = 423 + round((1 + i / 5) * math.sin(i * 0.5 - t))
        y = 72 - i
        if (i - f // 2) % 8 != 7:
            d.rectangle(
                (4 * x, 4 * y, 4 * x + 7, 4 * y + 3), "#ca90bc" if i < 9 else "#af7baa"
            )
    frames.append(im.quantize(palette=palette, dither=0))
frames[0].save(
    "banner.gif",
    save_all=True,
    append_images=frames[1:],
    duration=140,
    loop=0,
    optimize=True,
)
