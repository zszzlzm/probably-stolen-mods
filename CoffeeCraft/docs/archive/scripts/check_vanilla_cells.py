# -*- coding: utf-8 -*-
"""核对原版机器贴图尺寸与格心覆盖。"""
import os
from PIL import Image

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "refs", "vanilla", "machines")
for n in ("hydroponic", "purifier", "blender", "printer_off", "chem_finisher", "furnace"):
    im = Image.open(os.path.join(D, n + ".png"))
    W, H = im.size
    a = im.split()[-1].load()
    cs = [(8, 8), (24, 8), (40, 8), (8, 24), (24, 24), (40, 24),
          (8, 40), (24, 40), (40, 40), (8, 56), (24, 56), (40, 56)]
    hit = [c for c in cs if c[0] < W and c[1] < H and a[c] > 0]
    miss = [c for c in cs if c[0] < W and c[1] < H and a[c] == 0]
    print("%-14s %-9s cells %dx%d  centres %2d/%2d  miss %s"
          % (n, "%dx%d" % (W, H), W // 16, H // 16, len(hit), (W // 16) * (H // 16),
             miss if miss else "-"))
