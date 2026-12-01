# -*- coding: utf-8 -*-
import pathlib
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parents[1]
im = Image.open(r"C:\Users\zszzl\.dsh\attachments\v1\objects\47\47f528ba2b060977754d99c3a1a25035f747e96ed9228bcfe679bf19dbf7b730").convert("RGB")
im.save(HERE / "art/ref_user_v24.png")
c = im.crop((140, 420, 520, 620))
c = c.resize((c.width * 2, c.height * 2), Image.NEAREST)
c.save(HERE / "art/ref_tray_user.png")
print(im.size, c.size)
