import pathlib
from PIL import Image, ImageDraw, ImageFont
src = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "tmp" / "ras" / "items_aquaculture__ras.png"
im = Image.open(src).convert("RGBA")
print("size", im.size)
S = 12
big = im.resize((im.width * S, im.height * S), Image.NEAREST)
bg = Image.new("RGBA", big.size, (30, 30, 36, 255))
bg.alpha_composite(big)
d = ImageDraw.Draw(bg)
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 11)
except Exception:
    f = None
for x in range(0, im.width + 1, 8):
    d.line([x * S, 0, x * S, bg.height], fill=(70, 70, 80, 255))
    d.text((x * S + 1, 1), str(x), fill=(200, 200, 120), font=f)
for y in range(0, im.height + 1, 8):
    d.line([0, y * S, bg.width, y * S], fill=(70, 70, 80, 255))
    d.text((1, y * S + 1), str(y), fill=(200, 200, 120), font=f)
bg.convert("RGB").save(pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "tmp" / "_ras_grid.png")
print("ok")
