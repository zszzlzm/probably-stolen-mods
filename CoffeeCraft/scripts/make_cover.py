"""把三台机器 + 一杯成品的像素贴图排成创意工坊封面（1280x720）。

只读 `mod/Textures/Items/`，产物写 `mod/preview.png`。整数倍放大（NEAREST），不改像素。
可重跑：`python scripts/make_cover.py`。
"""
import pathlib

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ITEMS = ROOT / "mod" / "Textures" / "Items"
OUT = ROOT / "mod" / "preview.png"

W, H = 1280, 720
BG_TOP = (26, 24, 28)
BG_BOTTOM = (44, 36, 32)
CREAM = (237, 230, 214)
DIM = (154, 146, 132)
ACCENT = (200, 121, 74)
RULE = (86, 76, 66)

FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"


def font(path, size):
    return ImageFont.truetype(path, size)


def vertical_gradient(size, top, bottom):
    w, h = size
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return img.resize((w, h), Image.BILINEAR)


def sprite(name, scale):
    im = Image.open(ITEMS / name).convert("RGBA")
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur)
            cur = ""
            continue
        if draw.textlength(cur + ch, font=fnt) <= max_w:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def main():
    canvas = vertical_gradient((W, H), BG_TOP, BG_BOTTOM).convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # 右侧略亮的一点光，让机器不是浮在纯色上
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([600, 40, 1400, 760], fill=(104, 80, 62, 40))
    canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))

    # ---- 机器（底边对齐；顺序 = 烘焙 → 研磨 → 萃取）----
    roaster = sprite("cc_roaster.png", 5)      # 240x320
    grinder = sprite("cc_grinder.png", 5)      # 160x240
    brewer = sprite("cc_brewer.png", 5)        # 240x320

    base_y = 556

    # 地面阴影先铺，再压机器，否则会把机身下半截一起压暗
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([W - 760, base_y - 10, W - 30, base_y + 26], fill=(0, 0, 0, 64))
    canvas.alpha_composite(shadow)

    gap = 18
    total_w = roaster.width + grinder.width + brewer.width + gap * 2
    x = W - 64 - total_w
    for im in (roaster, grinder, brewer):
        canvas.alpha_composite(im, (x, base_y - im.height))
        x += im.width + gap


    # ---- 文字 ----
    left = 84
    draw.text((left, 108), "PROBABLY STOLEN  ·  模组", font=font(FONT_REG, 20), fill=DIM)

    title_f = font(FONT_BOLD, 104)
    draw.text((left - 4, 138), "咖啡工艺", font=title_f, fill=CREAM)
    draw.text((left, 268), "Coffee Craft", font=font(FONT_REG, 42), fill=ACCENT)

    draw.line([left, 340, left + 120, 340], fill=RULE, width=3)

    body_f = font(FONT_REG, 24)
    body = ("把豆子打成糊，烘到想要的档位、磨到想要的细度，配好水萃取出来——"
            "一杯有分数、能卖也能喝的咖啡。")
    y = 366
    for line in wrap(draw, body, body_f, 486):
        draw.text((left, y), line, font=body_f, fill=CREAM)
        y += 36

    item_f = font(FONT_REG, 21)
    y += 18
    for text in ("三台机器：烘焙机 · 研磨机 · 意式咖啡机",
                 "四种咖啡液，四档烘焙，十档研磨",
                 "价格按萃出量与品质算，不是固定价"):
        draw.text((left, y), "·", font=item_f, fill=ACCENT)
        draw.text((left + 22, y), text, font=item_f, fill=DIM)
        y += 32

    # ---- 右下角署名条 ----
    sign_f = font(FONT_REG, 18)
    sign = "harness.coffee-craft"
    draw.text((W - 64 - draw.textlength(sign, font=sign_f), 40), sign, font=sign_f, fill=(112, 104, 94))

    canvas.convert("RGB").save(OUT, optimize=True)
    size = OUT.stat().st_size
    print("preview -> %s  %dx%d  %d bytes" % (OUT, W, H, size))


if __name__ == "__main__":
    main()
