# -*- coding: utf-8 -*-
"""单个部件审图：左边 1x/4x/12x 三档放大（同一张图，按真实像素看），右边是实物裁片。

    python scripts\part_view.py lid
"""
import sys, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
ART = HERE / "art"

REF_BOX = {
    "lid":     (45, 18, 285, 140),
    "bellows": (40, 100, 290, 400),
    "lid+bellows": (40, 15, 290, 400),
    "body":    (0, 380, 340, 1010),
    "chute":   (75, 420, 215, 640),
    "cup":     (0, 600, 280, 1010),
    "base":    (0, 940, 320, 1120),
}
BG = (0x8C, 0x88, 0x80, 255)


def bbox_of(im):
    return im.split()[3].getbbox()


def part_view(part, scales=(2, 4, 8, 16), pad=12, ref_h=None):
    ren = Image.open(ART / ("grinder_%s.png" % part)).convert("RGBA")
    box = bbox_of(ren) or (0, 0, ren.width, ren.height)
    crop = ren.crop(box)

    tiles = []
    for s in scales:
        tiles.append(crop.resize((crop.width * s, crop.height * s), Image.NEAREST))

    ref = Image.open(ART / "ref_grinder_user.png").convert("RGB").crop(REF_BOX[part])
    ref_h = ref_h or crop.height * max(scales)
    k = ref_h / ref.height
    ref = ref.resize((int(ref.width * k), int(ref.height * k)), Image.LANCZOS)

    h = max([t.height for t in tiles] + [ref.height])
    W = sum(t.width for t in tiles) + pad * (len(tiles) + 1) + ref.width
    canvas = Image.new("RGBA", (W, h), BG)
    x = pad
    for t in tiles:
        canvas.alpha_composite(t, (x, h - t.height))
        x += t.width + pad
    canvas.paste(ref, (x, 0))
    p = ART / ("view_%s.png" % part)
    canvas.save(p)
    print(p, canvas.size, "crop=%s" % (box,))


if __name__ == "__main__":
    part_view(sys.argv[1])
