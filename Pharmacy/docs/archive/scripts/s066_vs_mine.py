import pathlib
from PIL import Image, ImageDraw
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
s066 = next((base / "refs" / "vanilla_sprites").glob("s066_*.png"))
mine = base / "mod" / "Textures" / "Items" / "calm_agent.png"
dust = base / "refs" / "dream_dust.png"
def big(p, s=14, name=""):
    im = Image.open(p).convert("RGBA")
    c = Image.new("RGBA", (im.width * s, im.height * s + 16), (210, 205, 185, 255))
    c.alpha_composite(im.resize((im.width * s, im.height * s), Image.NEAREST), (0, 16))
    ImageDraw.Draw(c).text((2, 2), name, fill=(0, 0, 0))
    return c
tiles = [big(s066, 14, "vanilla s066"), big(mine, 14, "calm_agent now"), big(dust, 14, "dream_dust")]
W = sum(t.width for t in tiles) + 10 * 2
sheet = Image.new("RGBA", (W, tiles[0].height), (255, 255, 255, 255))
x = 0
for t in tiles:
    sheet.alpha_composite(t, (x, 0)); x += t.width + 10
sheet.convert("RGB").save(base / "refs" / "s066_vs_mine.png")
# copy the 16x16 bottle into the bottle folder for convenience
import shutil
shutil.copy2(s066, base / "refs" / "vanilla_bottles" / "vanilla_bottle_16x16_s066.png")
print("ok")
