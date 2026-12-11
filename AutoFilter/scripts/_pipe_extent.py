import pathlib
import numpy as np
from PIL import Image
src = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "tmp" / "ras" / "items_aquaculture__ras.png"
a = np.array(Image.open(src).convert("RGBA")).astype(int)
BLUE = {(0x27,0x34,0x56), (0x35,0x52,0x71), (0x3e,0x69,0x79)}
for y in range(0, 34):
    xs = [x for x in range(28, 64) if a[y,x,3] and (a[y,x,0],a[y,x,1],a[y,x,2]) in BLUE]
    if xs:
        print(f"y{y:2d} blue x{min(xs):2d}..{max(xs):2d}  {xs}")
