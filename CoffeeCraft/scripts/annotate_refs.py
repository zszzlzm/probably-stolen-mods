# -*- coding: utf-8 -*-
"""1) 给官网整机图打部件标注；2) 出一张 3:4 的干净参考图（喂扩散模型用）。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
SRC = os.path.join(ROOT, "refs", "roaster", "official", "official_01.jpg")
OUT_ANN = os.path.join(ROOT, "refs", "roaster", "annotated_official_01.png")
OUT_REF = os.path.join(ROOT, "refs", "roaster", "ref_r15_768x1024.png")

FONT = r"C:\Windows\Fonts\msyh.ttc"

im = Image.open(SRC).convert("RGBA")
W, H = im.size

marks = [
    (1150, 200, "料斗"),
    (1180, 520, "落料槽"),
    (1080, 830, "鼓面/门"),
    (1140, 900, "取样勺"),
    (1330, 1260, "冷却盘"),
    (330, 1300, "控制面板"),
    (520, 1200, "压力表"),
    (1480, 1460, "集尘箱"),
]

ann = im.copy()
d = ImageDraw.Draw(ann)
font = ImageFont.truetype(FONT, 46)
for i, (x, y, label) in enumerate(marks, start=1):
    r = 30
    d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 60, 60, 255), width=6)
    d.text((x - 12, y - 26), str(i), fill=(255, 60, 60, 255), font=font)

legend = "  ".join("%d %s" % (i, m[2]) for i, m in enumerate(marks, start=1))
legend_img = Image.new("RGBA", (W, 120), (255, 255, 255, 255))
ld = ImageDraw.Draw(legend_img)
lf = ImageFont.truetype(FONT, 44)
ld.text((40, 30), legend, fill=(20, 20, 20, 255), font=lf)
ann = Image.alpha_composite(Image.new("RGBA", (W, H + 120), (255, 255, 255, 255)),
                            Image.new("RGBA", (W, H + 120), (0, 0, 0, 0)))
ann.paste(im, (0, 0))
# 重新画标记到合成图上
d = ImageDraw.Draw(ann)
for i, (x, y, label) in enumerate(marks, start=1):
    r = 30
    d.ellipse([x - r, y - r, x + r, y + r], outline=(230, 40, 40, 255), width=6)
    d.text((x - 12, y - 26), str(i), fill=(230, 40, 40, 255), font=font)
ann.paste(legend_img, (0, H))
ann.save(OUT_ANN)

# 干净参考：白底、3:4、机器居中
box = im.convert("RGB")
ratio = 768 / 1024
canvas = Image.new("RGB", (768, 1024), (255, 255, 255))
scaled = box.resize((int(W * 0.98), int(H * 0.98)), 1)
canvas.paste(scaled, ((768 - scaled.width) // 2, (1024 - scaled.height) // 2))
canvas.save(OUT_REF)
print("annotated", OUT_ANN, ann.size)
print("ref", OUT_REF, canvas.size)