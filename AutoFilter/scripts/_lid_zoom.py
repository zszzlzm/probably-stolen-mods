import pathlib
import numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace")
src = base / "FilterPrinter" / "refs" / "vanilla" / "items_tool2__water_tank.png"
a = np.array(Image.open(src).convert("RGBA")).astype(int)
X0, X1, Y0, Y1 = 24, 44, 8, 22
cols, order = {}, []
def key(px):
    return (0,0,0,0) if px[3] == 0 else tuple(int(v) for v in px)
for y in range(Y0, Y1):
    for x in range(X0, X1):
        k = key(a[y,x])
        if k not in cols:
            cols[k] = len(order); order.append(k)
for y in range(Y0, Y1):
    row = ""
    for x in range(X0, X1):
        i = cols[key(a[y,x])]
        row += "."
        row = row[:-1] + ("." if order[i][3] == 0 else "0123456789ABCDEFGHIJKLMNOP"[i])
    print(f"{y:2d} {row}")
print("   " + "".join(str(x%10) for x in range(X0, X1)))
for i,k in enumerate(order):
    print("  ", "0123456789ABCDEFGHIJKLMNOP"[i], "#%02x%02x%02x" % k[:3], k[3])
