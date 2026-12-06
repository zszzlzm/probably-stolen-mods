"""把「[赃物（25% 热度）] → [赃物（剩余 2 晚）]」排成创意工坊封面（1280x720）。

版式照项目统一规格（`docs/RETROSPECTIVE.md` §4.3，和其余模组共用）：
eyebrow → 中文 96px 主标题 → 琥珀副标题 → 分隔线 → 三条青色方块要点 →
40px 卖点 → 24px 细节行 → 页脚；左侧用 `0.93 - 0.58*x^0.72` 压暗。
四色沿用统一色板（ACCENT / CYAN / TEXT / DIM），不另调。

右侧画的是改前 / 改后的**物品提示**：左边原版「25% 热度」，右边本模组的
「剩余 2 晚」，中间一支琥珀箭头；卡片里再补一行小字说明这两个数分别在说什么。
背景纯代码绘制（`docs/BUILDING.md` §6：不用生图模型出发布图）。

只读 `mod/manifest.xml`，产物写 `mod/preview.png`。
可重跑：`python scripts/make_cover.py`。
"""
import pathlib
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "mod" / "preview.png"

W, H = 1280, 720
BG_TOP = (26, 24, 28)
BG_BOTTOM = (44, 36, 32)

# 统一色板（RETROSPECTIVE §4.3）
ACCENT = (232, 163, 61)   # eyebrow / 副标题 / 分隔线 / 箭头 / 归一化后的数字
CYAN = (110, 210, 205)    # 三条要点的方块 / 档位换算行
TEXT = (236, 235, 230)    # 主标题 / 要点 / 卖点
DIM = (150, 152, 150)     # 细节行 / 页脚 / 卡片小字
RED = (206, 96, 90)       # 原版「%热度」那一侧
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


def tooltip_card(img, x, y, w, h, border, corner, big, big_color, sub):
    """一张物品提示卡片：左上角小标签 → 中间大号提示文字 → 底部小字解释。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x, y, x + w, y + h], radius=16,
                        fill=(22, 20, 24, 228), outline=border + (255,), width=2)
    d.text((x + 20, y + 14), corner, font=font(FONT_REG, 18), fill=DIM + (255,))
    d.text((x + w // 2, y + 88), big, font=font(FONT_BOLD, 42),
           fill=big_color + (255,), anchor="mm")
    d.text((x + w // 2, y + 140), sub, font=font(FONT_REG, 17),
           fill=DIM + (255,), anchor="mm")
    img.alpha_composite(layer)


def arrow(img, x0, x1, y):
    d = ImageDraw.Draw(img)
    d.line([(x0, y), (x1 - 12, y)], fill=ACCENT + (255,), width=6)
    d.polygon([(x1, y), (x1 - 18, y - 11), (x1 - 18, y + 11)], fill=ACCENT + (255,))


def main():
    ver = re.search(r"<ModVersion>([^<]+)",
                    (ROOT / "mod" / "manifest.xml").read_text(encoding="utf-8")).group(1)

    img = vertical_gradient((W, H), BG_TOP, BG_BOTTOM).convert("RGBA")
    img = left_shade(img)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([600, 40, 1400, 780], fill=(104, 80, 62, 42))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))

    # ---- 右：改前 → 改后，两张提示卡片 ----
    card_w, card_h = 272, 172
    left_x, right_x, top = 648, 968, 280
    d = ImageDraw.Draw(img)
    d.text((940, 250), "悬停提示 / Tooltip", font=font(FONT_REG, 22),
           fill=DIM + (255,), anchor="mm")

    tooltip_card(img, left_x, top, card_w, card_h, (160, 76, 72), "现在",
                 "25% 热度", RED, "被查出几率 25%")
    tooltip_card(img, right_x, top, card_w, card_h, ACCENT, "归一化后",
                 "剩余 2 晚", ACCENT, "2 晚后变干净")
    arrow(img, left_x + card_w + 8, right_x - 10, top + card_h // 2)

    d = ImageDraw.Draw(img)
    d.text((940, 486), "每晚仍 −18   ·   变干净后提示消失",
           font=font(FONT_REG, 20), fill=DIM + (255,), anchor="ma")
    d.text((940, 518), "25 → 2 晚     50 → 3 晚     75 → 5 晚     100 → 6 晚",
           font=font(FONT_REG, 20), fill=CYAN + (255,), anchor="ma")

    # ---- 左：文字（统一版式）----
    d.text((MARGIN, 70), "PROBABLY STOLEN   ·   模组",
           font=font(FONT_BOLD, 24), fill=ACCENT + (255,))
    d.text((MARGIN - 6, 112), "热度归一化",
           font=font(FONT_BOLD, 96), fill=TEXT + (255,))
    d.text((MARGIN, 234), "Heat in Nights",
           font=font(FONT_REG, 28), fill=ACCENT + (255,))
    d.line([(MARGIN, 284), (MARGIN + 520, 284)], fill=ACCENT + (120,), width=2)

    bullets = [
        "「25% 热度」→「剩余 2 晚」",
        "25 / 50 / 75 / 100 → 2 / 3 / 5 / 6 晚",
        "检测率、折扣、声望一概不动",
    ]
    y = 326
    for line in bullets:
        d.rectangle([MARGIN, y + 10, MARGIN + 9, y + 19], fill=CYAN + (255,))
        d.text((MARGIN + 26, y), line, font=font(FONT_REG, 28), fill=TEXT + (240,))
        y += 52

    d.text((MARGIN, 500), "还剩几晚，一眼看清",
           font=font(FONT_BOLD, 40), fill=TEXT + (255,))
    d.text((MARGIN, 556), "内部仍按每晚 −18 衰减   ·   老存档直接可用",
           font=font(FONT_REG, 24), fill=DIM + (255,))

    d.line([(MARGIN, 620), (MARGIN + 520, 620)], fill=(255, 255, 255, 30), width=1)
    d.text((MARGIN, 640), "V" + ver + "   ·   界面提示   ·   中英双语",
           font=font(FONT_REG, 22), fill=DIM + (255,))

    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("preview -> %s  %dx%d  %d bytes" % (OUT, W, H, OUT.stat().st_size))


if __name__ == "__main__":
    main()
