# -*- coding: utf-8 -*-
from PIL import Image
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\5d\5d232db354ff834efbc385eb5181b0d22e176660a71dc6d36a078ef9c368a488"
OUT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art"
im = Image.open(SRC).convert("RGB")
print("src", im.size)
def out(name, box, scale=1):
    c = im.crop(box)
    if scale != 1:
        c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    c.save(OUT + "\\" + name)
    print(name, c.size)
out("ref_brewer_user.png", (250, 620, 1550, 2280))
out("ref_brewer_top.png", (280, 640, 1500, 1120), 2)
out("ref_brewer_mid.png", (280, 1050, 1500, 1700), 2)
out("ref_brewer_bot.png", (280, 1550, 1500, 2280), 2)
