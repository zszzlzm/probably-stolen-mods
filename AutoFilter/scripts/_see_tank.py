import pathlib
from PIL import Image, ImageDraw, ImageFont
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace")
src = base / "FilterPrinter" / "refs" / "vanilla" / "items_tool2__water_tank.png"
im = Image.open(src).convert("RGBA")
print("size", im.size)
S = 14
big = im.resize((im.width * S, im.height * S), Image.NEAREST)
bg = Image.new("RGBA", big.size, (28, 28, 34, 255))
bg.alpha_composite(big)
d = ImageDraw.Draw(bg)
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 11)
except Exception:
    f = None
for x in range(0, im.width + 1, 5):
    d.line([x * S, 0, x * S, bg.height], fill=(60, 60, 70, 255))
    d.text((x * S + 1, 1), str(x), fill=(220, 220, 120), font=f)
for y in range(0, im.height + 1, 5):
    d.line([0, y * S, bg.width, y * S], fill=(60, 60, 70, 255))
    d.text((1, y * S + 1), str(y), fill=(220, 220, 120), font=f)
bg.convert("RGB").save(base / "AutoFilter" / "tmp" / "_water_tank_grid.png")
print("ok")
