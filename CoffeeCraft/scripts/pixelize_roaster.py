# -*- coding: utf-8 -*-
"""从 s1103 直接缩出 48x64 的底稿：裁剪 → 缩到像素网格 → 压到机器色板 → 补描边。

不是最终稿，是"布局底稿"：先让每个部件落在正确的位置和比例上，再逐块手修。
（SPRITES.md §6.4：48x64 这类尺寸允许"模型定形 + 直接缩 + 压色板"，立绘就是这么做的。）
"""
import os
from PIL import Image

ROOT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
SRC = os.path.join(ROOT, "refs", "gen", "r15_view_s1103.png")
OUT = os.path.join(ROOT, "art", "cc_roaster_base.png")

PAL = [
    (0x00, 0x00, 0x00), (0x29, 0x22, 0x34), (0x36, 0x3F, 0x4A), (0x3F, 0x4A, 0x52),
    (0x5F, 0x68, 0x68), (0x88, 0x94, 0x8A), (0xA8, 0xAE, 0xA5), (0xD5, 0xD2, 0xB8),
    (0x27, 0x56, 0x54), (0x45, 0x91, 0x8B), (0x3D, 0x82, 0x3F), (0xD5, 0xA5, 0x4A),
    (0xC9, 0x7A, 0x33), (0x9F, 0x52, 0x6D), (0x6B, 0x4A, 0x2A), (0x9A, 0x6A, 0x3C),
    (0xC0, 0x8A, 0x52), (0xE8, 0xE4, 0xDA),
]

def near(c):
    best, bd = None, 1e9
    for p in PAL:
        d = (c[0]-p[0])**2 * 0.30 + (c[1]-p[1])**2 * 0.59 + (c[2]-p[2])**2 * 0.11
        if d < bd:
            bd, best = d, p
    return best

im = Image.open(SRC).convert("RGB")
# 机器外接框（量过的）
box = (102, 188, 678, 848)
crop = im.crop(box)
# 放到 48x64 里：留 2px 边，等比缩放
bw, bh = 44, 58
sc = min(bw / crop.width, bh / crop.height)
w, h = round(crop.width * sc), round(crop.height * sc)
small = crop.resize((w, h), Image.LANCZOS)

canvas = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
px = small.load()
ox, oy = (48 - w) // 2, (64 - h) // 2
for y in range(h):
    for x in range(w):
        c = px[x, y]
        if c[0] > 242 and c[1] > 242 and c[2] > 242:
            continue
        q = near(c)
        canvas.putpixel((ox + x, oy + y), q + (255,))

# 补 1px 描边
out = canvas.copy()
op = out.load()
for y in range(64):
    for x in range(48):
        if op[x, y][3] > 0:
            continue
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx, ny = x+dx, y+dy
            if 0 <= nx < 48 and 0 <= ny < 64 and op[nx, ny][3] > 0:
                op[x, y] = (0x29, 0x22, 0x34, 255)
                break

out.save(OUT)
out.resize((48*8, 64*8), 0).save(os.path.join(ROOT, "art", "cc_roaster_base_x8.png"))
cols = len({out.getpixel((x,y)) for y in range(64) for x in range(48) if out.getpixel((x,y))[3] > 0})
centres = [(8,8),(24,8),(40,8),(8,24),(24,24),(40,24),(8,40),(24,40),(40,40),(8,56),(24,56),(40,56)]
print("cols", cols, "centres", sum(1 for x,y in centres if out.getpixel((x,y))[3] > 0), "/12")
