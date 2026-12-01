# -*- coding: utf-8 -*-
"""把渲染压成 48x64 的字符图，按材质标字符，方便照着写像素脚本。"""
import pathlib
import sys
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
REF = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "refs/gen/r18_chunky_s1802.png")
COLS, ROWS, TOP, SIDE = 48, 64, 1, 1

im = Image.open(REF).convert("RGB")
W, H = im.size
px = im.load()
x0, y0, x1, y1 = W, H, 0, 0
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]
        if not (r > 242 and g > 242 and b > 242):
            x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
bw, bh = x1 - x0 + 1, y1 - y0 + 1
tw, th = COLS - 2 * SIDE, ROWS - TOP - 1
sc = min(tw / bw, th / bh)
w, h = round(bw * sc), round(bh * sc)
small = im.crop((x0, y0, x1 + 1, y1 + 1)).resize((w, h), Image.NEAREST)
sp = small.load()
ox, oy = (COLS - w) // 2, TOP
print("map %dx%d at (%d,%d)" % (w, h, ox, oy))


def kind(r, g, b):
    mx, mn = max(r, g, b), min(r, g, b)
    if r > 240 and g > 240 and b > 240:
        return "."
    if mx < 75:
        return "k"
    if r > 120 and g - b > 55 and g > 130:
        return "b"
    if r > 110 and r - g > 35 and g - b > 15:
        return "c"
    if mx > 150 and mn > 100 and mx - mn < 45:
        return "s"
    if mx > 120 and mx - mn < 30:
        return "d"
    return "x"


grid = [["." for _ in range(COLS)] for _ in range(ROWS)]
for y in range(h):
    for x in range(w):
        grid[oy + y][ox + x] = kind(*sp[x, y])

print("   " + "".join(str(c % 10) for c in range(COLS)))
for r_ in range(ROWS):
    print("%2d " % r_ + "".join(grid[r_]))
