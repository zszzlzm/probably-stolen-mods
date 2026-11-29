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
BEAN_AT = (5, 9)   # clean cream in the label window is x3..x11, y8..y16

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


if __name__ == "__main__":
    main()
