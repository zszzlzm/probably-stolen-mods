import pathlib
import numpy as np
from PIL import Image
src = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "tmp" / "ras" / "items_aquaculture__ras.png"
a = np.array(Image.open(src).convert("RGBA")).astype(int)
BOX = {(0x6b,0x52,0x69), (0x5a,0x3d,0x4c), (0x77,0x70,0x81), (0x80,0x92,0x9b), (0x4a,0x2f,0x38)}
BLUE = {(0x27,0x34,0x56), (0x35,0x52,0x71), (0x3e,0x69,0x79)}
X0, X1 = 28, 64
for y in range(30, 48):
    row = ""
    for x in range(X0, X1):
        px = a[y, x]
        if px[3] == 0:
            row += "."
            continue
        k = (px[0], px[1], px[2])
        row += "#" if k in BOX else ("B" if k in BLUE else "x")
    print(f"{y:2d} {row}")
print("   " + "".join(str(x % 10) for x in range(X0, X1)))
