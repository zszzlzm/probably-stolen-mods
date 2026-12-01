# -*- coding: utf-8 -*-
"""直接从公开照片取 5 档色：按亮度分位切 5 段，每段取均值。"""
import colorsys, os
from PIL import Image

ROOT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
SRC = os.path.join(ROOT, "refs", "vanilla", "coffee_bean.png")
ART = os.path.join(ROOT, "art")
PHOTO = os.path.join(ROOT, "refs", "photo", "ref01.jpg")

VANILLA = {(0x29,0x22,0x34):0, (0x39,0x2e,0x3c):1, (0x64,0x34,0x3b):2, (0x7d,0x4f,0x4a):3, (0xa9,0x68,0x47):4}

im = Image.open(PHOTO).convert("RGB")
w, h = im.size
im = im.crop((int(w*0.15), int(h*0.15), int(w*0.85), int(h*0.85))).resize((300, 220), 1)
px = list(im.getdata())
def luma(c): return 0.299*c[0] + 0.587*c[1] + 0.114*c[2]
px.sort(key=luma)
px = [c for c in px if 20 <= luma(c) <= 245]
n = len(px)
bands = [(0.02,0.12),(0.15,0.30),(0.38,0.52),(0.62,0.76),(0.86,0.97)]
ramp = []
for lo, hi in bands:
    seg = px[int(n*lo):int(n*hi)]
    r = sum(c[0] for c in seg)//len(seg); g = sum(c[1] for c in seg)//len(seg); b = sum(c[2] for c in seg)//len(seg)
    ramp.append((r,g,b))
print("photo ramp:", " ".join("#%02x%02x%02x" % c for c in ramp))

src = Image.open(SRC).convert("RGBA")
out = src.copy(); q = out.load()
for y in range(16):
    for x in range(16):
        r,g,b,a = q[x,y]
        if a == 255:
            q[x,y] = ramp[VANILLA[(r,g,b)]] + (255,)
out.save(os.path.join(ART, "bean_j_photo.png"))

# 对照条：照片五档 + 两种候选
strip = Image.new("RGBA", (5*40+20, 40+20), (0x1b,0x1b,0x1f,255))
for i, c in enumerate(ramp):
    for yy in range(40):
        for xx in range(40):
            strip.putpixel((10+i*40+xx, 10+yy), c+(255,))
strip.save(os.path.join(ART, "bean_photo_swatches.png"))
