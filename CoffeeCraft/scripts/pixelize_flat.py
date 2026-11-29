# -*- coding: utf-8 -*-
"""把平涂渲染按指定宽高（可非等比）缩进 48x64，再压到固定机器色板。"""
import argparse
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw_roaster_palette import PALETTE  # noqa: E402

COLS, ROWS = 48, 64


def near(c, pal):
    best, bd = None, 1e9
    for p in pal:
        dd = (c[0]-p[0])**2*0.30 + (c[1]-p[1])**2*0.59 + (c[2]-p[2])**2*0.11
        if dd < bd:
            bd, best = dd, p
    return best


ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("out")
ap.add_argument("--w", type=int, default=46)
ap.add_argument("--h", type=int, default=62)
ap.add_argument("--colors", type=int, default=0)
a = ap.parse_args()

im = Image.open(a.src).convert("RGB")
W, H = im.size
px = im.load()
x0, y0, x1, y1 = W, H, 0, 0
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]
        if not (r > 242 and g > 242 and b > 242):
            x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
crop = im.crop((x0, y0, x1 + 1, y1 + 1)).resize((a.w, a.h), Image.NEAREST)

pal = PALETTE
if a.colors:
    pal = [p for i, p in enumerate(PALETTE) if i < a.colors]

out = Image.new("RGBA", (COLS, ROWS), (0, 0, 0, 0))
op = out.load()
ox, oy = (COLS - a.w) // 2, (ROWS - a.h) // 2
cp = crop.load()
for y in range(a.h):
    for x in range(a.w):
        c = cp[x, y]
        if min(c) > 238:
            continue
        op[ox + x, oy + y] = near(c, pal) + (255,)

# 描边
edge = []
for y in range(ROWS):
    for x in range(COLS):
        if op[x, y][3]:
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < COLS and 0 <= ny < ROWS and op[nx, ny][3]:
                edge.append((x, y))
                break
for x, y in edge:
    op[x, y] = PALETTE[0] + (255,)

for y in range(ROWS):
    for x in range(COLS):
        if op[x, y][3] == 0:
            op[x, y] = (0, 0, 0, 3)

out.save(a.out)
out.resize((COLS * 8, ROWS * 8), Image.NEAREST).save(a.out.replace(".png", "_x8.png"))
filled = [(x, y) for y in range(ROWS) for x in range(COLS) if out.getpixel((x, y))[3] == 255]
print("colours", len({out.getpixel(t) for t in filled}), "size", out.size)
