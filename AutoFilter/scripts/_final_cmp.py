import pathlib
from PIL import Image, ImageDraw, ImageFont
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter"
new = Image.open(base / "mod" / "Textures" / "Items" / "af_filter.png").convert("RGBA")
old = Image.open(base / "backups" / "af_filter-pre-compose-20261210.png").convert("RGBA")
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
except Exception:
    f = None
def strip(img, label):
    tiles = []
    for s in (1, 2, 4, 8):
        im = img.resize((img.width * s, img.height * s), Image.NEAREST)
        c = Image.new("RGBA", (im.width + 8, im.height + 22), (210, 205, 190, 255))
        c.alpha_composite(im, (4, 18))
        ImageDraw.Draw(c).text((2, 3), f"{label} x{s}", fill=(20, 20, 20), font=f)
        tiles.append(c)
    return tiles
rows = [strip(old, "旧 af_filter"), strip(new, "新 a 版")]
W = max(sum(t.width for t in r) + 12 for r in rows)
H = sum(max(t.height for t in r) for r in rows) + 16
sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255))
y = 0
for r in rows:
    x = 0
    for t in r:
        sheet.alpha_composite(t, (x, y)); x += t.width + 4
    y += max(t.height for t in r) + 16
sheet.convert("RGB").save(base / "refs" / "icon" / "_final_cmp.png")
print(sheet.size)
