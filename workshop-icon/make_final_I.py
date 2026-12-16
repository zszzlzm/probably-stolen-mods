from PIL import Image, ImageDraw, ImageFont
import os

ROOT = r"C:/Users/zszzl/Documents/deepseek-harness/default-workspace"
OUT = os.path.join(ROOT, "workshop-icon")
FB = "C:/Windows/Fonts/ARIALNB.TTF"
FB2 = "C:/Windows/Fonts/msyhbd.ttc"

BG = (11, 13, 15)
AMBER = (214, 154, 60)
S = 4096                      # 4 倍超采样，同时输出 512 与 1024
WIDTH_RATIO = 0.80
TRACK_EM = 0.11
GAP_EM = 0.34


def text_layer(text, size, tracking, fill):
    f = ImageFont.truetype(FB, size)
    w = int(sum(f.getlength(c) for c in text) + tracking * (len(text) - 1)) + size
    layer = Image.new("RGBA", (w, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = size // 2
    for ch in text:
        d.text((x, size // 2), ch, font=f, fill=fill)
        x += f.getlength(ch) + tracking
    return layer.crop(layer.getbbox())


def fit_size(text, target_w, tracking_em):
    lo, hi, best = 8, 2000, 8
    while lo <= hi:
        mid = (lo + hi) // 2
        f = ImageFont.truetype(FB, mid)
        w = sum(f.getlength(c) for c in text) + tracking_em * mid * (len(text) - 1)
        if w <= target_w:
            best, lo = mid, mid + 1
        else:
            hi = mid - 1
    return best


sz = fit_size("PROBABLY", S * WIDTH_RATIO, TRACK_EM)
l1 = text_layer("PROBABLY", sz, sz * TRACK_EM, AMBER)
l2 = text_layer("STOLEN", sz, sz * TRACK_EM, AMBER)
gap = int(sz * GAP_EM)
block = l1.height + gap + l2.height
top = S / 2 - block / 2

im = Image.new("RGB", (S, S), BG)
im.paste(l1, (int(S / 2 - l1.width / 2), int(top)), l1)
im.paste(l2, (int(S / 2 - l2.width / 2), int(top + l1.height + gap)), l2)

im.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "合集图标_512.png"))
im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, "合集图标_1024.png"))
print("字宽占比 %.0f%%，字号 %d，两行块高占 %.0f%%" % (WIDTH_RATIO * 100, sz, block / S * 100))

# ---- 检查图：真实尺寸 + 混在横图里的一行 ----
icon = im.resize((1024, 1024), Image.LANCZOS)
MARG = 28
W, H = 1000, 470
sheet = Image.new("RGB", (W, H), (250, 250, 248))
d = ImageDraw.Draw(sheet)
f_l = ImageFont.truetype(FB2, 14)
f_xs = ImageFont.truetype(FB2, 12)

d.text((MARG, 16), "单看（195 / 100 / 48）", font=f_l, fill=(90, 90, 88))
x = MARG
for szx, lab in [(195, "195"), (100, "100"), (48, "48")]:
    sheet.paste(icon.resize((szx, szx), Image.LANCZOS), (x, 44))
    d.text((x, 44 + szx + 6), lab + "px", font=f_xs, fill=(150, 150, 145))
    x += szx + 34

# 列表行模拟
d.text((MARG, 300), "混在横版封面里的一行", font=f_l, fill=(90, 90, 88))
row_y, row_h = 330, 108
d.rectangle([MARG, row_y, W - MARG, row_y + row_h], fill=(23, 24, 26))
covers = ["ChemResale/build/preview_640.png", "CoffeeCraft/mod/preview.png", "ScavGame/mod/preview.png"]
cx = MARG + 12
for rel in covers:
    c = Image.open(os.path.join(ROOT, rel)).convert("RGB").resize((176, 99), Image.LANCZOS)
    sheet.paste(c, (cx, row_y + 4))
    cx += 176 + 10
sheet.paste(icon.resize((99, 99), Image.LANCZOS), (cx, row_y + 4))

sheet.save(os.path.join(OUT, "尺寸检查.png"))
print("done")
