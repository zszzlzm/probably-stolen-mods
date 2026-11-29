# -*- coding: utf-8 -*-
from collections import Counter
from PIL import Image

im = Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Items\cc_roaster.png").convert("RGBA")
p = im.load()
W, H = im.size
c = Counter(p[x, y] for y in range(H) for x in range(W) if p[x, y][3] == 255)
for col, n in c.most_common():
    print("%-28s %4d" % (str(col), n))
print("total colours", len(c))
vis = sum(1 for (x, y) in [(8,8),(24,8),(40,8),(8,24),(24,24),(40,24),(8,40),(24,40),(40,40),(8,56),(24,56),(40,56)] if p[x, y][3] == 255)
print("visible cell centres", vis, "/12")
