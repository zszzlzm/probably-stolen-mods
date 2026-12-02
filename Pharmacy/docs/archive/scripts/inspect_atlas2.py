import pathlib
import numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
im = Image.open(base / "refs" / "tex_items_medical.png")
print(im.mode, im.size)
a = np.array(im.convert("RGBA"))
print("corner", a[0,0], a[8,8], a[300,300])
print("alpha uniq", np.unique(a[:,:,3])[:10], "...", len(np.unique(a[:,:,3])))
cell = 16
counts = []
for cy in range(0,512,cell):
    for cx in range(0,512,cell):
        n = int((a[cy:cy+cell, cx:cx+cell, 3] > 0).sum())
        if n: counts.append((n, cx, cy))
counts.sort(reverse=True)
print("cells", len(counts), "top", counts[:5], "min", counts[-5:])
