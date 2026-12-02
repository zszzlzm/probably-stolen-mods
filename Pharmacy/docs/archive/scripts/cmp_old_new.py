import pathlib
import numpy as np
from PIL import Image, ImageDraw
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
BG = (210, 205, 185, 255)
def big(p, s=8):
    im = Image.open(base / p).convert("RGBA")
    c = Image.new("RGBA", (im.width * s, im.height * s), BG)
    c.alpha_composite(im.resize((im.width * s, im.height * s), Image.NEAREST))
    return c
labels = [("old calm_agent", "dist/Pharmacy-v1.0.2/Textures/Items/calm_agent.png"),
          ("vanilla dream_dust", "refs/dream_dust.png"),
          ("new calm_agent", "mod/Textures/Items/calm_agent.png")]
tiles = [(t, big(p)) for t, p in labels]
gap = 12
W = sum(t.width for _, t in tiles) + gap * (len(tiles) - 1)
H = tiles[0][1].height + 18
sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255))
d = ImageDraw.Draw(sheet)
x = 0
for name, t in tiles:
    sheet.alpha_composite(t, (x, 18))
    d.text((x + 2, 4), name, fill=(0, 0, 0))
    x += t.width + gap
sheet.convert("RGB").save(base / "refs" / "cmp_old_new.png")
a = np.array(Image.open(base / "mod/Textures/Items/calm_agent.png").convert("RGBA"))
print("size", a.shape, "colours", len({tuple(p) for p in a.reshape(-1, 4).tolist()}))
print("opaque px", int((a[:, :, 3] > 0).sum()))
