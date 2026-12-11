import pathlib
import numpy as np
from PIL import Image, ImageDraw
ICON = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "refs" / "icon"
im = Image.open(ICON / "af_compose_48x48.png").convert("RGBA")
S = 10
big = im.resize((im.width * S, im.height * S), Image.NEAREST)
bg = Image.new("RGBA", big.size, (255, 255, 255, 255))
d = ImageDraw.Draw(bg)
for y in range(0, bg.height, S * 2):
    for x in range(0, bg.width, S * 2):
        d.rectangle([x, y, x + S - 1, y + S - 1], fill=(225, 225, 225, 255))
        d.rectangle([x + S, y + S, x + 2 * S - 1, y + 2 * S - 1], fill=(225, 225, 225, 255))
bg.alpha_composite(big)
bg.convert("RGB").save(ICON / "_compose_check.png")
a = np.array(im)
print("alpha values", sorted({int(v) for v in a[:, :, 3].ravel()}))
print("bottom row opaque", int((a[47, :, 3] > 0).sum()), "/48")
print("top row opaque", int((a[0, :, 3] > 0).sum()), "/48")
