# -*- coding: utf-8 -*-
from PIL import Image
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\ca\cac163eb4ca834383831cb3619426a82949ef028931740c879c7c46588774424"
OUT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art"
im = Image.open(SRC).convert("RGBA")
print("size", im.size)
# 左缘 40 px 放大
c = im.crop((0, 0, 44, 402))
c.resize((c.width * 5, c.height * 5), Image.NEAREST).save(OUT + r"\ref_page_left.png")
# 右下角
c2 = im.crop((250, 330, 314, 402))
c2.resize((c2.width * 6, c2.height * 6), Image.NEAREST).save(OUT + r"\ref_page_corner.png")
px = im.load()
for name, (x, y) in {"strip": (8, 200), "body": (150, 200), "ring": (10, 118), "edge_r": (310, 200), "top": (150, 4)}.items():
    print(name, px[x, y])
