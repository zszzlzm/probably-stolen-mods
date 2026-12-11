import pathlib, sys
from PIL import Image, ImageDraw
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "refs" / "icon"
names = sys.argv[1].split(",")
s = int(sys.argv[2]) if len(sys.argv) > 2 else 4
tiles = []
for n in names:
    im = Image.open(base / n).convert("RGBA")
    big = im.resize((im.width * s, im.height * s), Image.NEAREST)
    c = Image.new("RGBA", (big.width + 12, big.height + 20), (210, 205, 190, 255))
    c.alpha_composite(big, (6, 16))
    ImageDraw.Draw(c).text((4, 2), n.replace(".png", ""), fill=(0, 0, 0))
    tiles.append(c)
W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
H = max(t.height for t in tiles)
sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255))
x = 0
for t in tiles:
    sheet.alpha_composite(t, (x, 0)); x += t.width + 8
sheet.convert("RGB").save(base / "_sheet.png")
print(sheet.size)
