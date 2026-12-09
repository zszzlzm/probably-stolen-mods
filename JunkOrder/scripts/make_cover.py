"""生成「买垃圾」的工坊封面（1280×720）和包内小图（640×360）。

和 `HydroreedMineralFilter` / `ChemResale` 一样，封面完全由纯代码绘制：右侧是回收站/货运舱
（板条箱、压实的废料、吊灯和光柱），左侧压暗后排字。参考图来自游戏原版废料贴图，
但最终画面不依赖生图模型，也不依赖外部关键图文件。

用法：python scripts/make_cover.py
"""
import pathlib
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "mod" / "preview.png"
SMALL = ROOT / "build" / "preview_640.png"
SMALL_SIZE = (640, 360)

MANIFEST = ROOT / "mod" / "manifest.xml"
VER = re.search(r"<ModVersion>([^<]+)</ModVersion>", MANIFEST.read_text(encoding="utf-8")).group(1)

GAME = ROOT.parent / "ScavGame" / "refs" / "game"
ICON = ROOT / "mod" / "Textures" / "Items" / "jo_scrap.png"

# 场景在 640×360 上手排，再 2× 最近邻放大到 1280×720，保持像素边。
AW, AH = 640, 360
SCALE = 2

STEEL_DARK = (18, 21, 26)
STEEL = (34, 39, 46)
STEEL_LIGHT = (52, 58, 66)
RUST = (112, 55, 45)
RUST_LIGHT = (158, 78, 58)
AMBER = (232, 163, 61)
CYAN = (110, 210, 205)

W, H = 1280, 720
ACCENT = AMBER
TEXT = (236, 235, 230)
DIM = (150, 152, 150)
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
MARGIN = 78

TITLE = "买垃圾"
SUBTITLE = "BUY JUNK"
BULLETS = [
    "人脉网络 · 每天一单",
    "16 份垃圾直接送进库存",
    "48 信用点 · 按面值批发",
]
SELL = "垃圾不够用，就买一单"
DETAIL = "王尔德引荐 · 冷却 1 天 · 中英双语"
FOOTER = f"V{VER}   ·   物资补给   ·   zh / en"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def fit_font(path, text, size, max_width, min_size=16):
    """标题/要点过长时逐级缩小，保证不越过左侧文字区。"""
    f = font(path, size)
    while size > min_size and f.getlength(text) > max_width:
        size -= 1
        f = font(path, size)
    return f


# ---------------------------------------------------------------------------
# 场景：640×360 手排像素
# ---------------------------------------------------------------------------

def gradient():
    img = Image.new("RGB", (AW, AH))
    px = img.load()
    for y in range(AH):
        t = y / (AH - 1)
        px[0, y] = (int(12 + 10 * t), int(14 + 12 * t), int(18 + 12 * t))
    return img.resize((AW, AH), Image.BILINEAR).convert("RGBA")


def wall(d):
    # 后墙的大块钢板 + 接缝 + 铆钉
    d.rectangle([0, 0, AW, 300], fill=STEEL_DARK)
    for x in range(-40, AW + 40, 96):
        d.rectangle([x, 18, x + 88, 292], fill=(22 + (x // 96 % 2) * 3, 26, 32))
        d.line([(x + 88, 18), (x + 88, 292)], fill=(12, 14, 18), width=2)
        for y in range(26, 286, 40):
            d.point((x + 8, y), fill=(70, 76, 84))
            d.point((x + 8, y + 1), fill=(10, 12, 15))
    # 顶部横梁与管道
    d.rectangle([0, 0, AW, 16], fill=(14, 16, 20))
    d.rectangle([0, 16, AW, 22], fill=(26, 30, 36))
    d.line([(0, 300), (AW, 300)], fill=(8, 9, 12), width=3)
    for x, y, w in ((40, 40, 6), (250, 38, 8), (330, 44, 5)):
        d.rectangle([x, y, x + w, 300], fill=(30, 35, 42))
        d.line([(x + w // 2, y), (x + w // 2, 300)], fill=(18, 21, 26))


def floor(d):
    d.rectangle([0, 300, AW, AH], fill=(16, 18, 22))
    for y in range(304, AH, 8):
        d.line([(0, y), (AW, y)], fill=(22, 25, 30), width=1)
    # 右半边地面反光
    for i in range(8):
        d.line([(320 + i * 28, 306), (300 + i * 36, AH)], fill=(28, 31, 37), width=1)


def crate(d, x, y, w, h, color, top_color):
    """一个带斜顶的板条箱。"""
    top = 10
    d.polygon([(x, y), (x + top, y - top), (x + w + top, y - top), (x + w, y)], fill=top_color)
    d.rectangle([x, y, x + w, y + h], fill=color)
    d.line([(x, y), (x + w, y)], fill=(12, 14, 18), width=2)
    d.line([(x + w, y), (x + w, y + h)], fill=(10, 12, 15), width=2)
    d.line([(x, y + h), (x + w, y + h)], fill=(8, 9, 12), width=2)
    for i in range(1, 4):
        d.line([(x + i * w // 4, y), (x + i * w // 4, y + h)], fill=(0, 0, 0, 55), width=1)
    # 箱角铁皮
    for cx, cy in ((x + 3, y + 3), (x + w - 3, y + 3), (x + 3, y + h - 3)):
        d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=(86, 92, 98))
    # 一张褪色的封条
    d.rectangle([x + w // 2 - 12, y + 14, x + w // 2 + 12, y + 34], fill=(54, 48, 40))
    d.line([(x + w // 2 - 12, y + 24), (x + w // 2 + 12, y + 24)], fill=(94, 82, 66), width=1)


def lamp(d):
    # 吊灯
    d.line([(566, 0), (566, 34)], fill=(8, 9, 12), width=3)
    d.polygon([(548, 34), (584, 34), (576, 48), (556, 48)], fill=(48, 52, 58))
    d.rectangle([552, 48, 580, 54], fill=(90, 92, 96))
    d.rectangle([556, 54, 576, 60], fill=(255, 216, 150))
    d.rectangle([560, 60, 572, 64], fill=(255, 240, 190))


def glow(img):
    layer = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([470, 30, 650, 230], fill=(230, 150, 70, 48))
    d.polygon([(548, 56), (584, 56), (640, 320), (380, 320)], fill=(230, 160, 80, 26))
    layer = layer.filter(ImageFilter.GaussianBlur(18))
    return Image.alpha_composite(img, layer)


def scatter(d):
    # 地上的小废料
    for x, y, w, h, c in (
        (300, 316, 26, 8, (70, 72, 74)), (342, 326, 18, 6, (96, 60, 48)),
        (386, 312, 12, 10, (60, 64, 70)), (410, 330, 30, 7, (78, 54, 46)),
        (600, 318, 22, 8, (62, 66, 70)), (570, 334, 14, 5, (110, 66, 50)),
    ):
        d.rectangle([x, y, x + w, y + h], fill=c)
        d.line([(x, y + h), (x + w, y + h)], fill=(0, 0, 0, 90), width=1)


def paste_sprite(img, path, scale, pos):
    sprite = Image.open(path).convert("RGBA")
    sprite = sprite.resize((sprite.width * scale, sprite.height * scale), Image.NEAREST)
    img.alpha_composite(sprite, pos)


def build_scene():
    img = gradient()
    d = ImageDraw.Draw(img, "RGBA")
    wall(d)
    floor(d)

    # 箱子：后面的高箱 + 前面的矮箱
    crate(d, 392, 176, 128, 118, (46, 50, 56), (64, 68, 74))
    crate(d, 322, 236, 108, 64, (52, 48, 46), (78, 66, 58))

    # 吊灯和光
    lamp(d)
    img = glow(img)
    d = ImageDraw.Draw(img, "RGBA")

    # 游戏原版废料堆：先放后面的，再放前面的主角箱
    paste_sprite(img, GAME / "debris_pile3.png", 2, (350, 144))
    paste_sprite(img, GAME / "debris_pile1.png", 2, (300, 208))
    paste_sprite(img, ICON, 4, (416, 168))

    d = ImageDraw.Draw(img, "RGBA")
    scatter(d)

    # 画面左缘再压一道暗，保证 1280 封面上的标题区干净
    shade = Image.new("RGBA", (AW, AH), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(300):
        a = int(150 * (1 - x / 300) ** 1.4)
        sd.line([(x, 0), (x, AH)], fill=(8, 9, 12, a))
    img = Image.alpha_composite(img, shade)

    return img.resize((AW * SCALE, AH * SCALE), Image.NEAREST)


# ---------------------------------------------------------------------------
# 排版：1280×720 统一版式
# ---------------------------------------------------------------------------

def shade_left(img):
    """左侧压暗，保证文字可读（系列统一曲线）。"""
    shade = np.zeros((H, W, 4), np.uint8)
    x = np.linspace(0, 1, W)[None, :]
    a = np.clip(0.93 - 0.58 * (x ** 0.72), 0.04, 0.95)[0]
    shade[:, :, 0] = 8
    shade[:, :, 1] = 10
    shade[:, :, 2] = 12
    shade[:, :, 3] = (a * 255).astype(np.uint8)[None, :]
    return Image.alpha_composite(img, Image.fromarray(shade, "RGBA"))


def shade_bottom(img):
    """底部渐隐，压住细节、托住页脚。"""
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(H - 200, H):
        k = (y - (H - 200)) / 200
        gd.line([(0, y), (W, y)], fill=(8, 9, 11, int(180 * k)))
    return Image.alpha_composite(img, grad)


def cover():
    img = shade_left(build_scene())
    img = shade_bottom(img)
    d = ImageDraw.Draw(img, "RGBA")

    # eyebrow
    d.text((MARGIN, 70), "PROBABLY STOLEN   ·   模组",
           font=font(FONT_BOLD, 24), fill=ACCENT + (255,))

    # 中文主标题 + 英文副标题
    d.text((MARGIN - 6, 112), TITLE,
           font=fit_font(FONT_BOLD, TITLE, 96, 680), fill=TEXT + (255,))
    d.text((MARGIN, 234), SUBTITLE,
           font=fit_font(FONT_REG, SUBTITLE, 28, 680), fill=ACCENT + (255,))
    d.line([(MARGIN, 284), (MARGIN + 600, 284)], fill=(232, 163, 61, 120), width=2)

    # 三条要点
    y = 322
    for line in BULLETS:
        d.rectangle([MARGIN, y + 10, MARGIN + 9, y + 19], fill=CYAN + (255,))
        d.text((MARGIN + 26, y), line,
               font=fit_font(FONT_REG, line, 28, 620), fill=TEXT + (240,))
        y += 50

    # 卖点 / 细节 / 页脚
    d.text((MARGIN, 494), SELL,
           font=fit_font(FONT_BOLD, SELL, 40, 660), fill=TEXT + (255,))
    d.text((MARGIN, 550), DETAIL,
           font=fit_font(FONT_REG, DETAIL, 24, 660), fill=DIM + (255,))
    d.line([(MARGIN, 620), (MARGIN + 600, 620)], fill=(255, 255, 255, 30), width=1)
    d.text((MARGIN, 640), FOOTER,
           font=fit_font(FONT_REG, FOOTER, 22, 660), fill=DIM + (255,))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes", img.size)

    small = img.convert("RGB").resize(SMALL_SIZE, Image.LANCZOS)
    SMALL.parent.mkdir(parents=True, exist_ok=True)
    small.save(SMALL, "PNG", optimize=True)
    print("wrote", SMALL, SMALL.stat().st_size, "bytes", small.size)


if __name__ == "__main__":
    cover()
