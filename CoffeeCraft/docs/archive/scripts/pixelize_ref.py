# -*- coding: utf-8 -*-
"""把一张平涂渲染缩成 48x64 像素底稿（v2）：自动找框 → NEAREST 取样保硬边 → 压到图内色板 → 描边。

    python scripts/pixelize_ref.py refs/gen/r18_chunky_s1801.png art/cc_roaster_c1.png --colors 10
"""
import argparse
import pathlib
import sys
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
OUTLINE = (0x24, 0x1C, 0x18)
COLS, ROWS = 48, 64
WHITE = 246


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--colors", type=int, default=10)
    ap.add_argument("--top", type=int, default=1)
    ap.add_argument("--bottom", type=int, default=1)
    ap.add_argument("--side", type=int, default=1)
    a = ap.parse_args()

    im = Image.open(a.src).convert("RGB")
    W, H = im.size
    px = im.load()
    x0, y0, x1, y1 = W, H, 0, 0
    for y in range(H):
        for x in range(W):
            r, g, b = px[x, y]
            if not (r > 242 and g > 242 and b > 242):
                x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    crop = im.crop((x0, y0, x1 + 1, y1 + 1))

    # 色板只从机器身上取（不含白底），否则白会吃掉一半色位
    pal_im = crop.quantize(colors=a.colors, method=Image.MEDIANCUT).convert("RGB")
    pal = sorted({pal_im.getpixel((x, y)) for y in range(pal_im.height) for x in range(pal_im.width)})
    pal = [c for c in pal if not (c[0] > 240 and c[1] > 240 and c[2] > 240)]

    def near(c):
        best, bd = None, 1e9
        for p in pal:
            d = (c[0]-p[0])**2 * 0.30 + (c[1]-p[1])**2 * 0.59 + (c[2]-p[2])**2 * 0.11
            if d < bd:
                bd, best = d, p
        return best

    tw = COLS - 2 * a.side
    th = ROWS - a.top - a.bottom
    sc = min(tw / bw, th / bh)
    w, h = max(1, round(bw * sc)), max(1, round(bh * sc))
    small = crop.resize((w, h), Image.NEAREST)   # 硬边，不糊
    sp = small.load()

    canvas = Image.new("RGBA", (COLS, ROWS), (0, 0, 0, 0))
    ox, oy = (COLS - w) // 2, a.top + (th - h) // 2
    for y in range(h):
        for x in range(w):
            c = sp[x, y]
            if min(c) > WHITE - 12 and max(c) - min(c) < 6:
                continue
            canvas.putpixel((ox + x, oy + y), near(c) + (255,))

    out = canvas.copy()
    op = out.load()
    for y in range(ROWS):
        for x in range(COLS):
            if op[x, y][3] > 0:
                continue
            if any(0 <= x + dx < COLS and 0 <= y + dy < ROWS and op[x + dx, y + dy][3] > 0
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                op[x, y] = OUTLINE + (255,)

    p = pathlib.Path(a.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    out.save(p)
    out.resize((COLS * 8, ROWS * 8), Image.NEAREST).save(p.with_name(p.stem + "_x8.png"))

    filled = [(x, y) for y in range(ROWS) for x in range(COLS) if out.getpixel((x, y))[3] > 0]
    cols = len({out.getpixel(t) for t in filled})
    centres = [(8, 8), (24, 8), (40, 8), (8, 24), (24, 24), (40, 24),
               (8, 40), (24, 40), (40, 40), (8, 56), (24, 56), (40, 56)]
    hit = sum(1 for t in centres if out.getpixel(t)[3] > 0)
    print("bbox", (x0, y0, x1, y1), "->", (w, h), "at", (ox, oy),
          "| colours", cols, "| centres", hit, "/12")
    if hit < 12:
        sys.exit(3)


main()
