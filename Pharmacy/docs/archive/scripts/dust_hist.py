import pathlib
from collections import Counter
import numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
a = np.array(Image.open(base / "refs" / "dream_dust.png").convert("RGBA"))
names = {
    (41, 34, 52): "ink",
    (168, 174, 165): "grey",
    (213, 210, 184): "cream",
    (121, 116, 110): "midgrey",
    (57, 46, 60): "verydark",
    (68, 70, 76): "darkblue",
    (95, 104, 104): "teal",
    (128, 146, 155): "bluegrey",
    (192, 160, 164): "pink",
}
for y0, y1, label in ((1, 5, "cap 1-5"), (6, 6, "neck 6"), (7, 13, "body 7-13"), (14, 14, "base 14")):
    c = Counter()
    for y in range(y0, y1 + 1):
        for x in range(16):
            px = tuple(int(v) for v in a[y, x])
            if px[3] == 0:
                continue
            c[names.get(px[:3], str(px[:3]))] += 1
    print(f"{label:12s}", dict(c))
