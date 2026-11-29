# -*- coding: utf-8 -*-
"""漏斗单件预览：12 倍，灰底，附带参考图。"""
import pathlib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
im = Image.open(HERE / "art/roaster_hopper.png").convert("RGBA")
crop = im.crop((0, 0, 48, 20))
bg = Image.new("RGBA", crop.size, (238, 238, 238, 255))
bg.alpha_composite(crop)
big = bg.resize((48 * 12, 20 * 12), Image.NEAREST).convert("RGB")
big.save(HERE / "art/hopper_preview.png")
print(big.size)
