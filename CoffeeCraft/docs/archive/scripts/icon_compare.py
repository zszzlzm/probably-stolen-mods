import numpy as np, pathlib, sys
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft")
BG = (208, 202, 178, 255)
def place(img, scale):
    im = img.convert("RGBA").resize((19*scale, 19*scale), Image.NEAREST)
    c = Image.new("RGBA", im.size, BG); c.alpha_composite(im); return c
names = sys.argv[1:] or ["k", "l", "m"]
tiles = [place(Image.open(base / "art" / f"icon_{n}_19.png"), 6) for n in names]
for n in ["icons_chemist", "icons_street_food_vendor", "icons_apprentice"]:
    tiles.append(place(Image.open(base / "refs" / "vanilla" / "scenarios" / (n + ".png")), 6))
gap = 10
W = sum(t.width for t in tiles) + gap * (len(tiles) - 1)
sheet = Image.new("RGBA", (W, tiles[0].height), (255, 255, 255, 255))
x = 0
for t in tiles:
    sheet.alpha_composite(t, (x, 0)); x += t.width + gap
sheet.convert("RGB").save(base / "art" / "icon_compare_x6.png")
for n in names:
    a = np.array(Image.open(base / "art" / f"icon_{n}_19.png").convert("RGBA"))
    print(n, "ink", int((a[:,:,3]>0).sum()))
