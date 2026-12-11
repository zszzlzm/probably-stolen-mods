import pathlib
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter"
for p in sorted((base / "refs" / "icon").glob("*.png")):
    im = Image.open(p)
    print(f"{p.name:34s} {im.size} {im.mode}")
for p in (base / "mod" / "Textures" / "Items").glob("*.png"):
    im = Image.open(p)
    print(f"mod/{p.name:30s} {im.size} {im.mode}")
