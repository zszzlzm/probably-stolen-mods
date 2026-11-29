# -*- coding: utf-8 -*-
"""烘焙机剪影底稿：先立"横卧滚筒 + 顶右料斗 + 右前冷却盘"的外形，再谈细节。

上一版的问题是外轮廓是个方箱，所以滚筒画成再圆的圆也只是"箱子上贴了个圆"。
Santoker 的剪影是：左上是一段横卧圆柱的圆顶，右上被料斗压平，右前伸出一个圆盘。
"""
import os
from PIL import Image

ROOT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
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

# 1) 滚筒：横卧圆柱，顶边是浅弧
arc = {10: (12, 40), 11: (10, 41), 12: (8, 42), 13: (6, 43),
       14: (4, 44), 15: (3, 44), 16: (2, 45), 17: (2, 45), 18: (2, 45)}
for y, (l, r) in arc.items():
    rect(l, y, r, y, "R")
rect(2, 19, 45, 44, "R")

# 2) 机身下半：黑箱（左侧面板 + 底座）
rect(2, 44, 45, 58, "B")
rect(2, 52, 45, 58, "D")

# 3) 冷却盘：右前伸出的圆盘（椭圆口 + 短圆筒）
for y in range(42, 50):
    for x in range(29, 48):
        d = ((x - 39) / 1.6) ** 2 + ((y - 45) / 1.0) ** 2
        if d <= 1.0:
            put(x, y, "L")
        elif d <= 1.45:
            put(x, y, "w")
rect(31, 49, 46, 57, "L")
rect(31, 49, 32, 57, "w")
rect(45, 49, 46, 57, "D")

# 4) 料斗：右上，漏斗压住滚筒右端
rect(31, 2, 44, 3, "w")
for y, (l, r) in [(4, (31, 44)), (5, (32, 43)), (6, (33, 43)),
                  (7, (34, 42)), (8, (34, 42)), (9, (35, 41)), (10, (35, 41))]:
    rect(l, y, r, y, "L")
    put(l, y, "w")
    put(r, y, "D")
rect(35, 11, 41, 13, "K")

# 5) 左侧控制面板
rect(3, 20, 12, 52, "K")
rect(4, 21, 11, 51, "d")

# 6) 描边
out = [row[:] for row in g]
for y in range(H):
    for x in range(W):
        if g[y][x] != ".":
            continue
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx, ny = x+dx, y+dy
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
img.save(os.path.join(ROOT, "art", "cc_roaster_blockout.png"))
img.resize((W*8, H*8), 0).save(os.path.join(ROOT, "art", "cc_roaster_blockout_x8.png"))
centres = [(8,8),(24,8),(40,8),(8,24),(24,24),(40,24),(8,40),(24,40),(40,40),(8,56),(24,56),(40,56)]
print("centres", sum(1 for x,y in centres if img.getpixel((x,y))[3] > 0), "/12")
