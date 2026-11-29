# -*- coding: utf-8 -*-
"""原版水培机/净水机的占形：alpha 外接框 + 逐行左右边界。"""
import os
from PIL import Image

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "refs", "vanilla", "machines")
for n in ("hydroponic", "purifier"):
    im = Image.open(os.path.join(D, n + ".png")).convert("RGBA")
    W, H = im.size
    a = im.split()[-1].load()
    xs = [x for y in range(H) for x in range(W) if a[x, y] > 0]
    ys = [y for y in range(H) for x in range(W) if a[x, y] > 0]
    print("== %s %dx%d  filled bbox x %d-%d (w %d)  y %d-%d (h %d)"
          % (n, W, H, min(xs), max(xs), max(xs) - min(xs) + 1, min(ys), max(ys), max(ys) - min(ys) + 1))
    print("   色数", len({im.getpixel((x, y)) for y in range(H) for x in range(W) if a[x, y] > 0}))
    for y in range(0, H, 2):
        row = [x for x in range(W) if a[x, y] > 0]
        if row:
            print("   y%2d  %2d..%-2d  w%2d" % (y, min(row), max(row), max(row) - min(row) + 1))
