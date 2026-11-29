# -*- coding: utf-8 -*-
from PIL import Image
import os
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\63\63c088f4466f09d4ea779ddf1b2319d9e11fea467f94129931bd8a647f0b9087"
OUT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art"
im = Image.open(SRC).convert("RGB")
print("src", im.size)
def out(name, box, scale=1):
    c = im.crop(box)
    if scale != 1:
        c = c.resize((c.width*scale, c.height*scale), Image.NEAREST)
    p = os.path.join(OUT, name)
    c.save(p)
    print(name, c.size)
out("ref_grinder_user.png", (730, 690, 1070, 1900))
out("ref_grinder_top.png",  (745, 700, 1050, 1090), 2)
out("ref_grinder_mid.png",  (745, 1030, 1050, 1400), 2)
out("ref_grinder_bot.png",  (745, 1340, 1050, 1900), 2)
