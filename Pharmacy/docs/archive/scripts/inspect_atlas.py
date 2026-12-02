import pathlib
import numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
for f in ("refs/tex_items_medical.png", "refs/sheet.png"):
    im = Image.open(base / f).convert("RGBA")
    a = np.array(im)
    m = a[:, :, 3] > 0
    print(f, im.size, "opaque", int(m.sum()))
    ys, xs = np.nonzero(m)
    if len(ys):
        print("  bbox", xs.min(), xs.max(), ys.min(), ys.max())
