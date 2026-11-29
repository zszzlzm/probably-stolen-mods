# -*- coding: utf-8 -*-
"""拼一张对照图：我的 48x64 / 原版 purifier 48x64 / 模型改版。"""
import pathlib
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parents[1]
mine = Image.open(HERE / "mod/Textures/Items/cc_roaster.png").convert("RGBA")
pur = Image.open(HERE / "refs/vanilla/machines/purifier.png").convert("RGBA")
ref = Image.open(HERE / "refs/gen/r20_redesign_s1601.png").convert("RGB")

S = 6
panel_w = 48 * S + 24
out = Image.new("RGB", (panel_w * 3, 64 * S + 40), (250, 250, 250))
d = ImageDraw.Draw(out)


def paste(im, i, label):
    base = Image.new("RGBA", (48, 64), (255, 255, 255, 255))
    base.alpha_composite(im)
    big = base.resize((48 * S, 64 * S), Image.NEAREST).convert("RGB")
    out.paste(big, (i * panel_w + 12, 20))
    d.text((i * panel_w + 12, 4), label, fill=(0, 0, 0))


paste(mine, 0, "cc_roaster")
paste(pur, 1, "vanilla purifier")
thumb = ref.resize((48 * S, 64 * S), Image.LANCZOS)
out.paste(thumb, (2 * panel_w + 12, 20))
d.text((2 * panel_w + 12, 4), "model redesign r20", fill=(0, 0, 0))
out.save(HERE / "art" / "roaster_compare.png")
print("ok", out.size)
