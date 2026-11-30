from PIL import Image
import pathlib
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"

def page(with_stamp=False, art=None):
    im = Image.open(P / "cc_manual_page.png").convert("RGBA").copy()
    if with_stamp:
        st = Image.open(P / "cc_manual_stamp.png").convert("RGBA")
        im.alpha_composite(st, (186, 58))
    z = Image.open(P / "cc_btn_zoom.png").convert("RGBA")
    c = Image.open(P / "cc_btn_close.png").convert("RGBA")
    im.alpha_composite(z, (246, 12))
    im.alpha_composite(c, (278, 12))
    rule = Image.open(P / "cc_manual_rule.png").convert("RGBA").resize((254, 4), Image.LANCZOS)
    im.alpha_composite(rule, (30, 52))
    if art:
        a = Image.open(P / (art + ".png")).convert("RGBA")
        im.alpha_composite(a, ((314 - a.width) // 2, 402 - a.height - 34))
    l = Image.open(P / "cc_btn_left.png").convert("RGBA")
    r = Image.open(P / "cc_btn_right.png").convert("RGBA")
    im.alpha_composite(l, (108, 356))
    im.alpha_composite(r, (156, 358))
    return im

p1 = page(True, "cc_art_cup")
p2 = page(False, "cc_art_roaster")
gap = 18
W = p1.width * 2 + gap
H = p1.height
sheet = Image.new("RGBA", (W, H), (0x2B, 0x25, 0x30, 255))
sheet.alpha_composite(p1, (0, 0))
sheet.alpha_composite(p2, (p1.width + gap, 0))
sheet.resize((W * 2, H * 2), Image.LANCZOS).save(ART / "manual_final.png")
print(sheet.size)
