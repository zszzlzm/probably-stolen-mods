# -*- coding: utf-8 -*-
import pathlib
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parents[1]
im = Image.open(HERE / "refs/roaster/official/official_04.png").convert("RGB")
c = im.crop((140, 600, 400, 800)).resize((520, 400), Image.LANCZOS)
c.save(HERE / "art/ref_panel_off.png")
print(c.size)
