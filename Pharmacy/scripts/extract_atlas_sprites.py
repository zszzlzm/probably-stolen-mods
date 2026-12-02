"""Cut every sprite out of the vanilla medical item atlas as its own PNG.

按连通块切，**不是**按 16×16 格切——原版瓶子经常跨格（`extract_atlas_cells.py`
试过按格切，已归档）。产出 `refs/vanilla_sprites/s066_*.png` 就是
`refs/dream_dust.png` 的来源，而 `recolor_dream_dust.py` 靠它复现发布贴图，
所以这个脚本留在管线里，别当一次性工具。出处见 scripts/README.md。
"""
import pathlib
import numpy as np
from PIL import Image

base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
src = base / "refs" / "tex_items_medical.png"
out = base / "refs" / "vanilla_sprites"
out.mkdir(parents=True, exist_ok=True)

a = np.array(Image.open(src).convert("RGBA"))
H, W = a.shape[:2]
mask = a[:, :, 3] > 0
seen = np.zeros_like(mask)
comps = []
for y in range(H):
    for x in range(W):
        if mask[y, x] and not seen[y, x]:
            stack = [(y, x)]
            seen[y, x] = True
            cells = []
            while stack:
                cy, cx = stack.pop()
                cells.append((cy, cx))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            ys = [c[0] for c in cells]
            xs = [c[1] for c in cells]
            comps.append((len(cells), min(xs), min(ys), max(xs), max(ys)))
comps = [c for c in comps if c[0] >= 24]
comps.sort(key=lambda c: (c[2] // 16, c[1]))
print("sprites:", len(comps))
for i, (n, x0, y0, x1, y1) in enumerate(comps):
    crop = a[y0:y1 + 1, x0:x1 + 1].copy()
    Image.fromarray(crop, "RGBA").save(out / f"s{i:03d}_{x0}_{y0}_{x1-x0+1}x{y1-y0+1}.png")
    print(f"  s{i:03d} ({x0:3d},{y0:3d}) {x1-x0+1:2d}x{y1-y0+1:2d} px {n}")
