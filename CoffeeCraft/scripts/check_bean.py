# -*- coding: utf-8 -*-
"""生豆贴图自检：尺寸、alpha、色数、剪影是否和原版逐像素一致。

留边这条不查：原版 coffee_bean 自己就顶到画布边缘（左/右/下都有实心像素），
改色要保剪影，就不能为了留边去瘦一圈。新画的图才守 1px 留边。
"""
import os
import sys
from collections import Counter
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "mod", "Textures", "Items", "cc_bean_green.png")
V = os.path.join(ROOT, "refs", "vanilla", "coffee_bean.png")

im = Image.open(P).convert("RGBA")
van = Image.open(V).convert("RGBA")
px, vp = im.load(), van.load()
errs = []

if im.size != (16, 16):
    errs.append("尺寸 %s，应为 16x16" % (im.size,))

alphas = {px[x, y][3] for y in range(16) for x in range(16)}
if not alphas <= {3, 255}:
    errs.append("alpha 出现非 3/255 值：%s" % sorted(alphas))

colors = Counter(px[x, y] for y in range(16) for x in range(16) if px[x, y][3] == 255)
if len(colors) > 8:
    errs.append("可见色 %d > 8" % len(colors))

alpha_diff = [(x, y) for y in range(16) for x in range(16) if px[x, y][3] != vp[x, y][3]]
if alpha_diff:
    errs.append("alpha 和原版不一致：%s" % alpha_diff[:8])

border = [(x, y) for y in range(16) for x in range(16)
          if (x in (0, 15) or y in (0, 15)) and px[x, y][3] == 255]
if border:
    print("提示：%d 个实心像素贴着画布边（原版同样如此，保剪影不改）" % len(border))

print("尺寸 16x16 | 可见色 %d | alpha %s" % (len(colors), sorted(alphas)))
for c, n in colors.most_common():
    print("  #%02x%02x%02x  %d" % (c[0], c[1], c[2], n))
if errs:
    print("\n[FAIL]")
    for e in errs:
        print("  -", e)
    sys.exit(1)
print("\n[OK] 全部通过")
