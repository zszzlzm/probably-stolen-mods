"""把关键图排版成创意工坊封面（1280×720），沿用仓库统一版式。

    python scripts/make_cover.py [关键图路径] [输出路径]

版式：eyebrow → 中文主标题 → 英文副标题 → 分隔线 → 三条要点 → 卖点 → 细节行 → 页脚。
画面只做裁切/压暗/排版，不调生图模型；1280 封面给工坊，640 缩略图给游戏内模组列表。
"""
import pathlib
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
GEN = ROOT / "refs" / "gen"
OUT = ROOT / "mod" / "preview.png"
SMALL = ROOT / "build" / "preview_640.png"
SMALL_SIZE = (640, 360)

sys.path.insert(0, str(ROOT.parent / "tools"))
from img_fit import cover_fit  # noqa: E402

MANIFEST = ROOT / "mod" / "manifest.xml"
VER = re.search(r"<ModVersion>([^<]+)", MANIFEST.read_text(encoding="utf-8")).group(1)
NAME = re.search(r"<Name>([^<]+)", MANIFEST.read_text(encoding="utf-8")).group(1)
TITLE = NAME.split("/")[0].strip()
SUBTITLE = "BUY JUNK"
BULLETS = [
    "人脉网络 · 每天一单",
    "16 份垃圾直接送到船仓",
    "48 信用点 · 按面值批发",
]
SELL = "垃圾不够用，就买一单"
DETAIL = "王尔德引荐 · 冷却 1 天 · 中英双语"
FOOTER = "V" + VER + "   ·   物资补给   ·   zh / en"

W, H = 1280, 720
ACCENT = (232, 163, 61)
CYAN = (110, 210, 205)
TEXT = (236, 235, 230)
DIM = (150, 152, 150)
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
MARGIN = 78


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(path, text, size, max_width, min_size=16):
    """标题/要点过长时逐级缩小，保证不越过左侧文字区。"""
    f = font(path, size)
    while size > min_size and f.getlength(text) > max_width:
        size -= 1
        f = font(path, size)
    return f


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


def cover(keyart, out=OUT):
    base = Image.open(keyart).convert("RGB")
    base = cover_fit(base, (W, H))
    img = shade_left(base.convert("RGBA"))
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

    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out, "PNG", optimize=True)
    print("wrote", out, out.stat().st_size, "bytes", img.size)

    small = img.convert("RGB").resize(SMALL_SIZE, Image.LANCZOS)
    SMALL.parent.mkdir(parents=True, exist_ok=True)
    small.save(SMALL, "PNG", optimize=True)
    print("wrote", SMALL, SMALL.stat().st_size, "bytes", small.size)


if __name__ == "__main__":
    keyart = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else GEN / "keyart.png"
    out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else OUT
    cover(keyart, out)
