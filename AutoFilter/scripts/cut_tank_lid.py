"""Cut the filler cap (lid) off the vanilla water_tank sprite.

    python AutoFilter/scripts/cut_tank_lid.py

Source: FilterPrinter/refs/vanilla/items_tool2__water_tank.png (64x64).
The lid is the dark rounded block on the tank's top face:

    y13   x32..36   #44464c
    y14   x31..37   #44464c
    y15   x31..37   #44464c
    y16   x31..37   edges #292234, middle #44464c
    y17   x32..36   #292234   (front edge / contact shadow)

So it is 7x5 at x31..37 / y13..17.  Everything around it is the tank's top
face (#5f6868 / #a8aea5 / #79746e) and is dropped.
"""
import pathlib
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "FilterPrinter" / "refs" / "vanilla" / "items_tool2__water_tank.png"
OUT = ROOT / "refs" / "icon" / "tank_lid_7x5.png"

LID = {(0x44, 0x46, 0x4c), (0x29, 0x22, 0x34)}
X0, X1, Y0, Y1 = 31, 38, 13, 18


def main():
    src = np.array(Image.open(SRC).convert("RGBA"))
    crop = src[Y0:Y1, X0:X1].copy()
    keep = np.zeros(crop.shape[:2], bool)
    for y in range(crop.shape[0]):
        for x in range(crop.shape[1]):
            px = crop[y, x]
            if px[3] == 0:
                continue
            keep[y, x] = (int(px[0]), int(px[1]), int(px[2])) in LID
    out = crop.copy()
    out[~keep] = (0, 0, 0, 0)
    Image.fromarray(out, "RGBA").save(OUT)
    print(f"{OUT.name}: {out.shape[1]}x{out.shape[0]}  kept {int(keep.sum())} px")
    for y in range(crop.shape[0]):
        print("  " + "".join("#" if keep[y, x] else "." for x in range(crop.shape[1])))
    print("  colours", sorted({"#%02x%02x%02x" % tuple(int(v) for v in c[:3])
                               for c in crop[keep]}))


if __name__ == "__main__":
    main()
