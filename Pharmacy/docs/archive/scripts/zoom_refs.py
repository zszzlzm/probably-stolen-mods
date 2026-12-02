import pathlib
from PIL import Image
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
BG = (210, 205, 185, 255)
def big(p, s=12):
    im = Image.open(base / p).convert("RGBA")
    c = Image.new("RGBA", (im.width*s, im.height*s), BG)
    c.alpha_composite(im.resize((im.width*s, im.height*s), Image.NEAREST))
    return c
tiles = [big("mod/Textures/Items/calm_agent.png"), big("refs/dream_dust.png"),
         big("refs/oxycodone_pill_bottle.png"), big("refs/oxycodone_pill.png")]
W = sum(t.width for t in tiles) + 10*(len(tiles)-1)
sheet = Image.new("RGBA", (W, tiles[0].height), (255,255,255,255))
x = 0
for t in tiles:
    sheet.alpha_composite(t, (x, 0)); x += t.width + 10
sheet.convert("RGB").save(base / "refs" / "cmp_12x.png")
print(sheet.size)
