# -*- coding: utf-8 -*-
import colorsys, os
from PIL import Image

ROOT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
SRC = os.path.join(ROOT, "refs", "vanilla", "coffee_bean.png")
ART = os.path.join(ROOT, "art")

VANILLA = {(0x29,0x22,0x34):0, (0x39,0x2e,0x3c):1, (0x64,0x34,0x3b):2, (0x7d,0x4f,0x4a):3, (0xa9,0x68,0x47):4}

def hsv_ramp(h_deg, s0, s1, v0, v1, n=5):
    out = []
    for i in range(n):
        t = i/(n-1)
        s = s0 + (s1-s0)*t
        v = v0 + (v1-v0)*t
        r,g,b = colorsys.hsv_to_rgb(h_deg/360.0, s, v)
        out.append((int(r*255+0.5), int(g*255+0.5), int(b*255+0.5)))
    return out

CANDS = {
    "e_h70": hsv_ramp(70, 0.42, 0.24, 0.24, 0.74),
    "f_h60": hsv_ramp(60, 0.40, 0.22, 0.24, 0.74),
    "g_h80": hsv_ramp(80, 0.42, 0.24, 0.24, 0.74),
    "h_h65_pale": hsv_ramp(65, 0.34, 0.18, 0.26, 0.78),
}

def recolor(src, ramp):
    out = src.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r,g,b,a = px[x,y]
            if a == 255:
                px[x,y] = ramp[VANILLA[(r,g,b)]] + (255,)
    return out

src = Image.open(SRC).convert("RGBA")
imgs = [("vanilla", src)]
for k, ramp in CANDS.items():
    im = recolor(src, ramp); im.save(os.path.join(ART, "bean_%s.png" % k)); imgs.append((k, im))
imgs.append(("d_now", Image.open(os.path.join(ART, "bean_d_jade_hi.png")).convert("RGBA")))

sc, gap = 10, 12
c = Image.new("RGBA", (len(imgs)*(160+gap)+gap, 160+gap*2), (0x1b,0x1b,0x1f,255))
x = gap
for k, im in imgs:
    c.alpha_composite(im.resize((160,160),0), (x, gap)); x += 160+gap
c.save(os.path.join(ART, "bean_ramps_x10.png"))

# 色板对照
for k, ramp in CANDS.items():
    print(k, " ".join("#%02x%02x%02x" % c for c in ramp))
print("d_now", " ".join("#%02x%02x%02x" % c for c in [(0x1e,0x2a,0x25),(0x2a,0x3d,0x33),(0x36,0x52,0x44),(0x4a,0x6b,0x52),(0x7c,0x9d,0x76)]))
