"""From the vanilla RAS sprite, cut the double-cell filter box cleanly.

    python AutoFilter/scripts/cut_ras_box_clean.py

The earlier cut (cut_ras.py -> ras_box.png, 31x14) kept a band of the host
machine around the box: its black outline on the left/right and the grey
cabinet above/below.  This one keeps **only pixels whose colour belongs to
the box itself**, so there is no black frame and no grey frame left over.

Measured on tmp/ras/items_aquaculture__ras.png (64x48):
    box colours   #6b5269 body / #5a3d4c body shadow / #777081 window frame
                  #80929b glass / #4a2f38 dark base
    rows          y33 top edge (x35..57, 1 px bevel on both sides)
                  y34..y44 full 25 px (x34..58)
    everything else at that spot belongs to the host machine and is dropped.
"""
import pathlib
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "tmp" / "ras" / "items_aquaculture__ras.png"
OUT = ROOT / "refs" / "icon" / "ras_box_clean.png"

BOX_COLOURS = {
    (0x6b, 0x52, 0x69),
    (0x5a, 0x3d, 0x4c),
    (0x77, 0x70, 0x81),
    (0x80, 0x92, 0x9b),
    (0x4a, 0x2f, 0x38),
}
# 蓝色管路：右侧立管 + 左侧弯头，都接到箱子侧壁上，保留
PIPE_COLOURS = {
    (0x27, 0x34, 0x56),
    (0x35, 0x52, 0x71),
    (0x3e, 0x69, 0x79),
}
KEEP = BOX_COLOURS | PIPE_COLOURS
X0, X1, Y0, Y1 = 30, 62, 26, 45          # half-open; trimmed to content below


def main():
    src = np.array(Image.open(SRC).convert("RGBA"))
    crop = src[Y0:Y1, X0:X1].copy()
    keep = np.zeros(crop.shape[:2], bool)
    for y in range(crop.shape[0]):
        for x in range(crop.shape[1]):
            px = crop[y, x]
            if px[3] == 0:
                continue
            keep[y, x] = (int(px[0]), int(px[1]), int(px[2])) in KEEP
    ys, xs = np.nonzero(keep)
    crop = crop[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    keep = keep[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    dropped = crop.copy()
    dropped[~keep] = (0, 0, 0, 0)
    Image.fromarray(dropped, "RGBA").save(OUT)

    cols = {tuple(int(v) for v in crop[y, x]) for y in range(crop.shape[0])
            for x in range(crop.shape[1]) if keep[y, x]}
    print(f"{OUT.name}: {dropped.shape[1]}x{dropped.shape[0]}  "
          f"kept {int(keep.sum())} px  dropped {int((~keep).sum())}  colours {len(cols)}")
    for y in range(crop.shape[0]):
        print("  " + "".join("#" if keep[y, x] else "." for x in range(crop.shape[1])))
    for c in sorted(cols):
        print("   #%02x%02x%02x" % c[:3])


if __name__ == "__main__":
    main()