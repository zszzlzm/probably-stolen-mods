"""Annotate the vanilla dream_dust sprite: which rows/colours are the vial, which are the contents."""
import pathlib
import numpy as np
from PIL import Image, ImageDraw

base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
a = np.array(Image.open(base / "refs" / "dream_dust.png").convert("RGBA"))
S = 16
PAD = 8
LABEL_W = 250
W = 16 * S + PAD * 2 + LABEL_W
H = 16 * S + PAD * 2
canvas = Image.new("RGBA", (W, H), (245, 243, 236, 255))
im = Image.fromarray(a, "RGBA").resize((16 * S, 16 * S), Image.NEAREST)
canvas.alpha_composite(im, (PAD, PAD))
d = ImageDraw.Draw(canvas)

bands = [
    (1, 1, "盖顶  y1  (4 px 墨线)", (120, 120, 120)),
    (2, 4, "盖   y2-y4  灰/奶油 + 中灰盖沿", (150, 150, 150)),
    (5, 5, "盖沿阴影 y5  深紫黑", (57, 46, 60)),
    (6, 6, "颈   y6  4 px 深色玻璃", (68, 70, 76)),
    (7, 7, "肩   y7  玻璃转折", (95, 104, 104)),
    (8, 13, "身   y8-y13  里面是粉 + 玻璃色", (213, 210, 184)),
    (14, 14, "底   y14  4 px 墨线", (90, 90, 90)),
]
for y0, y1, text, col in bands:
    top = PAD + (y0 - 1) * S
    bot = PAD + y1 * S
    d.rectangle([PAD + 16 * S + 6, top + 1, PAD + 16 * S + 14, bot - 1], fill=col + (255,))
    d.text((PAD + 16 * S + 20, (top + bot) // 2 - 5), text, fill=(20, 20, 20))
# vertical separators
for y0, y1, _, _ in bands:
    top = PAD + (y0 - 1) * S
    d.line([PAD, top, PAD + 16 * S, top], fill=(220, 60, 60, 120), width=1)
canvas.convert("RGB").save(base / "refs" / "dream_dust_annotated.png")
print("ok", canvas.size)
