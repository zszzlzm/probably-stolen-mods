# -*- coding: utf-8 -*-
"""生成手册 chrome 用的四个按钮图标（`mod/Textures/Paper/cc_btn_*.png`）。

为什么要自己画：原版按钮贴图（`paper_buttons_close1` 等）确实在 `sharedassets1` 里，但
`PaperAssets.Resolve` 取图只有三条路——`PaperAssetCatalog`（`Resources/PaperUI/`，**本体构建里没有这个资产**）、
`CustomUIManager.SpriteDict`（只有 NPC 头像那类条目）、模组自带贴图。前两条都取不到，
`PaperUI.BuildButton` 就把 `image.color` 设成 `(0.3, 0.5, 0.8)`——真机上那几块蓝方块就是它。
工坊里那本咖啡书也是自带 14×15 小图，看着像原版是画得像，不是取到了原版资源。

尺寸照 `DefaultChrome(314×402, 2)` 的按钮框：close / zoom / flip_right 14×15，flip_left 16×16。
贴图按 2 倍像素输出（28×30 / 32×32），缩到 14×15 显示时边缘干净。

    python scripts\\make_manual_icons.py
"""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'mod', 'Textures', 'Paper')

SS = 10                     # 超采样倍数（相对显示尺寸）
PX = 2                      # 贴图像素 = 显示尺寸 × 2
INK = (43, 37, 33, 255)     # 比正文墨色略淡，别比字还抢眼
STROKE = 1.05               # 笔画粗细（显示单位）


def canvas(w, h):
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def line(d, a, b, width=STROKE):
    d.line([a[0] * SS, a[1] * SS, b[0] * SS, b[1] * SS],
           fill=INK, width=max(1, int(round(width * SS))), joint='curve')
    r = width * SS / 2.0
    for x, y in (a, b):
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=INK)


def save(im, name, w, h):
    im = im.resize((w * PX, h * PX), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.png'))
    print('wrote %s.png (%dx%d)' % (name, im.width, im.height))


def close_icon():
    w, h = 14, 15
    im, d = canvas(w, h)
    line(d, (3.6, 4.2), (10.4, 10.8))
    line(d, (10.4, 4.2), (3.6, 10.8))
    return im, w, h


def zoom_icon():
    w, h = 14, 15
    im, d = canvas(w, h)
    cx, cy, r = 5.9, 5.7, 2.7
    d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
              outline=INK, width=max(1, int(round(STROKE * SS))))
    line(d, (cx + r * 0.72, cy + r * 0.72), (10.6, 10.9))
    return im, w, h


def chevron(direction, w=14, h=15):
    """direction = -1 表示「‹」（上一页），+1 表示「›」。"""
    im, d = canvas(w, h)
    cx, cy = w / 2.0, h / 2.0
    tip = (cx + direction * 2.1, cy)
    top = (cx - direction * 1.3, cy - 3.6)
    bot = (cx - direction * 1.3, cy + 3.6)
    line(d, top, tip)
    line(d, tip, bot)
    return im, w, h


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    for fn, name in ((close_icon, 'cc_btn_close'), (zoom_icon, 'cc_btn_zoom'),
                     (lambda: chevron(-1, 16, 16), 'cc_btn_left'),
                     (lambda: chevron(+1), 'cc_btn_right')):
        im, w, h = fn()
        save(im, name, w, h)


if __name__ == '__main__':
    main()
