# -*- coding: utf-8 -*-
"""把某一部件的 8/14/28 倍渲染和实物照片对应裁片并排，方便一眼比对。"""
import sys, pathlib
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
ART = HERE / "art"

def compose(part, ref_box, scale=24, out=None, crop_ref_h=None):
    ren = Image.open(ART / ("grinder_%s.png" % part)).convert("RGBA")
    ref = Image.open(ART / "ref_grinder_user.png").convert("RGB").crop(ref_box)
    big = ren.resize((ren.width * scale, ren.height * scale), Image.NEAREST)
    # 只留部件本身的范围（去掉大片透明）
    bbox = ren.split()[3].getbbox()
    if bbox:
        bx = [v * scale for v in bbox]
        big = big.crop(bx)
    h = max(big.height, ref.height)
    pad = 16
    W = big.width + pad + ref.width
    canvas = Image.new("RGBA", (W, h), (0x8C, 0x88, 0x80, 255))
    canvas.alpha_composite(big, (0, 0))
    canvas.paste(ref, (big.width + pad, 0))
    p = ART / (out or ("cmp_%s.png" % part))
    canvas.save(p)
    print(p, canvas.size)

if __name__ == "__main__":
    part = sys.argv[1]
    scale = int(sys.argv[2]) if len(sys.argv) > 2 else 24
    boxes = {
        "lid": (45, 18, 285, 135),
        "bellows": (40, 100, 290, 380),
        "body": (0, 350, 340, 1000),
        "chute": (75, 420, 210, 640),
        "cup": (0, 600, 275, 1000),
        "base": (0, 900, 320, 1100),
    }
    compose(part, boxes[part], scale)
