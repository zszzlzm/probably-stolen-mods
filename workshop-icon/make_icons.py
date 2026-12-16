from PIL import Image, ImageDraw, ImageFont
import os

OUT = os.path.dirname(os.path.abspath(__file__))
S = 2048          # 内部以 4 倍尺寸绘制后缩小，保证边缘干净
F = S / 512.0
C = [120, 256, 392]   # 3x3 点位中心（512 坐标下），四周留 15%

FONT = "C:/Windows/Fonts/msyh.ttc"


def points():
    return [(x, y) for y in C for x in C]


def make(bg, fg, shape):
    im = Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(im)
    for cx, cy in points():
        x, y = cx * F, cy * F
        r = 43 * F
        if shape == "circle":
            d.ellipse([x - r, y - r, x + r, y + r], fill=fg)
        elif shape == "square":
            d.rounded_rectangle([x - r, y - r, x + r, y + r],
                                radius=20 * F, fill=fg)
        elif shape == "outline":
            d.ellipse([x - r, y - r, x + r, y + r],
                      outline=fg, width=int(11 * F))
    return im.resize((512, 512), Image.LANCZOS)


variants = [
    ("A_dark_amber.png",     (30, 32, 36),    (232, 135, 58),  "circle",  "A　深底暖橙"),
    ("B_light_charcoal.png", (242, 239, 233), (43, 44, 46),    "circle",  "B　浅底深灰"),
    ("C_dark_teal_sq.png",   (27, 36, 48),    (78, 201, 176),  "square",  "C　深蓝圆角方"),
    ("D_outline.png",        (24, 25, 27),    (235, 235, 232), "outline", "D　空心描边"),
]

made = []
for fn, bg, fg, shape, label in variants:
    img = make(bg, fg, shape)
    img.save(os.path.join(OUT, fn))
    made.append((img, label))

# 实际尺寸对照图：160px 与 64px 下是否还能分辨
W, H = 1200, 350
sheet = Image.new("RGB", (W, H), (255, 255, 255))
sd = ImageDraw.Draw(sheet)
f_lab = ImageFont.truetype(FONT, 20)
col = (W - 40) / 4

for i, (img, label) in enumerate(made):
    x0 = 20 + i * col
    big = img.resize((160, 160), Image.LANCZOS)
    small = img.resize((64, 64), Image.LANCZOS)
    sheet.paste(big, (int(x0 + (col - 160) / 2), 40))
    sheet.paste(small, (int(x0 + (col - 64) / 2), 218))
    tw = sd.textlength(label, font=f_lab)
    sd.text((int(x0 + (col - tw) / 2), 300), label, font=f_lab, fill=(60, 60, 60))

sheet.save(os.path.join(OUT, "预览_实际尺寸对比.png"))
print("ok", OUT)
