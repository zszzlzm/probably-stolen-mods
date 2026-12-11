import pathlib
import numpy as np
from PIL import Image
ICON = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "refs" / "icon"
a = np.array(Image.open(ICON / "tank_left_24x48.png").convert("RGBA")).astype(int)
cols, order = {}, []
def key(px):
    return (0,0,0,0) if px[3] == 0 else tuple(int(v) for v in px)
for y in range(0, 20):
    for x in range(0, 24):
        k = key(a[y,x])
        if k not in cols:
            cols[k] = len(order); order.append(k)
for y in range(0, 22):
    print(f"{y:2d} " + "".join("." if order[cols[key(a[y,x])]][3] == 0 else "0123456789ABCDEF"[cols[key(a[y,x])]] for x in range(24)))
print("   " + "".join(str(x%10) for x in range(24)))
for i,k in enumerate(order):
    print("  ", "0123456789ABCDEF"[i], "#%02x%02x%02x" % k[:3])
