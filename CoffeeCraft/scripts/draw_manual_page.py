# -*- coding: utf-8 -*-
"""cc_manual_page.png —— 314x402 的手册纸底。几何照原版 notebook_manual。

    python scripts\draw_manual_page.py

原版的量法（在 314x402 画布上）：
    * 纸面 x15–313 / y0–401，四角圆角 r5，外缘 1 px 深色收边（#2B2438）
    * 9 个钢丝环，间距 44，环横跨纸边（x1–27），环中间是空的，能看见纸
    * 正文区 x30–284 / y74–344 必须是平的
"""
import argparse
import pathlib
import random

from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parents[1]
OUT = HERE / "mod" / "Textures" / "Paper" / "cc_manual_page.png"

W, H = 314, 402
PAPER = (196, 196, 176)
DARK = (41, 36, 54)          # 原版收边/环外的深色
EDGE = (46, 40, 40)
WIRE = (136, 148, 138)       # 环的钢色
WIRE_HI = (166, 176, 166)
CLAMP = (95, 104, 104)

R = 5
PX0, PY0, PX1, PY1 = 15, 0, 313, 401

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def noise_pass():
    rnd = random.Random(20261130)
    px = img.load()
    for y in range(PY0, PY1 + 1):
        for x in range(PX0, PX1 + 1):
            if px[x, y][3] == 0:
                continue
            in_text = 30 <= x <= 284 and 74 <= y <= 344
            amp = 2 if in_text else 4
            n = rnd.randint(-amp, amp)
            r, g, b, a = px[x, y]
            px[x, y] = (max(0, min(255, r + n)), max(0, min(255, g + n)),
                        max(0, min(255, b + n)), a)


# ---- 纸面 ----
d.rounded_rectangle([PX0, PY0, PX1, PY1], radius=R, fill=PAPER + (255,))
d.rounded_rectangle([PX0, PY0, PX1, PY1], radius=R, outline=DARK + (255,), width=1)

# ---- 右下角杯印：只在正文区外，几乎看不见 ----
ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
rd = ImageDraw.Draw(ring)
cx, cy, rad = 286, 378, 14
rd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(150, 124, 96, 255), width=2)
rd.ellipse([cx - rad + 4, cy - rad + 4, cx + rad - 4, cy + rad - 4], outline=(150, 124, 96, 255), width=1)
ring = ring.filter(ImageFilter.GaussianBlur(1.2))
ring.putalpha(ring.split()[3].point(lambda v: int(v * 0.06)))
img.alpha_composite(ring)

# ---- 铁环：双线螺旋夹 + 环内侧能看见「另一半」----
#   一根钢丝 6 排，逐排量自原版：
#     y+0  x4..15 深（上缘）
#     y+1  x1..3 深 | x4..15 中调 | x16..25 钢 | x26..27 深 | x28..30 中调
#     y+2  x0 深 | x1..15 中调 | x16..24 钢 | x25..30 中调
#     y+3  x0 深 | x1..2 中调 | x3..5 钢 | x6..14 浅（环的内侧）| x15..23 钢 | x24..30 中调
#     y+4  同 y+1
#     y+5  同 y+0（下缘）
LT = (188, 190, 172)          # 环内侧那一半的浅色，几乎纸色
WIRE_LO = (108, 120, 112)     # 环的远半（左半）——比近半暗一档，铁环才有体积

WIRE_ROWS = [
    [(4, 15, DARK)],
    [(1, 3, DARK), (4, 15, WIRE_LO), (16, 25, WIRE_HI), (26, 27, DARK), (28, 30, WIRE)],
    [(0, 0, DARK), (1, 15, WIRE_LO), (16, 24, WIRE_HI), (25, 30, WIRE)],
    [(0, 0, DARK), (1, 2, WIRE_LO), (3, 5, WIRE_HI), (6, 14, LT), (15, 23, WIRE_HI), (24, 30, WIRE)],
    [(1, 3, DARK), (4, 15, WIRE_LO), (16, 25, WIRE_HI), (26, 27, DARK), (28, 30, WIRE)],
    [(4, 15, DARK)],
]


def draw_wire(y0):
    for dy, segs in enumerate(WIRE_ROWS):
        for x0, x1, c in segs:
            d.line([(x0 - 1, y0 + dy), (x1 - 1, y0 + dy)], fill=c + (255,))


def draw_ring(cy):
    draw_wire(cy - 6)
    draw_wire(cy)
    # 右端脊柱：一条深色把两根钢丝连起来
    d.rectangle([25, cy - 6, 29, cy + 5], fill=DARK + (255,))
    d.rectangle([26, cy - 5, 28, cy + 4], fill=CLAMP + (255,))
    d.line([(26, cy - 4), (26, cy + 3)], fill=WIRE + (255,))


for i in range(9):
    draw_ring(30 + i * 44)

noise_pass()

ap = argparse.ArgumentParser()
ap.add_argument("--x4", action="store_true")
a = ap.parse_args()
OUT.parent.mkdir(parents=True, exist_ok=True)
img.save(OUT)
print("saved", OUT, img.size)
if a.x4:
    img.resize((W * 2, H * 2), Image.NEAREST).save(HERE / "art" / "manual_page_x2.png")
