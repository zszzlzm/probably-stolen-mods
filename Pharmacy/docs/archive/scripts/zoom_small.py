import pathlib
from PIL import Image, ImageDraw
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
src = base / "refs" / "vanilla_sprites"
names = ["s066", "s085", "s053", "s013"]
tiles = []
for n in names:
    p = next(src.glob(n + "_*.png"))
    im = Image.open(p).convert("RGBA")
    s = 14
    c = Image.new("RGBA", (im.width * s, im.height * s + 16), (210, 205, 185, 255))
    c.alpha_composite(im.resize((im.width * s, im.height * s), Image.NEAREST), (0, 16))
    ImageDraw.Draw(c).text((2, 2), p.stem[:12], fill=(0, 0, 0))
    tiles.append(c)
W = sum(t.width for t in tiles) + 10 * (len(tiles) - 1)
sheet = Image.new("RGBA", (W, tiles[0].height), (255, 255, 255, 255))
x = 0
for t in tiles:
    sheet.alpha_composite(t, (x, 0)); x += t.width + 10
sheet.convert("RGB").save(base / "refs" / "small_zoom.png")
print(sheet.size)
