"""Split the vanilla dream_dust sprite into 'vial' and 'contents' to show the anatomy."""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
a = np.array(Image.open(base / "refs" / "dream_dust.png").convert("RGBA"))
h, w = a.shape[:2]

INK = (41, 34, 52, 255)
CREAM = (213, 210, 184, 255)
PINK = (192, 160, 164, 255)
GREY = (168, 174, 165, 255)

yy, xx = np.mgrid[0:h, 0:w]
solid = a[:, :, 3] > 0
is_ink = np.all(a == INK, axis=2)
is_cream = np.all(a == CREAM, axis=2)
is_pink = np.all(a == PINK, axis=2)
in_body = (yy >= 7) & (yy <= 13)

contents = in_body & (is_cream | is_pink)
vial = solid & ~contents

full = a.copy()
vial_img = np.where(vial[:, :, None], a, 0).astype(np.uint8)
contents_img = np.where(contents[:, :, None], a, 0).astype(np.uint8)

def panel(arr, title, font):
    im = Image.fromarray(arr, "RGBA").resize((w * 14, h * 14), Image.NEAREST)
    c = Image.new("RGBA", (im.width + 16, im.height + 28), (240, 238, 230, 255))
    c.alpha_composite(im, (8, 22))
    ImageDraw.Draw(c).text((8, 4), title, fill=(20, 20, 20), font=font)
    return c

font = None
for path in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc", r"C:\Windows\Fonts\arial.ttf"):
    try:
        font = ImageFont.truetype(path, 14)
        break
    except Exception:
        continue

panels = [panel(full, "原图 dream_dust", font),
          panel(vial_img, "瓶体：描边 + 盖 + 颈 + 玻璃", font),
          panel(contents_img, "内容物：奶油色粉 + 粉色阴影", font)]
GAP = 10
W = sum(p.width for p in panels) + GAP * (len(panels) - 1)
H = panels[0].height
sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255))
x = 0
for p in panels:
    sheet.alpha_composite(p, (x, 0)); x += p.width + GAP
sheet.convert("RGB").save(base / "refs" / "dream_dust_split.png")
print("ok", sheet.size, "vial px", int(vial.sum()), "contents px", int(contents.sum()))
