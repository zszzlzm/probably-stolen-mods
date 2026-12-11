import pathlib
from PIL import Image, ImageDraw, ImageFont
ICON = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "refs" / "icon"
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 13)
except Exception:
    f = None
lid = Image.open(ICON / "tank_lid_7x5.png").convert("RGBA")
tank = Image.open(ICON / "tank_left_24x48.png").convert("RGBA")
tiles = []
for dx, dy in ((9, 10), (9, 11), (8, 10), (8, 11)):
    t = tank.copy()
    t.alpha_composite(lid, (dx, dy))
    big = t.crop((0, 0, 24, 24)).resize((24 * 14, 24 * 14), Image.NEAREST)
    c = Image.new("RGBA", (big.width + 12, big.height + 22), (210, 205, 190, 255))
    c.alpha_composite(big, (6, 18))
    ImageDraw.Draw(c).text((4, 2), f"lid ({dx},{dy})", fill=(20, 20, 20), font=f)
    tiles.append(c)
W = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
H = max(t.height for t in tiles)
sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255))
x = 0
for t in tiles:
    sheet.alpha_composite(t, (x, 0)); x += t.width + 8
sheet.convert("RGB").save(ICON / "_lid_try.png")
print(sheet.size)
