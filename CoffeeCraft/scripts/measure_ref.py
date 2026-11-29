# -*- coding: utf-8 -*-
"""量平涂渲染里各部件的归一化位置（相对机身外接框），用来摆 48x64 的格子。"""
import pathlib
import sys
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
REF = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "refs/gen/r18_chunky_s1802.png")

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
print("bbox", (x0, y0, x1, y1), "w", bw, "h", bh, "ratio", round(bw / bh, 3))


def kind(r, g, b):
    mx, mn = max(r, g, b), min(r, g, b)
    if mx < 70:
        return "black"
    if r > 120 and g - b > 55 and g > 120:
        return "brass"
    if r > 110 and r - g > 30 and g - b > 20 and b < 110:
        return "copper"
    if mx > 150 and mn > 100 and mx - mn < 45:
        return "steel"
    return None


acc = {}
for y in range(y0, y1 + 1):
    for x in range(x0, x1 + 1):
        k = kind(*px[x, y])
        if not k:
            continue
        a = acc.setdefault(k, [1e9, 1e9, -1, -1, 0])
        a[0] = min(a[0], x); a[1] = min(a[1], y)
        a[2] = max(a[2], x); a[3] = max(a[3], y); a[4] += 1

for k, (ax, ay, bx, by, n) in sorted(acc.items(), key=lambda kv: -kv[1][4]):
    print("%-7s %7d px  x %.3f-%.3f  y %.3f-%.3f  (%.0f%%x%.0f%% of body)"
          % (k, n, (ax - x0) / bw, (bx - x0) / bw, (ay - y0) / bh, (by - y0) / bh,
             100 * (bx - ax) / bw, 100 * (by - ay) / bh))
