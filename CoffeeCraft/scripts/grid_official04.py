# -*- coding: utf-8 -*-
"""把官方图套进 48x64 的格子，量出各部件落在第几格。"""
import pathlib
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parents[1]
REF = HERE / "refs" / "roaster" / "official" / "official_04.png"
OUT = HERE / "refs" / "roaster" / "official_04_grid.png"

CELL = 16
COLS, ROWS = 48, 64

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
print("机器像素框", (minx, miny, maxx, maxy), "宽", bw, "高", bh, "宽高比", round(bw / bh, 3))

# 机器放进 44 列 x 58 行，居中
cw, ch = 44, 58
x0 = (COLS - cw) // 2
y0 = (ROWS - ch) // 2
sx = (cw * CELL) / bw
sy = (ch * CELL) / bh
s = min(sx, sy)
nw, nh = round(bw * s), round(bh * s)
crop = im.crop((minx, miny, maxx + 1, maxy + 1)).resize((nw, nh), Image.LANCZOS)

canvas = Image.new("RGB", (COLS * CELL, ROWS * CELL), (255, 255, 255))
ox = (COLS * CELL - nw) // 2
oy = (ROWS * CELL - nh) // 2
canvas.paste(crop, (ox, oy))

d = ImageDraw.Draw(canvas, "RGBA")
for c in range(COLS + 1):
    a = 110 if c % 8 else 200
    d.line([(c * CELL, 0), (c * CELL, ROWS * CELL)], fill=(255, 0, 0, a), width=1)
for r_ in range(ROWS + 1):
    a = 110 if r_ % 8 else 200
    d.line([(0, r_ * CELL), (COLS * CELL, r_ * CELL)], fill=(255, 0, 0, a), width=1)

big = canvas.resize((COLS * CELL * 2, ROWS * CELL * 2), Image.NEAREST)
big.save(OUT)
print("格子映射：机器占 %d 列 x %d 行，左上角 cell (%d,%d)" % (cw, ch, x0, y0))
print("缩放后像素", (nw, nh), "偏移", (ox, oy))
print("写出", OUT)
