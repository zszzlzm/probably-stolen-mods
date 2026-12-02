import pathlib
import numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
dust = np.array(Image.open(base / "refs" / "dream_dust.png").convert("RGBA")).astype(int)
atlas = np.array(Image.open(base / "refs" / "tex_items_medical.png").convert("RGBA")).astype(int)
H, W = atlas.shape[:2]
h, w = dust.shape[:2]
hits = []
for y in range(0, H - h + 1):
    for x in range(0, W - w + 1):
        if np.array_equal(atlas[y:y+h, x:x+w], dust):
            hits.append((x, y))
print("exact 1:1 matches:", hits[:10], "count", len(hits))
# also try 2x
dust2 = np.repeat(np.repeat(dust, 2, axis=0), 2, axis=1)
hits2 = []
for y in range(0, H - h*2 + 1):
    for x in range(0, W - w*2 + 1):
        if np.array_equal(atlas[y:y+h*2, x:x+w*2], dust2):
            hits2.append((x, y))
print("exact 2x matches:", hits2[:10], "count", len(hits2))
