# -*- coding: utf-8 -*-
"""从参考图裁滚筒部分。"""
import pathlib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
im = Image.open(HERE / "refs/roaster/official/official_04.png").convert("RGB")
# 机器 bbox x144-583 y168-975
box = (150, 300, 580, 800)
c = im.crop(box)
c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
c.save(HERE / "art/ref_drum_off.png")
print(c.size)
