# -*- coding: utf-8 -*-
"""量 s1103 的部件比例，换算到 48x64 画布。"""
from PIL import Image
import colorsys

p = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\refs\gen\r15_view_s1103.png"
im = Image.open(p).convert("RGB")
W, H = im.size
px = im.load()

def is_bg(c):
    return c[0] > 242 and c[1] > 242 and c[2] > 242

# 机器外接框
xs, ys = [], []
for y in range(0, H, 2):
    for x in range(0, W, 2):
        if not is_bg(px[x, y]):
            xs.append(x); ys.append(y)
bbox = (min(xs), min(ys), max(xs), max(ys))
print("bbox", bbox, "size", bbox[2]-bbox[0], bbox[3]-bbox[1])

def classify(c):
    r, g, b = [v/255 for v in c]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    if v < 0.12: return "black"
    if s > 0.25 and 15 < h*360 < 45 and v > 0.35: return "copper"
    if 0.12 <= v <= 0.45: return "dark"
    return "steel"

boxes = {}
for y in range(bbox[1], bbox[3]+1, 2):
    for x in range(bbox[0], bbox[2]+1, 2):
        c = px[x, y]
        if is_bg(c): continue
        k = classify(c)
        b = boxes.setdefault(k, [x, y, x, y])
        b[0] = min(b[0], x); b[1] = min(b[1], y); b[2] = max(b[2], x); b[3] = max(b[3], y)
for k, b in boxes.items():
    print(k, b, "w", b[2]-b[0], "h", b[3]-b[1])

# 换算：机器框 -> 48x64
x0, y0, x1, y1 = bbox
mw, mh = x1-x0, y1-y0
sc = min(48/mw, 64/mh)
print("scale", round(sc, 4))
for k, b in boxes.items():
    print(k, "->", [round((b[i]- (x0 if i%2==0 else y0)) * sc) for i in range(4)])
