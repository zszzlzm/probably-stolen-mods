# -*- coding: utf-8 -*-
"""cc_grinder.png 自检：尺寸 / 透明背景 / 色数 / 游戏判格。

占格规则见 GameItem.cs:386-417：每格中心 (16k+8, H-16k-8) 取样，alpha>0 就算占格。
原版机器图（hydroponic 等）背景是 alpha=3 而不是 0，所以这里也按 0/3/255 判。
"""
import pathlib
import sys

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
PNG = HERE / "mod" / "Textures" / "Items" / "cc_grinder.png"
W, H = 32, 48
CELLS = 6          # 2x3
MAX_COLOURS = 16   # 原版机器 12-16

img = Image.open(PNG).convert("RGBA")
px = img.load()
ok = True

def fail(msg):
    global ok
    ok = False
    print("  [X] " + msg)

if img.size != (W, H):
    fail("尺寸 %dx%d，应为 %dx%d" % (img.width, img.height, W, H))

alphas = sorted({px[x, y][3] for y in range(H) for x in range(W)})
if not set(alphas) <= {0, 3, 255}:
    fail("alpha 只有 0/3/255 三档，这里有 %s" % alphas)

opaque = {px[x, y][:3] for y in range(H) for x in range(W) if px[x, y][3] == 255}
if len(opaque) > MAX_COLOURS:
    fail("不透明色数 %d 超过 %d" % (len(opaque), MAX_COLOURS))

hit = 0
vis = 0
for cy in range(3):
    for cx in range(2):
        x = cx * 16 + 8
        y = H - 1 - (cy * 16 + 8)
        if px[x, y][3] > 0:
            hit += 1
        if px[x, y][3] == 255:
            vis += 1
if hit != CELLS:
    fail("游戏判格 %d/%d" % (hit, CELLS))

print("%dx%d | 色数 %d | alpha %s | 判格 %d/%d | 可见格心 %d/%d %s"
      % (W, H, len(opaque), "/".join(str(a) for a in alphas), hit, CELLS, vis, CELLS,
         "[OK]" if ok else "[FAIL]"))
sys.exit(0 if ok else 1)
