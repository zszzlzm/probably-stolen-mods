import pathlib
import numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
p = next((base / "refs" / "vanilla_sprites").glob("s066_*.png"))
im = Image.open(p).convert("RGBA")
a = np.array(im)
print(p.stem, im.size)
cols = {}
order = []
for y in range(a.shape[0]):
    for x in range(a.shape[1]):
        px = tuple(a[y, x])
        key = (0, 0, 0, 0) if px[3] == 0 else px
        if key not in cols:
            cols[key] = len(order)
            order.append(key)
for y in range(a.shape[0]):
    row = ""
    for x in range(a.shape[1]):
        px = tuple(a[y, x])
        key = (0, 0, 0, 0) if px[3] == 0 else px
        i = cols[key]
        row += "." if i == len(order) - 1 and key[3] == 0 else "0123456789ABCDEFGHIJ"[i]
    print("  " + row)
for i, k in enumerate(order):
    print("   ", "0123456789ABCDEFGHIJ"[i], k)
