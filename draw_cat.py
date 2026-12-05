#!/usr/bin/env python3
"""Draw "Aica Cutest Cat": a ginger kitten peeking over a knitted blanket.

Build-time helper only (uses Pillow, which is available on this machine).
The graded entrypoint is main.py, which only copies the committed entry.png.

Run:  python3 draw_cat.py            -> writes entry.png next to this file
Art is drawn at 2048x2048 and downscaled to 1024x1024 for smooth edges.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 2048          # working canvas, downscaled to 1024 at the end
OUT = 1024

# Palette (warm, soft, cosy)
CREAM_TOP = (255, 243, 214)
PEACH_BOT = (247, 217, 168)
GLOW = (255, 226, 160)
RUG = (232, 178, 132)
BLANKET = (168, 195, 160)
BLANKET_DARK = (140, 170, 134)
BLANKET_LIGHT = (190, 212, 182)
FUR = (242, 166, 90)
FUR_DARK = (214, 130, 58)
FUR_LIGHT = (252, 205, 140)
MUZZLE = (255, 236, 205)
PINK = (247, 168, 160)
PINK_DARK = (232, 120, 110)
NOSE = (224, 110, 110)
EYE_BROWN = (94, 58, 32)
WHISKER = (120, 84, 52)
YARN = (214, 84, 96)
YARN_DARK = (178, 58, 74)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rounded_polygon(draw, points, radius, **kw):
    """Draw a polygon with rounded corners (approx: thick outline + fill)."""
    draw.polygon(points, **kw)


def main():
    img = Image.new("RGB", (SIZE, SIZE), CREAM_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # --- warm vertical gradient background ---
    for y in range(SIZE):
        t = y / SIZE
        d.line([(0, y), (SIZE, y)], fill=lerp(CREAM_TOP, PEACH_BOT, t))

    # --- soft sun glow, top left ---
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r, alpha in ((700, 26), (520, 34), (340, 44)):
        gd.ellipse([240 - r, 180 - r, 240 + r, 180 + r], fill=GLOW + (alpha,))
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    d = ImageDraw.Draw(img, "RGBA")

    # --- gentle bokeh dots, barely there ---
    for (x, y, r) in ((1700, 300, 30), (1840, 620, 20), (320, 720, 22),
                      (1580, 900, 16), (1900, 1150, 26)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 22))

    # --- soft round rug under the blanket ---
    d.ellipse([180, 1420, 1870, 1990], fill=RUG + (255,))
    d.ellipse([300, 1480, 1750, 1930], fill=(238, 196, 152, 255))

    # --- knitted blanket: big rounded shape across the bottom ---
    # top edge is a gentle wave the kitten peeks over
    blanket = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blanket)
    top = []
    for x in range(0, SIZE + 1, 16):
        y = 1330 + 44 * math.sin(x / 300.0) + 14 * math.sin(x / 97.0)
        top.append((x, y))
    poly = top + [(SIZE, SIZE), (0, SIZE)]
    bd.polygon(poly, fill=BLANKET + (255,))
    # knitted texture: rows of little "v" stitches
    for row_y in range(1420, SIZE - 20, 64):
        offset = 32 if (row_y // 64) % 2 else 0
        for x in range(20 + offset, SIZE - 20, 64):
            y = row_y + 8 * math.sin(x / 300.0)
            bd.arc([x - 18, y - 14, x + 18, y + 22], 20, 160,
                   fill=BLANKET_DARK + (255,), width=7)
            bd.arc([x - 18, y - 6, x + 18, y + 30], 20, 160,
                   fill=BLANKET_LIGHT + (200,), width=3)
    # soft fold shadow under the blanket's top edge
    bd.polygon(top + [(SIZE, 1400), (0, 1400)],
               fill=(0, 0, 0, 0))  # placeholder, shadow drawn below
    blanket = blanket.filter(ImageFilter.GaussianBlur(1))
    img = Image.alpha_composite(img, blanket)
    d = ImageDraw.Draw(img, "RGBA")
    # fold shadow: a soft dark band just under the top edge
    shadow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.polygon(top + [(SIZE, 1420), (0, 1420)], fill=(90, 60, 30, 46))
    shadow = shadow.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, shadow)
    d = ImageDraw.Draw(img, "RGBA")

    # ================= the kitten =================
    cx, cy, R = 1024, 980, 430  # head centre and radius

    # --- ears (behind head) ---
    def ear(x0, y0, x1, y1, x2, y2):
        d.polygon([(x0, y0), (x1, y1), (x2, y2)], fill=FUR + (255,))
        # inner ear
        mx, my = (x0 + x1 + x2) / 3, (y0 + y1 + y2) / 3
        d.polygon([(x0 + (mx - x0) * 0.30, y0 + (my - y0) * 0.30),
                   (x1 + (mx - x1) * 0.30, y1 + (my - y1) * 0.30),
                   (x2 + (mx - x2) * 0.30, y2 + (my - y2) * 0.30)],
                  fill=PINK + (255,))

    ear(640, 700, 760, 330, 1010, 620)    # left ear
    ear(1408, 700, 1288, 330, 1038, 620)  # right ear

    # --- head ---
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=FUR + (255,))
    # cheek fluff: little scallops on the lower sides
    for (fx, fy, fr) in ((640, 1150, 90), (700, 1260, 80), (1408, 1150, 90),
                         (1348, 1260, 80)):
        d.ellipse([fx - fr, fy - fr, fx + fr, fy + fr], fill=FUR + (255,))

    # forehead stripes: three short soft strokes fanning down the forehead
    for (sx, tilt) in ((-120, -14), (0, 0), (120, 14)):
        x0 = cx + sx
        d.line([(x0, cy - R + 96), (x0 + tilt, cy - R + 250)],
               fill=FUR_DARK + (255,), width=34)
    # cheek stripes
    d.arc([cx - R - 20, cy - 60, cx - R + 260, cy + 260], 300, 60,
          fill=FUR_DARK + (220,), width=20)
    d.arc([cx + R - 260, cy - 60, cx + R + 20, cy + 260], 120, 240,
          fill=FUR_DARK + (220,), width=20)

    # --- muzzle: cream patch ---
    d.ellipse([cx - 210, cy + 110, cx + 210, cy + 330], fill=MUZZLE + (255,))
    d.ellipse([cx - 260, cy + 190, cx - 60, cy + 340], fill=MUZZLE + (255,))
    d.ellipse([cx + 60, cy + 190, cx + 260, cy + 340], fill=MUZZLE + (255,))

    # --- eyes: big, round, looking up at the viewer ---
    def eye(ex, ey):
        d.ellipse([ex - 92, ey - 100, ex + 92, ey + 100],
                  fill=(255, 255, 255, 255))
        d.ellipse([ex - 62, ey - 68, ex + 62, ey + 68], fill=EYE_BROWN + (255,))
        d.ellipse([ex - 26, ey - 30, ex + 26, ey + 30], fill=(30, 16, 8, 255))
        d.ellipse([ex - 34, ey - 52, ex + 2, ey - 16],
                  fill=(255, 255, 255, 255))  # main highlight
        d.ellipse([ex + 22, ey + 26, ex + 44, ey + 48],
                  fill=(255, 255, 255, 200))  # small highlight
        # upper lash line
        d.arc([ex - 92, ey - 100, ex + 92, ey + 100], 195, 345,
              fill=FUR_DARK + (255,), width=10)

    eye(cx - 185, cy - 40)
    eye(cx + 185, cy - 40)

    # blush
    d.ellipse([cx - 330, cy + 130, cx - 210, cy + 210], fill=(247, 150, 130, 110))
    d.ellipse([cx + 210, cy + 130, cx + 330, cy + 210], fill=(247, 150, 130, 110))

    # --- nose + mouth ---
    d.polygon([(cx - 52, cy + 190), (cx + 52, cy + 190), (cx, cy + 252)],
              fill=NOSE + (255,))
    d.ellipse([cx - 14, cy + 186, cx + 14, cy + 206], fill=(255, 255, 255, 120))
    # little "w" mouth
    d.arc([cx - 78, cy + 240, cx + 6, cy + 330], 10, 170,
          fill=WHISKER + (255,), width=9)
    d.arc([cx - 6, cy + 240, cx + 78, cy + 330], 10, 170,
          fill=WHISKER + (255,), width=9)

    # --- whiskers ---
    for side in (-1, 1):
        for j, (dy, bend) in enumerate(((-40, -26), (10, -6), (60, 18))):
            x0 = cx + side * 200
            y0 = cy + 190 + dy
            x1 = cx + side * 400
            y1 = y0 + bend
            d.line([(x0, y0), (x1, y1)], fill=WHISKER + (210,), width=6)

    # --- front paws draped over the blanket's top edge ---
    def paw(px, py):
        d.ellipse([px - 130, py - 80, px + 130, py + 90], fill=FUR + (255,))
        d.ellipse([px - 110, py - 60, px + 110, py + 40], fill=FUR_LIGHT + (255,))
        for k, tx in enumerate((-58, 0, 58)):
            d.line([(px + tx, py + 10), (px + tx, py + 62)],
                   fill=FUR_DARK + (200,), width=7)

    paw(700, 1400)
    paw(1350, 1400)

    # --- yarn ball (tiny toy) bottom right ---
    bx, by, br = 1690, 1760, 130
    d.ellipse([bx - br, by - br, bx + br, by + br], fill=YARN + (255,))
    for a0 in range(0, 360, 45):
        d.arc([bx - br, by - br, bx + br, by + br], a0, a0 + 70,
              fill=YARN_DARK + (255,), width=12)
    d.ellipse([bx - br + 26, by - br + 20, bx - br + 66, by - br + 60],
              fill=(255, 255, 255, 90))
    # loose strand curling from the ball toward the kitten's paw
    pts = []
    for t in range(0, 101):
        tt = t / 100.0
        x = bx - 90 - tt * 260
        y = by + 40 + 60 * math.sin(tt * 5.2) - tt * 60
        pts.append((x, y))
    d.line(pts, fill=YARN_DARK + (255,), width=10, joint="curve")

    # --- soft vignette: warm corners ---
    vig = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, SIZE, SIZE], outline=(120, 70, 20, 60), width=90)
    vig = vig.filter(ImageFilter.GaussianBlur(70))
    img = Image.alpha_composite(img, vig)

    # --- downscale, save ---
    small = img.convert("RGB").resize((OUT, OUT), Image.LANCZOS)
    path = os.path.join(HERE, "entry.png")
    small.save(path, format="PNG", optimize=True)
    size = os.path.getsize(path)
    print(f"wrote {path}: {OUT}x{OUT}, {size} bytes "
          f"({'OK' if size <= 1048576 else 'TOO BIG'})")


if __name__ == "__main__":
    main()
