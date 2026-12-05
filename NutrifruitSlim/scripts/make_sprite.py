# -*- coding: utf-8 -*-
"""Rebuild `mod/Textures/Items/nf_huge.png` from the vanilla nutrifruit art.

Why not a plain resize: the vanilla Huge sprite is 48x48 (3x3 cells at 16 px/cell).
A 2/3 resize turns its hand-drawn 1px outline into 2px-tall stair steps, which reads as
a jagged "hedgehog" in-game. The vanilla Large sprite (32x32) is already drawn on the
right grid, so we borrow its clean silhouette and paint the Huge art's shading inside it
(normalised coordinates), then stamp a 1px outline in the Huge palette's darkest colour.

The vanilla sprites are not in the repo. Extract them first (needs UnityPy + the game):

    PS_GAME_DATA="F:/SteamLibrary/steamapps/common/Probably Stolen/Probably Stolen_Data" \\
    PS_SPRITE_OUT="NutrifruitSlim/refs/vanilla" \\
    python FilterPrinter/scripts/extract_vanilla_sprites.py nutrifruit

Then:

    python NutrifruitSlim/scripts/make_sprite.py

`refs/` is git-ignored; `mod/Textures/Items/nf_huge.png` is committed.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
REF = ROOT / "refs" / "vanilla"
XL = REF / "items_hydroponic_plant__nutrifruit_xl.png"
L = REF / "items_hydroponic_plant__nutrifruit_l.png"
DST = ROOT / "mod" / "Textures" / "Items" / "nf_huge.png"


def main():
    for p in (XL, L):
        if not p.exists():
            sys.exit("missing %s — see the docstring for how to extract it" % p)

    xl = np.array(Image.open(XL).convert("RGBA"))
    large = np.array(Image.open(L).convert("RGBA"))
    xia = xl[:, :, 3] > 128
    mask = large[:, :, 3] > 128

    ys, xs = np.where(xia)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    palette = sorted({tuple(int(v) for v in xl[y, x]) for y in range(48) for x in range(48) if xia[y, x]})
    outline = min(palette, key=lambda p: sum(p[:3]))

    out = np.zeros((32, 32, 4), np.uint8)
    out[:, :, 3] = 3  # same near-transparent margin as the vanilla sprite (keeps the 2x2 shape)
    for y in range(32):
        for x in range(32):
            if not mask[y, x]:
                continue
            u = (x - 0.5) / 31.0
            v = (y - 0.5) / 31.0
            sx = min(max(int(round(x0 + u * (x1 - x0))), 0), 47)
            sy = min(max(int(round(y0 + v * (y1 - y0))), 0), 47)
            px = xl[sy, sx]
            if px[3] <= 128:
                near = [
                    xl[yy, xx]
                    for yy in range(max(0, sy - 2), min(48, sy + 3))
                    for xx in range(max(0, sx - 2), min(48, sx + 3))
                    if xia[yy, xx]
                ]
                if not near:
                    continue
                px = near[0]
            rim = (
                y == 0 or y == 31 or x == 0 or x == 31
                or not mask[y - 1, x] or not mask[y + 1, x] or not mask[y, x - 1] or not mask[y, x + 1]
            )
            out[y, x] = outline if rim else px

    Image.fromarray(out, "RGBA").save(DST, optimize=True)
    print("wrote", DST, "32x32,", DST.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
