# -*- coding: utf-8 -*-
"""cc_brewer.png 自检：尺寸 / 透明背景 / 色数 / 游戏判格（3x4 = 12 格）。"""
import pathlib
import sys

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
PNG = HERE / "mod" / "Textures" / "Items" / "cc_brewer.png"
W, H = 48, 64
CELLS = 12
MAX_COLOURS = 16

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
    fail("alpha 只该有 0/3/255，这里 %s" % alphas)

opaque = {px[x, y][:3] for y in range(H) for x in range(W) if px[x, y][3] == 255}
if len(opaque) > MAX_COLOURS:
    fail("不透明色数 %d 超过 %d" % (len(opaque), MAX_COLOURS))

hit = vis = 0
for cy in range(4):
    for cx in range(3):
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
