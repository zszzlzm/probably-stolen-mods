# -*- coding: utf-8 -*-
"""按颜色分块，量出铜面/黄铜沿/黑色件/不锈钢在 48x64 格里的位置。"""
import pathlib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
REF = HERE / "refs" / "roaster" / "official" / "official_04.png"
CELL, COLS, ROWS = 16, 48, 64

im = Image.open(REF).convert("RGB")
W, H = im.size
px = im.load()
minx, miny, maxx, maxy = W, H, 0, 0
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]
        if not (r > 242 and g > 242 and b > 242):
            minx = min(minx, x); maxx = max(maxx, x)
            miny = min(miny, y); maxy = max(maxy, y)
bw, bh = maxx - minx + 1, maxy - miny + 1
s = min(44 * CELL / bw, 58 * CELL / bh)
cw, ch = round(bw * s), round(bh * s)
ox, oy = (COLS * CELL - cw) // 2, (ROWS * CELL - ch) // 2


def cell(x, y):
    return ((x - minx) * s + ox) / CELL, ((y - miny) * s + oy) / CELL


def kind(r, g, b):
    mx, mn = max(r, g, b), min(r, g, b)
    if mx < 70:
        return "black"
    if r > 110 and g - b > 45 and g > 130:
        return "brass"
    if r > 110 and r - g > 22 and g - b > 10:
        return "copper"
    if mx > 150 and mn > 110 and mx - mn < 40:
        return "steel"
    return None


boxes = {}
for y in range(miny, maxy + 1):
    for x in range(minx, maxx + 1):
        k = kind(*px[x, y])
        if not k:
            continue
        b = boxes.setdefault(k, [W, H, 0, 0, 0])
        b[0] = min(b[0], x); b[1] = min(b[1], y)
        b[2] = max(b[2], x); b[3] = max(b[3], y); b[4] += 1

print("机器像素框", (minx, miny, maxx, maxy))
for k, (x0, y0, x1, y1, n) in sorted(boxes.items(), key=lambda kv: -kv[1][4]):
    a = cell(x0, y0); c = cell(x1, y1)
    print("%-7s %6d px  cell x %.1f-%.2f  y %.1f-%.2f  (%dx%d 格)"
          % (k, n, a[0], c[0], a[1], c[1], round(c[0] - a[0]), round(c[1] - a[1])))
