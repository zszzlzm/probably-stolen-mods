"""验收 recolor_dream_dust.py 的产物：改了多少像素、改的是哪两色。

期望：15 px，bbox y8–12，旧色 {奶油 #D5D2B8, 粉 #C0A0A4}，新色 {#87CBC2, #5A8082}。
出处见 scripts/README.md。
"""
import pathlib
import numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
a = np.array(Image.open(base / "refs" / "dream_dust.png").convert("RGBA"))
b = np.array(Image.open(base / "mod" / "Textures" / "Items" / "calm_agent.png").convert("RGBA"))
d = np.any(a != b, axis=2)
ys, xs = np.nonzero(d)
print("changed px", len(ys), "bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
print("old colours there:", sorted({tuple(int(v) for v in a[y, x, :3]) for y, x in zip(ys, xs)}))
print("new colours there:", sorted({tuple(int(v) for v in b[y, x, :3]) for y, x in zip(ys, xs)}))
