# -*- coding: utf-8 -*-
"""Build cc_coffee.png (16x32) from the vanilla watering-pouch sprite.

Base : refs/vanilla/bases/water_ration_small.png
       (Items/items_food / water_ration_small, FoodItemDirectory.cs:546)
Bean : one bean lifted from refs/vanilla/coffee_bean.png, outline removed.

The matrix is the top-left bean as drawn in coffee_bean.png
(crop x3..x8, y1..y7), with these edits (approved by the user):
  * the black outline (#292234) is gone -- it read as a heavy rim on the
    cream label; the crease stays, recoloured to 'p' = #392e3c;
  * the bottom-right pixel is dropped as well.

    python scripts\\make_coffee_item.py [--tone light]
"""
import argparse
import pathlib

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
BASE = HERE / "refs" / "vanilla" / "bases" / "water_ration_small.png"
OUT = HERE / "mod" / "Textures" / "Items" / "cc_coffee.png"

CREAM = (0xD6, 0xD2, 0xB7, 255)     # label cream, straight from the pouch
CC_LIGHT = (0x8A, 0x5A, 0x3B, 255)  # Appendix A: cc_light
TEAL = {(0x2F, 0x75, 0x6F), (0x67, 0xAA, 0xA5)}

BEAN = [
    "......",
    "..dd..",
    ".mmpd.",
    "dmphd.",
    "dphmd.",
    "dmmd..",   # bottom-right pixel dropped
    "......",
]
# 奶白标签面是 x2..x14 / y5..y21（中心 8.5, 13.5），原版水滴在它正中、四面各留 4 px。
# 豆子内容 5×5（矩阵第 1–5 行、第 0–4 列），左上角落在 (6, 9)。
# 比正中间再上提 1 px：原版水滴高 9 px、豆子只有 5 px，对齐中心时下沿留白显得空（2026-12-01 玩家定）。
BEAN_AT = (6, 9)
BEAN_TARGET_OFFSET = (0.0, -1.0)   # 相对标签面中心的**期望**偏移

TONES = {
    # vanilla coffee_bean.png body palette, outline-free
    "vanilla": {"d": (0x64, 0x34, 0x3B), "m": (0x7D, 0x4F, 0x4A),
                "h": (0xA9, 0x68, 0x47), "p": (0x39, 0x2E, 0x3C)},
    # Appendix A coffee browns
    "light":   {"d": (0x8A, 0x5A, 0x3B), "m": (0xB5, 0x71, 0x3A),
                "h": (0xD0, 0x8A, 0x4D), "p": (0x6B, 0x46, 0x32)},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tone", choices=sorted(TONES), default="vanilla")
    args = ap.parse_args()
    pal = TONES[args.tone]

    pouch = Image.open(BASE).convert("RGBA")
    px = pouch.load()
    for y in range(pouch.height):
        for x in range(pouch.width):
            r, g, b, a = px[x, y]
            if (r, g, b) not in TEAL:
                continue
            px[x, y] = CREAM if y <= 15 else CC_LIGHT

    bx, by = BEAN_AT
    for j, row in enumerate(BEAN):
        for i, ch in enumerate(row):
            if ch == ".":
                continue
            px[bx + i, by + j] = pal[ch] + (255,)

    pouch.save(OUT)
    print("wrote", OUT, pouch.size, "tone:", args.tone)
    print("teal pixels left:",
          sum(1 for y in range(pouch.height) for x in range(pouch.width) if px[x, y][:3] in TEAL))
    print("cells:", pouch.width // 16, "x", pouch.height // 16)

    # 自检：豆子必须落在奶白标签面的正中（原版水滴就在那儿，四面各留 4 px）
    cream = [(x, y) for y in range(pouch.height) for x in range(pouch.width)
             if px[x, y][:3] == CREAM[:3]]
    xs = [p[0] for p in cream]
    ys = [p[1] for p in cream]
    cx, cy = (min(xs) + max(xs) + 1) / 2.0, (min(ys) + max(ys) + 1) / 2.0
    cols = [i for row in BEAN for i, ch in enumerate(row) if ch != '.']
    rows = [j for j, row in enumerate(BEAN) if any(ch != '.' for ch in row)]
    bx = BEAN_AT[0] + min(cols)
    by = BEAN_AT[1] + min(rows)
    bw = max(cols) - min(cols) + 1
    bh = max(rows) - min(rows) + 1
    dcx = (bx + bw / 2.0) - cx
    dcy = (by + bh / 2.0) - cy
    print("label centre (%.1f, %.1f) / bean %.1fx%.1f at (%d, %d) centre (%.1f, %.1f) offset (%+.1f, %+.1f)"
          % (cx, cy, bw, bh, bx, by, bx + bw / 2.0, by + bh / 2.0, dcx, dcy))
    want = BEAN_TARGET_OFFSET
    if abs(dcx - want[0]) > 0.5 or abs(dcy - want[1]) > 0.5:
        print("  ^ 豆子不在预期位置（应为标签中心 + (%.1f, %.1f)）" % want)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
