# -*- coding: utf-8 -*-
from PIL import Image
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\17\171c4316c5d301264d4ea72f8cc4cb009e44e87240b3068600b03238254ca876"
OUT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art"
im = Image.open(SRC).convert("RGB")
print("src", im.size)
# 整页
page = im.crop((1000, 20, 1880, 1430))
page.save(OUT + r"\ref_manual_page.png")
print("page", page.size)
# 左缘螺旋特写
sp = im.crop((1010, 40, 1180, 1420))
sp = sp.resize((sp.width * 2, sp.height * 2), Image.LANCZOS)
sp.save(OUT + r"\ref_manual_spiral.png")
print("spiral", sp.size)
# 纸色取样
px = im.load()
for name, (x, y) in {"paper_mid": (1400, 700), "paper_top": (1400, 120), "paper_bot": (1400, 1300)}.items():
    r = g = b = n = 0
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            p = px[x + dx, y + dy]; r += p[0]; g += p[1]; b += p[2]; n += 1
    print(name, "#%02X%02X%02X" % (r//n, g//n, b//n))
