# -*- coding: utf-8 -*-
"""从参考图里裁一块出来放大看（按机器外接框的比例切）。"""
import pathlib
import sys

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]


def machine_box(im):
    W, H = im.size
    p = im.convert("RGB").load()
    x0, y0, x1, y1 = W, H, 0, 0
    for y in range(H):
        for x in range(W):
            r, g, b = p[x, y]
            if not (r > 242 and g > 242 and b > 242):
                x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
    return x0, y0, x1, y1


def crop(src, out, fy0, fy1, scale):
    im = Image.open(src).convert("RGB")
    x0, y0, x1, y1 = machine_box(im)
    h = y1 - y0 + 1
    box = (x0 - 10, int(y0 + fy0 * h) - 5, x1 + 10, int(y0 + fy1 * h) + 5)
    c = im.crop(box)
    c = c.resize((c.width * scale, c.height * scale), Image.NEAREST)
    c.save(out)
    print(out, box, c.size)


crop(HERE / "refs/gen/r20_redesign_s1601.png", HERE / "art/ref_hopper_r20.png", 0.0, 0.26, 3)
crop(HERE / "refs/roaster/official/official_04.png", HERE / "art/ref_hopper_off.png", 0.0, 0.26, 3)
