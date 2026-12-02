import pathlib
from PIL import Image, ImageDraw
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft")
VAN = base / "refs" / "vanilla" / "scenarios"
SLOT = (44, 38, 48, 255)
names = ["icons_chemist", "icons_gunsmith"]
def tile(path, scale=2, bg=(255,255,255,255)):
    im = Image.open(path).convert("RGBA").resize((19*scale, 19*scale), Image.NEAREST)
    c = Image.new("RGBA", (im.width+20, im.height+20), bg)
    c.alpha_composite(im, (10, 10))
    return c
row = [tile(base/"mod"/"Textures"/"Items"/"cc_icon_barista.png")]
row += [tile(VAN/f"{n}.png") for n in ("icons_chemist", "icons_gunsmith", "icons_street_food_vendor")]
gap = 6
W = sum(t.width for t in row) + gap*(len(row)-1)
sheet = Image.new("RGBA", (W, row[0].height), SLOT)
x = 0
for t in row:
    sheet.alpha_composite(t, (x, 0)); x += t.width + gap
sheet.convert("RGB").save(base/"art"/"icon_ingame_mock.png")
print(sheet.size)
