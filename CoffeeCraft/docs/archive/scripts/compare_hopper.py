# -*- coding: utf-8 -*-
"""把参考图的漏斗裁出来，缩到和像素图同样的宽度，上下并排对照。"""
import pathlib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
REF = HERE / "refs/roaster/official/official_04.png"
MINE = HERE / "art/roaster_hopper_x8.png"
OUT = HERE / "art/hopper_compare.png"

ref = Image.open(REF).convert("RGB")
# 官方图里漏斗的框（量过：机器 bbox x144-583 y168-975）
box = (250, 150, 520, 460)
c = ref.crop(box)
scale = 216 / c.width          # 让参考图和 27 格（216 px）同宽
c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)

mine = Image.open(MINE).convert("RGBA")
mine = mine.crop((0, 0, 48 * 8, 22 * 8))
bg = Image.new("RGBA", mine.size, (255, 255, 255, 255))
bg.alpha_composite(mine)

W = max(c.width, bg.width)
out = Image.new("RGB", (W, c.height + bg.height + 12), (255, 255, 255))
out.paste(c, (0, 0))
out.paste(bg.convert("RGB"), (0, c.height + 12))
out.save(OUT)
print("ok", OUT, out.size, "ref scaled", c.size)
