"""把模块贴图排版成创意工坊封面（1280x720）。

    python scripts/make_cover.py

版式沿用仓库其它模组的统一封面（docs/RETROSPECTIVE.md §4.3）：
eyebrow → 中文主标题 → 英文副标题 → 分隔线 → 三条要点 → 卖点 → 细节行 → 页脚。
画面只用 PIL 和游戏里的模块贴图，不调生图模型；右侧是模块 + 一个淡水箱示意，
和模组真正做的事（留下有机废物、滤掉矿物质）对应。
"""
import pathlib
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ICON = ROOT / "mod" / "Textures" / "Items" / "hmf_module.png"
OUT = ROOT / "mod" / "preview.png"
# 包内缩略图：和 ReductionFern / JunkOrder 一样，由 make_cover.py 一次生成。
SMALL = ROOT / "build" / "preview_640.png"
SMALL_SIZE = (640, 360)
VER = re.search(r"<ModVersion>([^<]+)", (ROOT / "mod" / "manifest.xml").read_text(encoding="utf-8")).group(1)

W, H = 1280, 720
ACCENT = (232, 163, 61)
CYAN = (110, 210, 205)
TEXT = (236, 235, 230)
DIM = (150, 152, 150)
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"

LEFT = 78


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(path, text, size, max_width, min_size=16):
    """标题/要点过长时逐级缩小，保证不越过左侧文字区。"""
    f = font(path, size)
    while size > min_size and f.getlength(text) > max_width:
        size -= 1
        f = font(path, size)
    return f


def background():
    """深墨绿竖向渐变 + 右侧水箱与冷色光晕。"""
    strip = Image.new("RGB", (1, H))
    px = strip.load()
    for y in range(H):
        t = 1.0 - y / (H - 1)
        px[0, y] = (int(12 + 10 * t), int(21 + 17 * t), int(19 + 11 * t))
    img = strip.resize((W, H), Image.BILINEAR).convert("RGBA")

    tint = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(tint).ellipse([int(W * 0.58), int(H * 0.02), int(W * 1.05), int(H * 1.12)],
                                 fill=(40, 110, 120, 48))
    img = Image.alpha_composite(img, tint.filter(ImageFilter.GaussianBlur(140)))

    draw = ImageDraw.Draw(img, "RGBA")

    # 右侧水箱示意：一个淡水箱，模块立在中间
    tank = [884, 48, 1206, 674]
    draw.rounded_rectangle(tank, radius=26, fill=(10, 30, 30, 70), outline=(96, 178, 168, 70), width=3)
    draw.rounded_rectangle([tank[0] + 10, tank[1] + 10, tank[2] - 10, tank[3] - 10],
                           radius=18, outline=(96, 178, 168, 34), width=1)
    # 水位线与几圈气泡
    water_y = 250
    draw.line([(tank[0] + 12, water_y), (tank[2] - 12, water_y)], fill=(110, 210, 205, 46), width=2)
    for cx, cy, r in ((930, 300, 5), (1120, 360, 7), (1010, 470, 4),
                      (1150, 520, 6), (960, 590, 4), (1080, 620, 5)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(140, 220, 210, 28), width=1)

    # 水箱底部的暗水
    draw.rounded_rectangle([tank[0] + 12, 520, tank[2] - 12, tank[3] - 12],
                           radius=14, fill=(24, 74, 74, 36))

    # 左上到中间压暗，保证文字可读
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(W):
        a = 0.90 - 0.62 * ((x / W) ** 0.75)
        a = max(0.04, min(0.94, a))
        sd.line([(x, 0), (x, H)], fill=(10, 11, 14, int(a * 255)))
    img = Image.alpha_composite(img, shade)

    return img


def main():
    img = background()
    draw = ImageDraw.Draw(img, "RGBA")

    # 右侧：16x64 模块按 10 倍整数放大，保持像素边
    icon = Image.open(ICON).convert("RGBA")
    scale = 10
    big = icon.resize((icon.width * scale, icon.height * scale), Image.NEAREST)
    ix = 1008 - big.width // 2
    iy = (H - big.height) // 2
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([ix - 34, iy - 34, ix + big.width + 34, iy + big.height + 34],
                                           radius=30, fill=(90, 210, 150, 34))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(40)))
    img.alpha_composite(big, (ix, iy))
    draw = ImageDraw.Draw(img, "RGBA")

    # eyebrow
    draw.text((LEFT, 62), "PROBABLY STOLEN   ·   模组", font=font(FONT_BOLD, 24), fill=ACCENT + (255,))

    # 中文主标题：两行，96px
    title1 = "水培芦苇"
    title2 = "保留有机废物"
    draw.text((LEFT - 4, 102), title1, font=fit_font(FONT_BOLD, title1, 96, 680), fill=TEXT + (255,))
    draw.text((LEFT - 4, 204), title2, font=fit_font(FONT_BOLD, title2, 96, 680), fill=TEXT + (255,))

    # 英文副标题
    subtitle = "HYDROREED ORGANIC WASTE RETENTION"
    draw.text((LEFT, 316), subtitle, font=fit_font(FONT_REG, subtitle, 27, 680), fill=ACCENT + (255,))
    draw.line([(LEFT, 360), (LEFT + 660, 360)], fill=(232, 163, 61, 120), width=2)

    # 三条要点
    bullets = [
        "净化时不再滤掉有机废物",
        "矿物质这次也一起被滤掉",
        "只对水培芦苇 + 「净化」基因生效",
    ]
    y = 396
    for line in bullets:
        draw.rectangle([LEFT, y + 9, LEFT + 9, y + 18], fill=CYAN + (255,))
        draw.text((LEFT + 26, y), line, font=fit_font(FONT_REG, line, 29, 620), fill=TEXT + (235,))
        y += 48

    # 卖点 / 细节 / 页脚
    draw.text((LEFT, 544), "让有机废物留在水里", font=fit_font(FONT_BOLD, "让有机废物留在水里", 40, 660),
              fill=TEXT + (255,))
    draw.text((LEFT, 600), "水培模块 · 研究解锁 600 · 每日复购 120",
              font=fit_font(FONT_REG, "水培模块 · 研究解锁 600 · 每日复购 120", 23, 660), fill=DIM + (255,))
    draw.line([(LEFT, 640), (LEFT + 660, 640)], fill=(255, 255, 255, 28), width=1)
    draw.text((LEFT, 656), "V" + VER + "   ·   水培模块   ·   中英双语",
              font=fit_font(FONT_REG, "V" + VER + "   ·   水培模块   ·   中英双语", 21, 660), fill=DIM + (255,))

    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes", img.size)

    small = img.convert("RGB").resize(SMALL_SIZE, Image.LANCZOS)
    SMALL.parent.mkdir(parents=True, exist_ok=True)
    small.save(SMALL, "PNG", optimize=True)
    print("wrote", SMALL, SMALL.stat().st_size, "bytes", small.size)


if __name__ == "__main__":
    main()
