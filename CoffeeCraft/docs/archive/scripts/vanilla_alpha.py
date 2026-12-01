# -*- coding: utf-8 -*-
"""按游戏真正的判据（alpha > 0）和"看得见"的判据（alpha >= 128）分别算占格。"""
import os
from PIL import Image

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "refs", "vanilla", "machines")
CS = [(8, 8), (24, 8), (40, 8), (8, 24), (24, 24), (40, 24),
      (8, 40), (24, 40), (40, 40), (8, 56), (24, 56), (40, 56)]
for n in ("hydroponic", "purifier", "blender"):
    im = Image.open(os.path.join(D, n + ".png")).convert("RGBA")
    W, H = im.size
    p = im.load()
    g = sum(1 for c in CS if c[0] < W and c[1] < H and p[c][3] > 0)
    v = sum(1 for c in CS if c[0] < W and c[1] < H and p[c][3] >= 128)
    xs = [x for y in range(H) for x in range(W) if p[x, y][3] >= 128]
    ys = [y for y in range(H) for x in range(W) if p[x, y][3] >= 128]
    print("%-10s %dx%d  游戏判据 %2d 格  看得见 %2d 格  可见外框 x%d-%d y%d-%d"
          % (n, W, H, g, v, min(xs), max(xs), min(ys), max(ys)))
