import pathlib
import numpy as np
from PIL import Image
src = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "tmp" / "ras" / "items_aquaculture__ras.png"
a = np.array(Image.open(src).convert("RGBA")).astype(int)
BOX = {(0x6b,0x52,0x69), (0x5a,0x3d,0x4c), (0x77,0x70,0x81), (0x80,0x92,0x9b), (0x4a,0x2f,0x38)}
for y in range(28, 48):
    xs = [x for x in range(28, 62) if (a[y,x,0],a[y,x,1],a[y,x,2]) in BOX and a[y,x,3] == 255]
    if xs:
        print(f"y{y:2d}  x{min(xs):2d}..{max(xs):2d}  n={len(xs):2d}  gaps={ (max(xs)-min(xs)+1) - len(xs) }")
    else:
        print(f"y{y:2d}  -")
