# -*- coding: utf-8 -*-
"""审图：同一张 PNG 的 2x/4x/8x/16x + 实物裁片，底部对齐。

    python scripts\review.py grinder_lid+bellows3+collar+dial.png 40 15 290 400
"""
import sys, pathlib
from PIL import Image

ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
BG = (0x8C, 0x88, 0x80, 255)


def main():
    name = sys.argv[1]
    box = tuple(int(v) for v in sys.argv[2:6]) if len(sys.argv) >= 6 else (40, 15, 290, 1150)
    p = pathlib.Path(name)
    im = Image.open(p if p.is_absolute() else (ART / name)).convert("RGBA")
    b = im.split()[3].getbbox()
    crop = im.crop(b) if b else im
    tiles = [crop.resize((crop.width * s, crop.height * s), Image.NEAREST) for s in (2, 4, 8)]
    ref = Image.open(ART / "ref_grinder_user.png").convert("RGB").crop(box)
    ref = ref.resize((int(ref.width * (crop.height * 8) / ref.height), crop.height * 8), Image.LANCZOS)
    tiles.append(ref)
    pad = 12
    h = max(t.height for t in tiles)
    W = sum(t.width for t in tiles) + pad * (len(tiles) + 1)
    canvas = Image.new("RGBA", (W, h + pad), BG)
    x = pad
    for t in tiles:
        canvas.alpha_composite(t.convert("RGBA"), (x, h - t.height))
        x += t.width + pad
    out = ART / "review.png"
    canvas.save(out)
    print(out, canvas.size)


main()
