from PIL import Image, ImageDraw, ImageFont
import os

ROOT = r"C:/Users/zszzl/Documents/deepseek-harness/default-workspace"
OUT = os.path.join(ROOT, "workshop-icon")
FB = "C:/Windows/Fonts/ARIALNB.TTF"
FB2 = "C:/Windows/Fonts/msyhbd.ttc"

BG = (11, 13, 15)
AMBER = (214, 154, 60)
INK = (238, 234, 226)
S = 2048
F = S / 512.0
STEP = 136.0   # 3x3 点阵中心间距（512 坐标）


def text_layer(text, size, tracking, fill, fontpath=FB):
    f = ImageFont.truetype(fontpath, size)
    w = int(sum(f.getlength(c) for c in text) + tracking * (len(text) - 1)) + 80
    layer = Image.new("RGBA", (w, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = 40
    for ch in text:
        d.text((x, size // 2), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking
    return layer.crop(layer.getbbox())


def fit_size(text, target_w, tracking_em=0.10, fontpath=FB):
    lo, hi, best = 8, 900, 8
    while lo <= hi:
        mid = (lo + hi) // 2
        f = ImageFont.truetype(fontpath, mid)
        w = sum(f.getlength(c) for c in text) + tracking_em * mid * (len(text) - 1)
        if w <= target_w:
            best, lo = mid, mid + 1
        else:
            hi = mid - 1
    return best


def new_canvas():
    return Image.new("RGB", (S, S), BG)


def paste_c(im, layer, cy):
    im.paste(layer, (int(S / 2 - layer.width / 2), int(cy - layer.height / 2)), layer)


def draw_dots(im, color, cy, scale=1.0):
    d = ImageDraw.Draw(im)
    r = 43 * F * scale
    for gy in (-1, 0, 1):
        for gx in (-1, 0, 1):
            x = S / 2 + gx * STEP * F * scale
            y = cy + gy * STEP * F * scale
            d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def finish(im):
    return im.resize((512, 512), Image.LANCZOS)


# I：两行字标，复刻封面左上角那行
sz = fit_size("PROBABLY", int(S * 0.72), 0.10)
l1 = text_layer("PROBABLY", sz, sz * 0.10, AMBER)
l2 = text_layer("STOLEN", sz, sz * 0.10, AMBER)
gap = int(sz * 0.30)
th = l1.height + gap + l2.height
top = S / 2 - th / 2
im = new_canvas()
paste_c(im, l1, top + l1.height / 2)
paste_c(im, l2, top + l1.height + gap + l2.height / 2)
cand_I = finish(im)

# K：九点，品牌橙
im = new_canvas()
draw_dots(im, AMBER, S / 2, 1.0)
cand_K = finish(im)

# M：九点在上，单行字标在下
szm = fit_size("PROBABLY STOLEN", int(S * 0.72), 0.08)
lm = text_layer("PROBABLY STOLEN", szm, szm * 0.08, AMBER)
im = new_canvas()
draw_dots(im, AMBER, int(S * 0.40), 0.56)
paste_c(im, lm, S * 0.71)
cand_M = finish(im)

# N：字标在上，小九点在下
im = new_canvas()
paste_c(im, lm, S * 0.40)
draw_dots(im, AMBER, int(S * 0.71), 0.32)
cand_N = finish(im)

cands = [("I_字标两行", cand_I), ("K_九点", cand_K), ("M_点加字标", cand_M), ("N_字标加点", cand_N)]
for name, img in cands:
    img.save(os.path.join(OUT, name + ".png"))

# 三尺寸对照
MARG, GAPX, BIG = 30, 46, 195
W = MARG * 2 + 4 * BIG + 3 * GAPX
H = MARG + BIG + 34 + 210 + 20
sheet = Image.new("RGB", (W, H), (250, 250, 248))
d = ImageDraw.Draw(sheet)
f_l = ImageFont.truetype(FB2, 15)
f_s = ImageFont.truetype(FB2, 12)

for i, (name, img) in enumerate(cands):
    x = MARG + i * (BIG + GAPX)
    sheet.paste(img.resize((BIG, BIG), Image.LANCZOS), (x, MARG))
    d.text((x, MARG + BIG + 8), name, font=f_l, fill=(70, 70, 70))
    sheet.paste(img.resize((100, 100), Image.LANCZOS), (x, MARG + BIG + 40))
    d.text((x + 108, MARG + BIG + 80), "100px", font=f_s, fill=(150, 150, 145))
    sheet.paste(img.resize((48, 48), Image.LANCZOS), (x, MARG + BIG + 152))
    d.text((x + 56, MARG + BIG + 168), "48px", font=f_s, fill=(150, 150, 145))

sheet.save(os.path.join(OUT, "对照_三种尺寸.png"))
print("done")
