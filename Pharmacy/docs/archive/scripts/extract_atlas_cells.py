"""Split the vanilla medical item atlas into individual sprites (16x16 cell grid)."""
import pathlib
import numpy as np
from PIL import Image

base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
src = base / "refs" / "tex_items_medical.png"
out = base / "refs" / "vanilla_bottles"
out.mkdir(parents=True, exist_ok=True)

im = Image.open(src).convert("RGBA")
a = np.array(im)
H, W = a.shape[:2]
cell = 16
found = []
for cy in range(0, H, cell):
    for cx in range(0, W, cell):
        block = a[cy:cy + cell, cx:cx + cell]
        m = block[:, :, 3] > 0
        n = int(m.sum())
        if n == 0:
            continue
        found.append((cx, cy, n, m))

print("non-empty cells:", len(found))
for cx, cy, n, m in found:
    ys, xs = np.nonzero(m)
    print(f"  cell ({cx:3d},{cy:3d}) px {n:3d}  bbox +x{xs.min()}-{xs.max()} +y{ys.min()}-{ys.max()}")
