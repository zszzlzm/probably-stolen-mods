# -*- coding: utf-8 -*-
"""把生成的线稿收成手册插图：去白底 → 裁到主体 → 摆进 184x236 → 压成单色墨 + alpha。

    python scripts\fit_manual_art.py --src refs\gen\manual_roaster_s2101.png --name cc_art_roaster

规矩见 MANUAL_ART_BRIEF.md §3.G：主体占画布 70–85%，四周留白，颜色数 <=96（这里压到 1 色，
明暗全靠 alpha，排线看起来还是灰的）。
"""
import argparse
import pathlib

from PIL import Image, ImageOps

HERE = pathlib.Path(__file__).resolve().parents[1]
OUT = HERE / "mod" / "Textures" / "Paper"
INK = (52, 46, 41)

CW, CH = 184, 236
FILL = 0.80          # 主体高度占画布的比例


def ink_alpha(img, white=232, floor=10):
    g = ImageOps.autocontrast(img.convert("L"), cutoff=1)
    a = g.point(lambda v: 0 if v >= white else int((255 - v) * 1.15))
    a = a.point(lambda v: 0 if v < floor else min(255, v))
    return a


def fit(src, name, fill=FILL, ink=INK):
    img = Image.open(src).convert("RGB")
    a = ink_alpha(img)
    bbox = a.getbbox()
    if not bbox:
        raise SystemExit("整张都是白的，没有主体：" + str(src))
    # 留 2% 余量再裁
    pad_x = int((bbox[2] - bbox[0]) * 0.02) + 1
    pad_y = int((bbox[3] - bbox[1]) * 0.02) + 1
    bbox = (max(0, bbox[0] - pad_x), max(0, bbox[1] - pad_y),
            min(a.width, bbox[2] + pad_x), min(a.height, bbox[3] + pad_y))
    layer = Image.new("RGBA", a.size, ink + (0,))
    layer.putalpha(a)
    layer = layer.crop(bbox)

    target_h = int(CH * fill)
    target_w = int(CW * 0.86)
    k = min(target_h / float(layer.height), target_w / float(layer.width))
    layer = layer.resize((max(1, int(layer.width * k)), max(1, int(layer.height * k))), Image.LANCZOS)

    canvas = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    ox = (CW - layer.width) // 2
    oy = int((CH - layer.height) * 0.52)
    canvas.alpha_composite(layer, (ox, oy))
    # 缩放会把 RGB 也混花，统一压回一种墨色——明暗只走 alpha
    cpx = canvas.load()
    for yy in range(CH):
        for xx in range(CW):
            al = cpx[xx, yy][3]
            if al:
                cpx[xx, yy] = ink + (al,)
    canvas.save(OUT / (name + ".png"))
    cover = sum(1 for v in canvas.split()[3].tobytes() if v > 24) / float(CW * CH)
    print("%-18s 主体 %dx%d  覆盖率 %.0f%%" % (name, layer.width, layer.height, cover * 100))


def fit_stamp(src, name, size=144, opaque=0.70):
    """盖章：白底去掉，整张压成一种朱红 + alpha，圆章占画布 ~85%。"""
    img = Image.open(src).convert("RGB")
    a = ink_alpha(img, white=244, floor=8)
    bbox = a.getbbox()
    a = a.crop(bbox)
    layer = Image.new("RGBA", a.size, (0, 0, 0, 0))
    layer.putalpha(a)
    k = (size * 0.88) / float(max(a.size))
    layer = layer.resize((max(1, int(a.width * k)), max(1, int(a.height * k))), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.alpha_composite(layer, ((size - layer.width) // 2, (size - layer.height) // 2))
    px = canvas.load()
    for y in range(size):
        for x in range(size):
            al = px[x, y][3]
            if al:
                px[x, y] = (158, 43, 30, int(al * opaque))
    canvas.save(OUT / (name + ".png"))
    cover = sum(1 for v in canvas.split()[3].tobytes() if v > 24) / float(size * size)
    print("%-18s 覆盖率 %.0f%%" % (name, cover * 100))


ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--fill", type=float, default=FILL)
ap.add_argument("--stamp", action="store_true")
a = ap.parse_args()
if a.stamp:
    fit_stamp(a.src, a.name)
else:
    fit(a.src, a.name, a.fill)
