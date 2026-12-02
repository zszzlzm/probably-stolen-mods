import pathlib, numpy as np
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "refs" / "vanilla" / "scenarios"
for name in ("icons_street_food_vendor", "icons_rancher", "icons_junker"):
    a = np.array(Image.open(base / (name + ".png")).convert("RGBA"))
    print(name)
    for y in range(19):
        print("  " + "".join("#" if a[y,x,3] else "." for x in range(19)))
    print()
