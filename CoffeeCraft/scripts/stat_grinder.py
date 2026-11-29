# -*- coding: utf-8 -*-
from PIL import Image
import pathlib
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
im = Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Items\cc_grinder.png").convert("RGBA")
print("size", im.size, "bytes", pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Items\cc_grinder.png").stat().st_size)
px = im.load()
alphas = {}
cols = {}
for y in range(im.height):
    for x in range(im.width):
        a = px[x, y][3]
        alphas[a] = alphas.get(a, 0) + 1
        if a == 255:
            cols[px[x, y][:3]] = cols.get(px[x, y][:3], 0) + 1
print("alpha", sorted(alphas.items()))
print("opaque colours", len(cols))
cells = []
for cy in range(3):
    for cx in range(2):
        x = int(cx * 16 + 8)
        y = im.height - 1 - int(cy * 16 + 8)
        cells.append(px[x, y][3] > 0)
print("game cells", sum(cells), "/ 6")
