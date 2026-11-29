# -*- coding: utf-8 -*-
"""烘焙机贴图自检：尺寸、占格、alpha、色数。

alpha 允许 0 / 3 / 255：
  原版 hydroponic.png 的背景 alpha 就是 3，GameItem.cs:409 取样 a>0，
  所以背景留 3 能保证 3x4 全占；纯 0 会让没画到的角上格心丢失。
"""
import os
import sys
from collections import Counter
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "mod", "Textures", "Items", "cc_roaster.png")
im = Image.open(P).convert("RGBA")
px = im.load()
W, H = im.size
errs = []

if (W, H) != (48, 64):
    errs.append("尺寸 %s，应为 48x64" % (im.size,))

alphas = {px[x, y][3] for y in range(H) for x in range(W)}
if not alphas <= {0, 3, 255}:
    errs.append("alpha 有非法值（只允许 0/3/255）：%s" % sorted(alphas))

centres = [(8, 8), (24, 8), (40, 8), (8, 24), (24, 24), (40, 24),
           (8, 40), (24, 40), (40, 40), (8, 56), (24, 56), (40, 56)]
game = [c for c in centres if px[c][3] > 0]
vis = [c for c in centres if px[c][3] == 255]
if len(game) < 12:
    errs.append("游戏判格只有 %d/12，缺 %s" % (len(game), [c for c in centres if c not in game]))

cols = Counter(px[x, y] for y in range(H) for x in range(W) if px[x, y][3] == 255)
if len(cols) > 16:
    errs.append("色数 %d > 16（原版机器 12-16）" % len(cols))

print("尺寸 %dx%d | 色数 %d | 游戏判格 %d/12 | 可见格心 %d/12"
      % (W, H, len(cols), len(game), len(vis)))
if errs:
    print("[FAIL]")
    for e in errs:
        print("  -", e)
    sys.exit(1)
print("[OK] 全部通过")
