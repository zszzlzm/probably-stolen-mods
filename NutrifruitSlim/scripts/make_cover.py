"""把 32×32 的巨型营养果贴图排成创意工坊封面（1280x720）。

版式照项目统一规格（`docs/RETROSPECTIVE.md` §4.3，和其余模组共用）：
eyebrow → 中文 96px 主标题 → 琥珀副标题 → 分隔线 → 三条青色方块要点 →
40px 卖点 → 24px 细节行 → 页脚；左侧仍用 `0.93 - 0.58*x^0.72` 压暗。
四色沿用统一色板（ACCENT / CYAN / TEXT / DIM），不另调。

背景纯代码绘制（`docs/BUILDING.md` §6：不用生图模型出发布图）。
只读 `mod/Textures/Items/` 与 `mod/manifest.xml`，产物写 `mod/preview.png`。
可重跑：`python scripts/make_cover.py`。
"""
import pathlib
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
ITEMS = ROOT / "mod" / "Textures" / "Items"
OUT = ROOT / "mod" / "preview.png"

W, H = 1280, 720
BG_TOP = (26, 24, 28)
BG_BOTTOM = (44, 36, 32)

# 统一色板（RETROSPECTIVE §4.3）
ACCENT = (232, 163, 61)   # eyebrow / 副标题 / 分隔线
CYAN = (110, 210, 205)    # 三条要点的方块
TEXT = (236, 235, 230)    # 主标题 / 要点 / 卖点
DIM = (150, 152, 150)     # 细节行 / 页脚
MARGIN = 78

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


def left_shade(img):
    """统一版式的左侧压暗：alpha = 0.93 - 0.58 * x^0.72（RETROSPECTIVE §4.3）。"""
    shade = np.zeros((H, W, 4), np.uint8)
    x = np.linspace(0, 1, W)[None, :]
    a = np.clip(0.93 - 0.58 * (x ** 0.72), 0.04, 0.94)[0]
    shade[:, :, 0] = 10
    shade[:, :, 1] = 11
    shade[:, :, 2] = 14
    shade[:, :, 3] = (a * 255).astype(np.uint8)[None, :]
    return Image.alpha_composite(img, Image.fromarray(shade, "RGBA"))


def sprite(name, scale):
    im = Image.open(ITEMS / name).convert("RGBA")
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def main():
    ver = re.search(r"<ModVersion>([^<]+)",
                    (ROOT / "mod" / "manifest.xml").read_text(encoding="utf-8")).group(1)

    img = vertical_gradient((W, H), BG_TOP, BG_BOTTOM).convert("RGBA")
    img = left_shade(img)

    # 右侧一点暖光
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([700, 80, 1460, 800], fill=(104, 80, 62, 42))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))

    # ---- 果子：32×32 × 7 = 224，下面铺 2×2 的格子线，说明它只占四格 ----
    fruit = sprite("nf_huge.png", 7)          # 224x224
    cell = fruit.width // 2                    # 112
    cx, cy = 985, 402
    x0 = cx - fruit.width // 2
    y0 = cy - fruit.height // 2

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([x0 - 8, y0 + fruit.height - 26, x0 + fruit.width + 8, y0 + fruit.height + 14],
                                   fill=(0, 0, 0, 70))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(fruit, (x0, y0))

    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    for i in range(3):
        gd.line([(x0 + i * cell, y0), (x0 + i * cell, y0 + fruit.height)], fill=(255, 255, 255, 34), width=1)
        gd.line([(x0, y0 + i * cell), (x0 + fruit.width, y0 + i * cell)], fill=(255, 255, 255, 34), width=1)
    img.alpha_composite(grid)

    # ---- 文字（统一版式）----
    d = ImageDraw.Draw(img)
    d.text((MARGIN, 70), "PROBABLY STOLEN   ·   模组",
           font=font(FONT_BOLD, 24), fill=ACCENT + (255,))
    d.text((MARGIN - 6, 112), "营养果瘦身",
           font=font(FONT_BOLD, 96), fill=TEXT + (255,))
    d.text((MARGIN, 234), "Nutrifruit Slim",
           font=font(FONT_REG, 28), fill=ACCENT + (255,))
    d.line([(MARGIN, 284), (MARGIN + 600, 284)], fill=ACCENT + (120,), width=2)

    bullets = [
        "巨型营养果：3×3 格 → 2×2 格",
        "贴图同步缩到 32×32，外形照旧",
        "价值 32 cr、成分 800 g 都不动",
    ]
    y = 326
    for line in bullets:
        d.rectangle([MARGIN, y + 10, MARGIN + 9, y + 19], fill=CYAN + (255,))
        d.text((MARGIN + 26, y), line, font=font(FONT_REG, 28), fill=TEXT + (240,))
        y += 52

    d.text((MARGIN, 494), "仓库终于放得下了",
           font=font(FONT_BOLD, 40), fill=TEXT + (255,))
    d.text((MARGIN, 550), "只影响之后新收获的果子   ·   老存档里已有的巨型果保持 3×3",
           font=font(FONT_REG, 24), fill=DIM + (255,))

    d.line([(MARGIN, 620), (MARGIN + 600, 620)], fill=(255, 255, 255, 30), width=1)
    d.text((MARGIN, 640), "V" + ver + "   ·   体型调整   ·   中英双语",
           font=font(FONT_REG, 22), fill=DIM + (255,))

    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("preview -> %s  %dx%d  %d bytes" % (OUT, W, H, OUT.stat().st_size))


if __name__ == "__main__":
    main()
