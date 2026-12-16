from PIL import Image, ImageDraw, ImageFont
import os

OUT = r"C:/Users/zszzl/Documents/deepseek-harness/default-workspace/workshop-icon"
FL = "C:/Windows/Fonts/ARIALNB.TTF"      # 拉丁：窄体大写，和封面那行一致
FC = "C:/Windows/Fonts/msyhbd.ttc"       # 中文：黑体粗
S = 4096
BG = (11, 13, 15)
AMBER = (214, 154, 60)
CREAM = (239, 234, 224)


def lay(text, size, tracking, fill, fontpath):
    f = ImageFont.truetype(fontpath, size)
    w = int(sum(f.getlength(c) for c in text) + tracking * (len(text) - 1)) + size
    layer = Image.new("RGBA", (w, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = size // 2
    for ch in text:
        d.text((x, size // 2), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking
    return layer.crop(layer.getbbox())


def fit(text, target, track_em, fontpath):
    lo, hi, best = 8, 2400, 8
    while lo <= hi:
        mid = (lo + hi) // 2
        f = ImageFont.truetype(fontpath, mid)
        w = sum(f.getlength(c) for c in text) + track_em * mid * (len(text) - 1)
        if w <= target:
            best, lo = mid, mid + 1
        else:
            hi = mid - 1
    return best


def canvas():
    return Image.new("RGB", (S, S), BG)


def put(im, layer, cy):
    im.paste(layer, (int(S / 2 - layer.width / 2), int(cy - layer.height / 2)), layer)


def save(im, name):
    im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, name))
    return im


# P1：品牌小字 + 「作者官方」大字
brand = lay("PROBABLY STOLEN", fit("PROBABLY STOLEN", S * 0.56, 0.10, FL), 0.10 * fit("PROBABLY STOLEN", S * 0.56, 0.10, FL), AMBER, FL)
main_p1 = lay("作者官方", fit("作者官方", S * 0.74, 0.05, FC), 0.05 * fit("作者官方", S * 0.74, 0.05, FC), CREAM, FC)
im = canvas()
put(im, brand, S * 0.36)
put(im, main_p1, S * 0.58)
P1 = save(im, "P1_作者官方_双行.png")

# P3：「官方」两字撑满，品牌小字压顶
main_p3 = lay("官方", fit("官方", S * 0.60, 0.08, FC), 0.08 * fit("官方", S * 0.60, 0.08, FC), CREAM, FC)
im = canvas()
put(im, brand, S * 0.33)
put(im, main_p3, S * 0.59)
P3 = save(im, "P3_官方_双行.png")

# P4：2x2 方阵，像印章
sz = fit("作者官方", S * 0.62, 0.0, FC) // 2
ch_h = lay("官", sz, 0, CREAM, FC).height
gap = int(sz * 0.22)
im = canvas()
grid_top = S / 2 - (ch_h * 2 + gap) / 2
for r, row in enumerate(["作者", "官方"]):
    lw = lay(row, sz, int(sz * 0.10), CREAM, FC)
    put(im, lw, grid_top + r * (ch_h + gap) + ch_h / 2)
P4 = save(im, "P4_方阵.png")

# 对照：三档尺寸
MARG, GAPX, BIG = 30, 44, 195
cands = [("P1 品牌+作者官方", P1), ("P3 品牌+官方", P3), ("P4 方阵", P4)]
W = MARG * 2 + len(cands) * BIG + (len(cands) - 1) * GAPX
H = MARG + BIG + 34 + 210 + 16
sheet = Image.new("RGB", (W, H), (250, 250, 248))
d = ImageDraw.Draw(sheet)
f_l = ImageFont.truetype(FC, 14)
f_s = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 12)

for i, (name, img) in enumerate(cands):
    base = img.resize((1024, 1024), Image.LANCZOS)
    x = MARG + i * (BIG + GAPX)
    sheet.paste(base.resize((BIG, BIG), Image.LANCZOS), (x, MARG))
    d.text((x, MARG + BIG + 8), name, font=f_l, fill=(70, 70, 70))
    sheet.paste(base.resize((100, 100), Image.LANCZOS), (x, MARG + BIG + 38))
    d.text((x + 108, MARG + BIG + 78), "100px", font=f_s, fill=(150, 150, 145))
    sheet.paste(base.resize((48, 48), Image.LANCZOS), (x, MARG + BIG + 150))
    d.text((x + 56, MARG + BIG + 164), "48px", font=f_s, fill=(150, 150, 145))

sheet.save(os.path.join(OUT, "对照_官方字样.png"))
print("ok")
