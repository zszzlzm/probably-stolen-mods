# -*- coding: utf-8 -*-
"""烘焙机 cc_roaster，48x64（3x4 格）——简化版：滚筒 + 料斗 + 冷却盘三件。

视角：正立面 + 原版机器的俯仰（顶面/圆口各露一条窄带），不假装 s1103 有俯视。
画法：剪影先行，1x 能认出再上色；细节只留圆门、面板一条灯、盘口椭圆。
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 48, 64

PAL = {
    "E": (0x00, 0x00, 0x00), "K": (0x29, 0x22, 0x34), "d": (0x36, 0x3F, 0x4A),
    "D": (0x3F, 0x4A, 0x52), "B": (0x5F, 0x68, 0x68), "L": (0x88, 0x94, 0x8A),
    "w": (0xA8, 0xAE, 0xA5), "C": (0xD5, 0xD2, 0xB8), "T": (0x27, 0x56, 0x54),
    "t": (0x45, 0x91, 0x8B), "g": (0x3D, 0x82, 0x3F), "y": (0xD5, 0xA5, 0x4A),
    "o": (0xC9, 0x7A, 0x33), "a": (0x9F, 0x52, 0x6D), "r": (0x6B, 0x4A, 0x2A),
    "R": (0x9A, 0x6A, 0x3C), "q": (0xC0, 0x8A, 0x52),
}

g = [["."] * W for _ in range(H)]

def put(x, y, k):
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = k

def rect(x0, y0, x1, y1, k):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(x, y, k)

# ---------- 1. 滚筒：横卧圆柱，左上圆角 ----------
for y in range(6, 43):
    if y < 13:
        l = 2 + (13 - y)
    else:
        l = 2
    rect(l, y, 33, y, "R")
# 顶面亮带（俯仰能看到的滚筒上表面）
rect(6, 6, 31, 7, "q")
rect(4, 8, 32, 8, "q")
# 左端受光
rect(2, 13, 3, 42, "q")
# 底部与右端压暗
rect(4, 42, 33, 42, "r")
rect(32, 9, 33, 42, "r")

# ---------- 2. 圆门 ----------
cx, cy, rr = 17, 26, 7
for y in range(cy - rr - 1, cy + rr + 2):
    for x in range(cx - rr - 1, cx + rr + 2):
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        if d2 > (rr + 1) ** 2:
            continue
        if d2 > rr * rr:
            put(x, y, "K")
        elif d2 > (rr - 2) ** 2:
            put(x, y, "w" if (x - cx) + (y - cy) < 0 else "L")
        else:
            put(x, y, "d")
rect(13, 26, 21, 26, "L")
put(12, 26, "w")
put(22, 26, "D")

# ---------- 3. 右侧机箱（落料槽 + 机身右侧） ----------
rect(34, 9, 45, 42, "K")
rect(35, 10, 44, 41, "d")
rect(35, 10, 36, 41, "D")
# 落料槽把料斗接进鼓面
rect(34, 10, 40, 18, "K")
rect(35, 11, 39, 17, "d")
rect(36, 12, 38, 13, "R")
# 机箱上的散热缝
for y in (24, 28, 32):
    rect(37, y, 42, y, "K")
    rect(37, y + 1, 42, y + 1, "D")

# ---------- 4. 料斗 ----------
rect(30, 1, 44, 2, "w")
rect(29, 3, 45, 3, "L")
rect(31, 4, 43, 4, "K")
rect(32, 5, 42, 5, "d")
rect(31, 6, 43, 6, "K")
for y, (l, r) in [(7, (31, 43)), (8, (32, 42)), (9, (33, 42))]:
    rect(l, y, r, y, "L")
    put(l, y, "w")
    put(r, y, "D")

# ---------- 5. 底座 ----------
rect(3, 43, 45, 59, "B")
rect(4, 44, 44, 58, "D")
rect(3, 43, 45, 43, "K")
rect(3, 59, 45, 59, "K")
# 左下控制面板
rect(4, 46, 14, 57, "K")
rect(5, 47, 13, 56, "d")
rect(6, 48, 12, 49, "T")
rect(6, 48, 9, 48, "t")
put(7, 52, "g")
put(11, 52, "a")
rect(6, 54, 12, 55, "R")

# ---------- 6. 冷却盘 ----------
# 盘口：一个明显的扁椭圆（俯仰看到的那条），下面是短圆筒
for y in range(39, 47):
    for x in range(29, 48):
        d = ((x - 38) / 8.5) ** 2 + ((y - 43) / 2.2) ** 2
        if d <= 1.0:
            put(x, y, "d")
        elif d <= 1.35:
            put(x, y, "w" if y < 43 else "L")
rect(30, 47, 46, 57, "L")
rect(30, 47, 31, 57, "w")
rect(45, 47, 46, 57, "D")
rect(31, 57, 45, 57, "D")

# ---------- 7. 描边 ----------
out = [row[:] for row in g]
for y in range(H):
    for x in range(W):
        if g[y][x] != ".":
            continue
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < W and 0 <= ny < H and g[ny][nx] != ".":
                out[y][x] = "E"
                break

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
px = img.load()
for y in range(H):
    for x in range(W):
        k = out[y][x]
        if k != ".":
            px[x, y] = PAL[k] + (255,)

os.makedirs(os.path.join(ROOT, "mod", "Textures", "Items"), exist_ok=True)
img.save(os.path.join(ROOT, "mod", "Textures", "Items", "cc_roaster.png"))
art = os.path.join(ROOT, "art")
os.makedirs(art, exist_ok=True)
img.resize((W * 8, H * 8), 0).save(os.path.join(art, "cc_roaster_x8.png"))

centres = [(8, 8), (24, 8), (40, 8), (8, 24), (24, 24), (40, 24),
           (8, 40), (24, 40), (40, 40), (8, 56), (24, 56), (40, 56)]
miss = [(x, y) for (x, y) in centres if img.getpixel((x, y))[3] == 0]
cols = len({img.getpixel((x, y)) for y in range(H) for x in range(W) if img.getpixel((x, y))[3] > 0})
print("cols", cols, "centres", 12 - len(miss), "/12", "miss", miss)