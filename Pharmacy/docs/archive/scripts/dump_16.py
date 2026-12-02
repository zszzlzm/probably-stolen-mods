import pathlib
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
for f in ("refs/dream_dust.png", "mod/Textures/Items/calm_agent.png"):
    im = Image.open(base / f).convert("RGBA")
    a = im.load()
    cols = {}
    order = []
    for y in range(16):
        for x in range(16):
            px = a[x, y]
            if px[3] == 0:
                key = (0, 0, 0, 0)
            else:
                key = px
            if key not in cols:
                cols[key] = chr(ord("0") + len(order)) if len(order) < 10 else chr(ord("A") + len(order) - 10)
                order.append(key)
    print(f)
    for y in range(16):
        row = ""
        for x in range(16):
            px = a[x, y]
            key = (0,0,0,0) if px[3] == 0 else px
            row += cols[key]
        print("  " + row)
    for i, k in enumerate(order):
        print("   ", chr(ord("0") + i) if i < 10 else chr(ord("A") + i - 10), k)
    print()
