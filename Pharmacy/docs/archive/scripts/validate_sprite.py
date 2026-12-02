import pathlib
import numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
p = base / "mod" / "Textures" / "Items" / "calm_agent.png"
im = Image.open(p)
a = np.array(im.convert("RGBA"))
print("size", im.size, "mode", im.mode)
print("colours", len({tuple(x) for x in a.reshape(-1, 4).tolist()}))
m = a[:, :, 3] > 0
ys, xs = np.nonzero(m)
print("ink bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max(), "px", int(m.sum()))
print("alpha values", sorted({int(v) for v in a[:, :, 3].ravel()}))
# row lengths of the art
src = (base / "scripts" / "draw_calm_agent.py").read_text(encoding="utf-8")
import re
art = re.search(r"ART = \[([\s\S]*?)\n\]", src).group(1)
rows = re.findall(r'"([^"]*)"', art)
print("art rows", len(rows), "lengths", sorted({len(r) for r in rows}))
