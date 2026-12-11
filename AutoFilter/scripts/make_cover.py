"""生成「自动滤水机」的工坊封面（1280×720）和包内小图（640×360）。

    python AutoFilter/scripts/make_cover.py

版式沿用仓库统一封面（docs/RETROSPECTIVE.md §4.3）：
eyebrow → 中文主标题 → 英文副标题 → 分隔线 → 三条要点 → 卖点 → 细节行 → 页脚。

画面完全由代码绘制：深蓝绿渐变 + 上升气泡 + 右侧放大 9 倍的机器贴图
（`af_filter.png`，两水箱 + 滤芯盒，本身就是这台机器的全部）。不调生图模型、
不引外部关键图，和 `HydroreedMineralFilter` / `JunkOrder` / `ChemResale` 同一条路线。
"""
import pathlib
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ICON = ROOT / "mod" / "Textures" / "Items" / "af_filter.png"
OUT = ROOT / "mod" / "preview.png"
SMALL = ROOT / "build" / "preview_640.png"
SMALL_SIZE = (640, 360)

MANIFEST = ROOT / "mod" / "manifest.xml"
VER = re.search(r"<ModVersion>([^<]+)</ModVersion>", MANIFEST.read_text(encoding="utf-8")).group(1)

W, H = 1280, 720
ACCENT = (232, 163, 61)
CYAN = (110, 210, 205)
TEXT = (236, 235, 230)
DIM = (150, 152, 150)
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
LEFT = 78

TITLE = "自动滤水机"
SUBTITLE = "AUTO WATER FILTER"
BULLETS = [
    "两个水箱 · 四枚滤芯串联",
    "解锁 100 · 每次运行耗电 2",
    "自动上料 · 6 个电子元件",
]
SELL = "把一趟趟倒，变成等一会儿"
DETAIL = "电池供电 · 中英双语"
FOOTER = f"V{VER}   ·   水处理   ·   zh / en"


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
    """深蓝绿竖向渐变 + 右侧冷色光晕 + 上升气泡。"""
    strip = Image.new("RGB", (1, H))
    px = strip.load()
    for y in range(H):
        t = 1.0 - y / (H - 1)
        px[0, y] = (int(10 + 9 * t), int(16 + 15 * t), int(23 + 13 * t))
    img = strip.resize((W, H), Image.BILINEAR).convert("RGBA")

    # 右上角一圈冷色光晕，暗示水的氛围
    tint = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(tint).ellipse([int(W * 0.55), int(H * -0.06), int(W * 1.02), int(H * 1.06)],
                                 fill=(38, 108, 122, 52))
    img = Image.alpha_composite(img, tint.filter(ImageFilter.GaussianBlur(140)))

    draw = ImageDraw.Draw(img, "RGBA")

    # 上升气泡：几圈细边小圆，散布在右侧，给画面一点"水"的动势
    for cx, cy, r in ((880, 610, 5), (930, 540, 7), (850, 470, 4),
                      (1240, 560, 6), (1190, 470, 4), (1230, 380, 5),
                      (1140, 300, 4), (1080, 250, 6)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(150, 224, 214, 34), width=1)
        draw.point((cx - r, cy - r), fill=(190, 240, 232, 40))

    # 左侧压暗，保证文字可读（系列统一曲线）
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(W):
        a = 0.90 - 0.62 * ((x / W) ** 0.75)
        a = max(0.04, min(0.94, a))
        sd.line([(x, 0), (x, H)], fill=(9, 11, 14, int(a * 255)))
    img = Image.alpha_composite(img, shade)

    return img


def main():
    img = background()
    draw = ImageDraw.Draw(img, "RGBA")

    # 右侧：48×48 机器图按 9 倍整数放大，保持像素边（两水箱 + 滤芯盒一图全在）
    icon = Image.open(ICON).convert("RGBA")
    scale = 9
    big = icon.resize((icon.width * scale, icon.height * scale), Image.NEAREST)
    ix = 1008 - big.width // 2
    iy = (H - big.height) // 2

    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle(
        [ix - 44, iy - 44, ix + big.width + 44, iy + big.height + 44],
        radius=34, fill=(96, 208, 196, 34))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(46)))
    img.alpha_composite(big, (ix, iy))
    draw = ImageDraw.Draw(img, "RGBA")

    # eyebrow
    draw.text((LEFT, 62), "PROBABLY STOLEN   ·   模组", font=font(FONT_BOLD, 24), fill=ACCENT + (255,))

    # 中文主标题
    draw.text((LEFT - 4, 112), TITLE, font=fit_font(FONT_BOLD, TITLE, 96, 680), fill=TEXT + (255,))

    # 英文副标题 + 分隔线
    draw.text((LEFT, 234), SUBTITLE, font=fit_font(FONT_REG, SUBTITLE, 28, 680), fill=ACCENT + (255,))
    draw.line([(LEFT, 284), (LEFT + 600, 284)], fill=(232, 163, 61, 120), width=2)

    # 三条要点
    y = 322
    for line in BULLETS:
        draw.rectangle([LEFT, y + 10, LEFT + 9, y + 19], fill=CYAN + (255,))
        draw.text((LEFT + 26, y), line, font=fit_font(FONT_REG, line, 28, 620), fill=TEXT + (240,))
        y += 50

    # 卖点 / 细节 / 页脚
    draw.text((LEFT, 494), SELL, font=fit_font(FONT_BOLD, SELL, 40, 660), fill=TEXT + (255,))
    draw.text((LEFT, 550), DETAIL, font=fit_font(FONT_REG, DETAIL, 24, 660), fill=DIM + (255,))
    draw.line([(LEFT, 620), (LEFT + 600, 620)], fill=(255, 255, 255, 30), width=1)
    draw.text((LEFT, 640), FOOTER, font=fit_font(FONT_REG, FOOTER, 22, 660), fill=DIM + (255,))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes", img.size)

    small = img.convert("RGB").resize(SMALL_SIZE, Image.LANCZOS)
    SMALL.parent.mkdir(parents=True, exist_ok=True)
    small.save(SMALL, "PNG", optimize=True)
    print("wrote", SMALL, SMALL.stat().st_size, "bytes", small.size)


if __name__ == "__main__":
    main()
