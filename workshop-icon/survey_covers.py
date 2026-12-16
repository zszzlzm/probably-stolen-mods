from PIL import Image, ImageDraw, ImageFont
import colorsys, os

ROOT = r"C:/Users/zszzl/Documents/deepseek-harness/default-workspace"
OUT = os.path.join(ROOT, "workshop-icon")
FONT = "C:/Windows/Fonts/msyh.ttc"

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

CW, CH = 260, 146
COLS, ROWS = 3, 3
GAP = 16
MARG = 24
LABEL_H = 26
W = MARG * 2 + COLS * CW + (COLS - 1) * GAP
H = MARG * 2 + ROWS * (CH + LABEL_H) + (ROWS - 1) * GAP

sheet = Image.new("RGB", (W, H), (250, 250, 248))
d = ImageDraw.Draw(sheet)
f_s = ImageFont.truetype(FONT, 15)

print(f"{'mod':<22} {'size':<9} dominant colors")
for i, (name, rel) in enumerate(mods):
    p = os.path.join(ROOT, rel)
    im = Image.open(p).convert("RGB")
    big = im.resize((240, 240), Image.LANCZOS)  # 先压成小图再量化，减少噪声影响
    q = big.quantize(colors=6, method=Image.MEDIANCUT).convert("RGB")
    cols = sorted(q.getcolors(240 * 240), reverse=True)
    top = [c for n, c in cols[:5]]
    hexs = []
    for c in top:
        h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
        hexs.append("#%02X%02X%02X(h%03d s%.2f v%.2f)" % (*c, h * 360, s, v))
    print(f"{name:<22} {str(im.size):<9} " + "  ".join(hexs))

    r, cidx = divmod(i, COLS)
    x = MARG + cidx * (CW + GAP)
    y = MARG + r * (CH + LABEL_H + GAP)
    sheet.paste(im.resize((CW, CH), Image.LANCZOS), (x, y))
    d.rectangle([x, y, x + CW - 1, y + CH - 1], outline=(215, 215, 212))
    d.text((x + 2, y + CH + 6), name, font=f_s, fill=(70, 70, 70))

sheet.save(os.path.join(OUT, "九张封面总览.png"))
print("saved", os.path.join(OUT, "九张封面总览.png"))
