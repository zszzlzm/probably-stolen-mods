import pathlib, sys
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft")
BG = (208, 202, 178, 255)
VAN = base / "refs" / "vanilla" / "scenarios"
def place(img, scale):
    im = img.convert("RGBA").resize((19*scale, 19*scale), Image.NEAREST)
    c = Image.new("RGBA", im.size, BG); c.alpha_composite(im); return c
name = sys.argv[1]
mine = Image.open(base / "art" / f"icon_{name}_19.png")
v8 = [place(mine, 8)] + [place(Image.open(VAN / f"{n}.png"), 8) for n in ("icons_chemist", "icons_gunsmith")]
v2 = [place(mine, 2)] + [place(Image.open(VAN / f"{n}.png"), 2) for n in ("icons_chemist", "icons_gunsmith")]
def row(tiles):
    gap = 8
    w = sum(t.width for t in tiles) + gap * (len(tiles) - 1)
    s = Image.new("RGBA", (w, tiles[0].height), (255,255,255,255))
    x = 0
    for t in tiles:
        s.alpha_composite(t, (x, 0)); x += t.width + gap
    return s
r1, r2 = row(v8), row(v2)
sheet = Image.new("RGBA", (max(r1.width, r2.width), r1.height + 14 + r2.height), (255,255,255,255))
sheet.alpha_composite(r1, (0, 0))
sheet.alpha_composite(r2, (0, r1.height + 14))
sheet.convert("RGB").save(base / "art" / "icon_sizes.png")
print("ok", sheet.size)
