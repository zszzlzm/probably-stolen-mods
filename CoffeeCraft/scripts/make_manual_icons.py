# -*- coding: utf-8 -*-
"""生成手册 chrome 用的四个按钮图标（`mod/Textures/Paper/cc_btn_*.png`）。

为什么需要自己画：原版 chrome 按钮的贴图靠 `PaperAssetCatalog`（`Resources/PaperUI/`）查名字，
这份目录在本体运行时取不到，`PaperAssets.Resolve` 返回 null，`PaperUI.BuildButton` 就会把
`image.color` 设成 `(0.3, 0.5, 0.8)`——真机上看到的那几块蓝方块就是它。JSON 建的书不会自己补，
所以只能自己带贴图（工坊里同类的书也是这么做的）。

贴图键：`Textures/Paper` 下任意 png 会以文件名为键注册，引用时写 `harness.coffee-craft:<name>`。

尺寸按设计坐标的 2 倍绘制（图标画 56×60，显示 28×30），缩小后边缘干净。

    python scripts\\make_manual_icons.py
"""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'mod', 'Textures', 'Paper')

SS = 8                      # 超采样倍数
W, H = 28, 30               # 设计尺寸（与 chrome 元素的 w/h 一致）
INK = (33, 28, 26, 255)     # PaperTextStyle.INK = (0.13, 0.11, 0.10)
STROKE = 1.6                # 设计单位
PX = 2                      # 贴图按 2 倍像素绘制


def canvas(w=W, h=H):
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def line(draw, a, b, width=STROKE):
    draw.line([a[0] * SS, a[1] * SS, b[0] * SS, b[1] * SS],
              fill=INK, width=int(width * SS), joint='curve')
    r = width * SS / 2.0
    for x, y in (a, b):
        draw.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=INK)


def save(im, name):
    im = im.resize((W * PX, H * PX), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.png'))
    print('wrote %s.png (%dx%d)' % (name, im.width, im.height))


def close_icon():
    im, d = canvas()
    line(d, (9.5, 8.5), (18.5, 21.5))
    line(d, (18.5, 8.5), (9.5, 21.5))
    return im


def zoom_icon():
    im, d = canvas()
    cx, cy, r = 12.0, 11.5, 5.6
    d.ellipse([(cx - r) * SS, (cy - r) * SS, (cx + r) * SS, (cy + r) * SS],
              outline=INK, width=int(STROKE * SS))
    line(d, (cx + r * 0.72, cy + r * 0.72), (21.0, 21.5))
    return im


def chevron(direction):
    """direction = -1 表示「‹」（上一页），+1 表示「›」。"""
    im, d = canvas()
    cx = 14.0
    tip = (cx + direction * 4.2, 15.0)          # direction=-1（上一页）时箭尖在左
    top = (cx - direction * 2.6, 7.5)           # 两臂在箭尖的反侧
    bot = (cx - direction * 2.6, 22.5)
    line(d, top, tip)
    line(d, tip, bot)
    return im


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    save(close_icon(), 'cc_btn_close')
    save(zoom_icon(), 'cc_btn_zoom')
    save(chevron(-1), 'cc_btn_left')
    save(chevron(+1), 'cc_btn_right')


if __name__ == '__main__':
    main()
