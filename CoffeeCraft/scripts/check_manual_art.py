# -*- coding: utf-8 -*-
"""检查手册美术件是否符合需求单（`MANUAL_ART_BRIEF.md`）。

拦截的都是会让排版崩、或者一眼假的错误：

    * 尺寸不对        → 设计坐标全部错位（纸底一错，整页文字跑出纸外）
    * 背景不透明      → 按钮/插图会变成一块纸色方块
    * 主体贴边        → 显示时被裁掉
    * 颜色数超限      → 插图混进了照片/渐变，不是线稿
    * 正文区被画脏    → 纸底的花纹压到字上

缺图默认只报 MISSING（可以让几张先过），加 `--strict` 才当失败。

    python scripts\\check_manual_art.py
    python scripts\\check_manual_art.py --strict
"""
import os
import sys

from PIL import Image, ImageStat

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(HERE, 'mod', 'Textures', 'Paper')
if '--dir' in sys.argv:                      # 验收交付包：--dir delivery/manual_art_v1
    ART = sys.argv[sys.argv.index('--dir') + 1]
    if not os.path.isabs(ART):
        ART = os.path.join(HERE, ART)

PAPER = (196, 196, 176)      # 原版 notebook_manual 纸色
TEXT_BOX = (30, 74, 284, 344)  # 正文安全区 x0,y0,x1,y1

# name, (w, h), kind, 覆盖率区间, 最多色数
MANIFEST = [
    ('cc_manual_page', (314, 402), 'paper', (0.50, 1.00), 4096),
    ('cc_btn_close', (28, 30), 'icon', (0.04, 0.35), 24),
    ('cc_btn_zoom', (28, 30), 'icon', (0.04, 0.35), 24),
    ('cc_btn_left', (32, 32), 'icon', (0.04, 0.35), 24),
    ('cc_btn_right', (28, 30), 'icon', (0.04, 0.35), 24),
    ('cc_manual_rule', (508, 8), 'line', (0.02, 0.60), 16),
    ('cc_art_roaster', (184, 236), 'art', (0.05, 0.45), 96),
    ('cc_art_grinder', (184, 236), 'art', (0.05, 0.45), 96),
    ('cc_art_brewer', (184, 236), 'art', (0.05, 0.45), 96),
    ('cc_art_cup', (184, 236), 'art', (0.05, 0.45), 96),
    ('cc_manual_stamp', (144, 144), 'stamp', (0.20, 0.85), 64),
]


def opaque_colours(im):
    """不透明像素里出现的颜色数。"""
    seen = set()
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a > 200:
                seen.add((r, g, b))
    return len(seen)


def border_opaque(im, band=1):
    w, h = im.size
    px = im.load()
    bad = 0
    for x in range(w):
        for y in (0, h - 1):
            if px[x, y][3] > 8:
                bad += 1
    for y in range(h):
        for x in (0, w - 1):
            if px[x, y][3] > 8:
                bad += 1
    return bad


def coverage(im):
    w, h = im.size
    alpha = im.split()[3].load()
    n = 0
    for y in range(h):
        for x in range(w):
            if alpha[x, y] > 24:
                n += 1
    return n / float(w * h)


def check_one(name, size, kind, cov_range, max_colours):
    path = os.path.join(ART, name + '.png')
    if not os.path.isfile(path):
        return 'missing', '未交付'
    im = Image.open(path)
    if im.mode != 'RGBA':
        return 'fail', '不是 RGBA（当前 %s）' % im.mode
    if im.size != size:
        return 'fail', '尺寸 %dx%d，应为 %dx%d' % (im.width, im.height, size[0], size[1])

    if kind == 'paper':
        inner = im.crop(TEXT_BOX).convert('L')
        stat = ImageStat.Stat(inner)
        mean = sum(stat.mean) / 1.0
        if abs(mean - sum(PAPER) / 3.0) > 12:
            return 'fail', '正文区亮度 %.0f，离纸色 %.0f 太远' % (mean, sum(PAPER) / 3.0)
        if stat.stddev[0] > 6:
            return 'fail', '正文区太花（标准差 %.1f，应 <6）' % stat.stddev[0]
        left = im.crop((0, 40, 20, 360)).split()[3]
        if sum(1 for v in left.tobytes() if v > 200) < 200:
            return 'fail', '左缘没看到螺旋装订'
        return 'pass', '正文区 %.0f±%.1f' % (mean, stat.stddev[0])

    bad = border_opaque(im)
    if bad:
        return 'fail', '有 %d 个贴边不透明像素（会被裁）' % bad
    cov = coverage(im)
    if not (cov_range[0] <= cov <= cov_range[1]):
        return 'fail', '覆盖率 %.0f%%，应在 %d%%–%d%%' % (cov * 100, cov_range[0] * 100, cov_range[1] * 100)
    n = opaque_colours(im)
    if n > max_colours:
        return 'fail', '%d 种颜色，上限 %d（多半混进了渐变/照片）' % (n, max_colours)
    return 'pass', '覆盖率 %.0f%% · %d 色' % (cov * 100, n)


def main():
    strict = '--strict' in sys.argv
    print('%-20s %-6s %s' % ('文件', '结果', '说明'))
    print('-' * 64)
    missing, failed = [], []
    for name, size, kind, cov, maxc in MANIFEST:
        status, detail = check_one(name, size, kind, cov, maxc)
        if status == 'missing':
            missing.append(name)
        elif status == 'fail':
            failed.append(name)
        print('%-20s %-6s %s' % (name, status.upper(), detail))
    print('-' * 64)
    print('pass=%d fail=%d missing=%d' % (len(MANIFEST) - len(failed) - len(missing), len(failed), len(missing)))
    if failed:
        return 1
    if missing and strict:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
