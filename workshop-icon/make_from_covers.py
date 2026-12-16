from PIL import Image, ImageDraw, ImageFont
import colorsys, os, collections

ROOT = r"C:/Users/zszzl/Documents/deepseek-harness/default-workspace"
OUT = os.path.join(ROOT, "workshop-icon")
FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"

mods = [
    ("ChemResale",           "ChemResale/build/preview_640.png"),
    ("CoffeeCraft",          "CoffeeCraft/mod/preview.png"),
    ("FilterPrinter",        "FilterPrinter/mod/preview.png"),
    ("GenerousBuyer",        "GenerousBuyer/build/preview_640.png"),
    ("LuxuryNomoreInjector", "LuxuryNomoreInjector/build/preview_640.png"),
    ("Pharmacy",             "Pharmacy/mod/preview.png"),
    ("PurifyingUncapped",    "PurifyingUncapped/mod/preview.png"),
    ("ReductionFern",        "ReductionFern/build/preview_640.png"),
    ("ScavGame",             "ScavGame/mod/preview.png"),
]

# ---------- 1. 从封面里找强调色 ----------
accents = []
print("每张封面的强调色（按 饱和度 x 明度 排序取前二）")
for name, rel in mods:
    im = Image.open(os.path.join(ROOT, rel)).convert("RGB").resize((320, 180))
    q = im.quantize(colors=24, method=Image.MEDIANCUT).convert("RGB")
    scored = []
    for n, c in q.getcolors(320 * 180):
        h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
        if v < 0.25 or s < 0.30:
            continue
        scored.append((s * v * (n ** 0.35), c, s, v, h * 360))
    scored.sort(reverse=True)
    top = scored[:2]
    print(" ", name.ljust(22), "  ".join("#%02X%02X%02X  h%03d s%.2f v%.2f" % (c[0], c[1], c[2], hh, ss, vv)
                                         for _, c, ss, vv, hh in top))
    if top:
        accents.append(top[0][1])

# ---------- 2. 生成候选 ----------
BG = (11, 13, 15)        # 与封面同一档近黑
INK = (240, 237, 229)    # 封面标题的近白
AMBER = (214, 148, 66)   # 素材里出现最多的暖橙强调
TEAL = (92, 196, 176)


def draw_glyph(ch, color, size_ratio=0.62, font_path=FONT_B, bg=BG, s=2048):
    f = ImageFont.truetype(font_path, int(s * size_ratio))
    im = Image.new("RGB", (s, s), bg)
    d = ImageDraw.Draw(im)
    b = d.textbbox((0, 0), ch, font=f)
    x = (s - (b[2] - b[0])) / 2 - b[0]
    y = (s - (b[3] - b[1])) / 2 - b[1]
    d.text((x, y), ch, font=f, fill=color)
    return im.resize((512, 512), Image.LANCZOS)


def grid(color, bg=BG, shape="circle", s=2048):
    F = s / 512.0
    C = [120, 256, 392]
    im = Image.new("RGB", (s, s), bg)
    d = ImageDraw.Draw(im)
    for cy in C:
        for cx in C:
            x, y = cx * F, cy * F
            r = 43 * F
            if shape == "circle":
                d.ellipse([x - r, y - r, x + r, y + r], fill=color)
            else:
                d.rounded_rectangle([x - r, y - r, x + r, y + r], radius=20 * F, fill=color)
    return im.resize((512, 512), Image.LANCZOS)


def glyph_frame(ch, ink, accent, s=2048):
    im = Image.new("RGB", (s, s), BG)
    d = ImageDraw.Draw(im)
    m, arm, w = 56 * s / 512, 78 * s / 512, int(5 * s / 512)
    for (ax, ay, dx, dy) in [(m, m, 1, 1), (s - m, m, -1, 1), (m, s - m, 1, -1), (s - m, s - m, -1, -1)]:
        d.line([(ax, ay), (ax + dx * arm, ay)], fill=accent, width=w)
        d.line([(ax, ay), (ax, ay + dy * arm)], fill=accent, width=w)
    f = ImageFont.truetype(FONT_B, int(s * 0.50))
    b = d.textbbox((0, 0), ch, font=f)
    x = (s - (b[2] - b[0])) / 2 - b[0]
    y = (s - (b[3] - b[1])) / 2 - b[1]
    d.text((x, y), ch, font=f, fill=ink)
    return im.resize((512, 512), Image.LANCZOS)


cands = [
    ("E_偷_米白.png",  draw_glyph("偷", INK)),
    ("F_偷_暖橙.png",  draw_glyph("偷", AMBER)),
    ("G_九点_暖橙.png", grid(AMBER)),
    ("H_偷_角框.png",  glyph_frame("偷", INK, AMBER)),
]
for fn, img in cands:
    img.save(os.path.join(OUT, fn))

# ---------- 3. 上下文对照：九张封面 + 四个候选 ----------
TW, TH, G = 150, 84, 12
IW = 110
W = 24 * 2 + 3 * TW + 2 * G
H = 24 * 2 + 3 * (TH + 8) + 2 * G + 30 + IW + 30
sheet = Image.new("RGB", (W, H), (250, 250, 248))
d = ImageDraw.Draw(sheet)
f_l = ImageFont.truetype(FONT, 13)

for i, (name, rel) in enumerate(mods):
    r, c = divmod(i, 3)
    x = 24 + c * (TW + G)
    y = 24 + r * (TH + 8 + G)
    sheet.paste(Image.open(os.path.join(ROOT, rel)).convert("RGB").resize((TW, TH), Image.LANCZOS), (x, y))

yb = 24 + 3 * (TH + 8) + 2 * G + 34
for i, (fn, img) in enumerate(cands):
    x = 24 + i * (IW + 12)
    sheet.paste(img.resize((IW, IW), Image.LANCZOS), (x, yb))
    lab = fn.replace(".png", "")
    tw = d.textlength(lab, font=f_l)
    d.text((x + (IW - tw) / 2, yb + IW + 8), lab, font=f_l, fill=(80, 80, 80))

sheet.save(os.path.join(OUT, "对照_封面语境下.png"))
print("saved")
