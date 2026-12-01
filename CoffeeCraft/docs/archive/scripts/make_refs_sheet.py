# -*- coding: utf-8 -*-
"""把参考图排成一张带编号的联系表，方便指认部件。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
FONT = r"C:\Windows\Fonts\msyh.ttc"
items = [
    (os.path.join(ROOT, "refs", "roaster", "official", "official_01.jpg"), "1  official_01 整机"),
    (os.path.join(ROOT, "refs", "roaster", "official", "official_02.jpg"), "2  official_02 控制面板"),
    (os.path.join(ROOT, "refs", "roaster", "official", "official_03.jpg"), "3  official_03 鼓面"),
    (os.path.join(ROOT, "refs", "roaster", "s1.png"), "4  s1 整机（另一种机型）"),
    (os.path.join(ROOT, "refs", "roaster", "s2.png"), "5  s2 背面"),
    (os.path.join(ROOT, "refs", "roaster", "s3.png"), "6  s3 正面"),
]
font = ImageFont.truetype(FONT, 20)
cell, pad, cap = 420, 16, 34
cols, rows = 3, 2
W = cols * cell + pad * (cols + 1)
H = rows * (cell + cap) + pad * (rows + 1)
out = Image.new("RGBA", (W, H), (30, 30, 34, 255))
d = ImageDraw.Draw(out)
for i, (p, label) in enumerate(items):
    r, c = divmod(i, cols)
    x = pad + c * (cell + pad)
    y = pad + r * (cell + cap + pad)
    im = Image.open(p).convert("RGBA")
    im.thumbnail((cell, cell), 1)
    tile = Image.new("RGBA", (cell, cell), (245, 245, 245, 255))
    tile.alpha_composite(im, ((cell - im.width) // 2, (cell - im.height) // 2))
    out.alpha_composite(tile, (x, y))
    d.text((x + 6, y + cell + 6), label, fill=(210, 210, 210), font=font)
out.save(os.path.join(ROOT, "art", "roaster_refs_sheet.png"))
print("ok", out.size)
