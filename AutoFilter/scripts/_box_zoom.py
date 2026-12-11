import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
src = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "tmp" / "ras" / "items_aquaculture__ras.png"
a = np.array(Image.open(src).convert("RGBA")).astype(np.uint8)
X0, X1, Y0, Y1 = 30, 62, 31, 47
crop = a[Y0:Y1, X0:X1].copy()

MACHINE = {(0x5f,0x68,0x68),(0x88,0x94,0x8a),(0x44,0x46,0x4c),(0x37,0x35,0x41),
           (0x29,0x22,0x34),(0x3e,0x69,0x79),(0x35,0x52,0x71),(0x2f,0x2b,0x3a),(0x27,0x34,0x56)}
tinted = crop.copy()
for y in range(crop.shape[0]):
    for x in range(crop.shape[1]):
        px = crop[y, x]
        if px[3] == 0:
            continue
        k = (int(px[0]), int(px[1]), int(px[2]))
        if k in MACHINE:
            tinted[y, x] = (70, 70, 74, 255)
        else:
            tinted[y, x] = (255, 255, 255, 255) if False else px

def up(img, s=16, grid=True):
    big = Image.fromarray(img, "RGBA").resize((img.shape[1]*s, img.shape[0]*s), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (30, 30, 36, 255))
    bg.alpha_composite(big)
    if grid:
        d = ImageDraw.Draw(bg)
        for x in range(0, img.shape[1]+1):
            d.line([x*s, 0, x*s, bg.height], fill=(60, 60, 70, 255))
        for y in range(0, img.shape[0]+1):
            d.line([0, y*s, bg.width, y*s], fill=(60, 60, 70, 255))
    return bg

l = up(crop); r = up(tinted)
sheet = Image.new("RGBA", (l.width + r.width + 12, max(l.height, r.height)), (20, 20, 24, 255))
sheet.alpha_composite(l, (0, 0)); sheet.alpha_composite(r, (l.width + 12, 0))
sheet.convert("RGB").save(pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "tmp" / "_box_zoom.png")
print("crop", crop.shape, "->", sheet.size)
