import pathlib
from PIL import Image, ImageDraw, ImageFont
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter"
im = Image.open(base / "backups" / "af_filter-pre-compose-20261210.png").convert("RGBA")
S = 10
big = im.resize((im.width * S, im.height * S), Image.NEAREST)
c = Image.new("RGBA", (big.width + 12, big.height + 22), (210, 205, 190, 255))
c.alpha_composite(big, (6, 18))
try:
    f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
except Exception:
    f = None
ImageDraw.Draw(c).text((4, 2), "备份：我覆盖前 mod 里那张", fill=(20, 20, 20), font=f)
c.convert("RGB").save(base / "tmp" / "_backup_icon.png")
print(im.size)
