import pathlib
from PIL import Image, ImageDraw, ImageFont
ICON = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "refs" / "icon"
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
except Exception:
    f = None
tiles = []
for name, label in (("a", "a  两套框（x24）"), ("b", "b  共用中框（x22）")):
    im = Image.open(ICON / f"af_compose_{name}_48x48.png").convert("RGBA")
    big = im.resize((48 * 8, 48 * 8), Image.NEAREST)
    c = Image.new("RGBA", (big.width + 16, big.height + 26), (210, 205, 190, 255))
    c.alpha_composite(big, (8, 22))
    ImageDraw.Draw(c).text((8, 4), label, fill=(20, 20, 20), font=f)
    tiles.append(c)
W = sum(t.width for t in tiles) + 10
sheet = Image.new("RGBA", (W, tiles[0].height), (255, 255, 255, 255))
x = 0
for t in tiles:
    sheet.alpha_composite(t, (x, 0)); x += t.width + 10
sheet.convert("RGB").save(ICON / "_ab.png")
print(sheet.size)
