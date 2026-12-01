# -*- coding: utf-8 -*-
"""把官网整机图完整套进 3:4 画布（补白边，不裁切），作为编辑路线的参考图。

上一版是直接 crop 中间一块，料斗顶/底座/左面板都被切掉，模型等于看着半台机器改图。
这一版：整图等比缩放后居中，四周补白。
"""
import os
from PIL import Image

ROOT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
SRC = os.path.join(ROOT, "refs", "roaster", "official", "official_01.jpg")
OUT = os.path.join(ROOT, "refs", "roaster", "ref_r15_full_768x1024.png")

W, H = 768, 1024
im = Image.open(SRC).convert("RGB")
scale = min(W / im.width, H / im.height)
new = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
canvas = Image.new("RGB", (W, H), (255, 255, 255))
canvas.paste(new, ((W - new.width) // 2, (H - new.height) // 2))
canvas.save(OUT)

# 自检：四个角必须是白的（说明是补边不是裁切），机器完整
px = canvas.load()
corners = [px[0, 0], px[W - 1, 0], px[0, H - 1], px[W - 1, H - 1]]
assert all(c == (255, 255, 255) for c in corners), corners
print("ok", OUT, canvas.size, "scaled", new.size)
