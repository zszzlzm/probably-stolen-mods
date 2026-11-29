# -*- coding: utf-8 -*-
"""48x64 烘焙机贴图，按部件分开画，一件一件对齐参考图。

    python scripts\draw_roaster.py --only hopper --x8     只画漏斗
    python scripts\draw_roaster.py --x8                   全画

部件（自上而下）：漏斗 hopper / 滚筒 drum / 控制面板 panel / 冷却盘 tray / 底座 base
"""
import argparse
import pathlib

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parents[1]
OUT = HERE / "mod" / "Textures" / "Items" / "cc_roaster.png"

W, H = 48, 64

E = (0x00, 0x00, 0x00)
K = (0x29, 0x22, 0x34)
m = (0x44, 0x46, 0x4C)
D = (0x3F, 0x4A, 0x52)
B = (0x5F, 0x68, 0x68)
L = (0x88, 0x94, 0x8A)
w = (0xA8, 0xAE, 0xA5)
C = (0xD5, 0xD2, 0xB8)
G = (0x4B, 0x5B, 0x5D)
S = (0x80, 0x92, 0x9B)
cu1 = (0x8A, 0x4F, 0x26)
cu2 = (0xB5, 0x71, 0x3A)
cu3 = (0xD0, 0x8A, 0x4D)
br1 = (0xA6, 0x7C, 0x2E)
br2 = (0xD5, 0xA5, 0x4A)
R = (0xB0, 0x3A, 0x2E)

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def espan(cx, cy, hw, hh, y):
    """椭圆在第 y 行的左右端点（取整）。"""
    t = (y - cy) / hh
    if abs(t) > 1:
        return None
    dx = hw * (1 - t * t) ** 0.5
    return int(round(cx - dx)), int(round(cx + dx))


def row(y, x0, x1, c):
    d.line([(x0, y), (x1, y)], fill=c + (255,))


def erows(cx, cy, hw, hh, y0, y1, c):
    for y in range(y0, y1 + 1):
        s = espan(cx, cy, hw, hh, y)
        if s:
            row(y, s[0], s[1], c)


def rect(x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y1], fill=c + (255,))


def poly(pts, c):
    d.polygon(pts, fill=c + (255,))


def ell(x0, y0, x1, y1, c):
    d.ellipse([x0, y0, x1, y1], fill=c + (255,))


# =====================================================================
# 漏斗：顶部提手块 + 钢制喇叭口（外沿椭圆环）+ 锥形漏斗壁 + 黑颈
# 参考 art/ref_hopper_off.png
# =====================================================================
def draw_hopper():
    """漏斗：内面、口沿、外面分三档明度，靠明度差把两个面分开。

        内面（口里的锥壁）  K  最暗——它是空腔，光进不去
        口沿（钢圈顶面）    L  最亮——抛光钢，正对上方光
        外面（锥体外壁）    B  中间调，左侧再亮一档到 w
    参考图里内面和外面都是灰的，靠这点明度差才分得开。
    """
    # ---- 口沿 27x7 ----
    for y in range(1, 8):
        s = espan(23.5, 4.0, 13, 3.5, y)
        if s:
            row(y, s[0], s[1], L)
    # 口沿外缘压一道暗边，和锥身分开
    for y in range(1, 8):
        s = espan(23.5, 4.0, 13, 3.5, y)
        if s:
            row(y, s[0], s[0], B)
            row(y, s[1], s[1], B)

    # ---- 内面：口里的锥壁，最暗 ----
    for y in range(2, 7):
        s = espan(23.5, 4.0, 11.0, 2.8, y)
        if s:
            row(y, s[0], s[1], K)
    # 内面靠左上一小条受光，暗示锥壁是斜的
    for y in (2, 3):
        s = espan(23.5, 4.0, 10.4, 2.4, y)
        if s:
            row(y, s[0] + 1, min(s[0] + 4, 22), D)

    # ---- 口沿顶缘高光 ----
    for y in (1, 2):
        s = espan(23.5, 4.0, 13, 3.5, y)
        if s:
            row(y, s[0] + 2, min(s[0] + 7, 22), w)
    # 前唇
    s = espan(23.5, 4.0, 13, 3.5, 6)
    if s:
        row(6, s[0] + 2, s[1] - 2, w)
    s = espan(23.5, 4.0, 13, 3.5, 7)
    if s:
        row(7, s[0] + 1, s[1] - 1, m)

    # ---- 外面：锥壁，中间调 ----
    for y in range(8, 17):
        t = (y - 8) / 8.0
        x0 = round(14 + t * 7)
        x1 = round(33 - t * 7)
        row(y, x0, x1, B)
        row(y, x0, x0 + 2, w)
        row(y, max(x1 - 2, x0 + 3), x1, D)

    # ---- 黑颈 ----
    rect(20, 16, 28, 18, K)
    rect(21, 17, 27, 17, m)


def draw_drum():
    """滚筒：铅笔几何图里的圆筒画法。

        正面圆面因为俯视压扁成椭圆（rx 13 / ry 10）
        筒身从正面往上退 Δ=9 格，两条竖直切线连着，顶端是后端椭圆的弧
        明暗：左上一条亮带，右缘和底缘压暗；正面是铜面，四周一圈暗的筒壳
    """
    CX, RX, RY = 24.0, 13.0, 10.0
    FY, BY = 36.0, 26.0        # 前端 / 后端椭圆的圆心（Δ=10：俯角约 20° 时筒身的可见长度）

    # ---- 筒身：两个椭圆 + 中间两条竖直切线（并集会中间凹进去，那是错的）----
    for y in range(16, 47):
        if y < BY:
            s = espan(CX, BY, RX, RY, y)
            if not s:
                continue
            x0, x1 = s
        elif y <= FY:
            x0, x1 = int(CX - RX), int(CX + RX)      # 切线区：两侧是直的
        else:
            s = espan(CX, FY, RX, RY, y)
            if not s:
                continue
            x0, x1 = s
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            if t < 0.06:
                c = L
            elif t < 0.30:
                c = w
            elif t < 0.66:
                c = B
            elif t < 0.86:
                c = D
            else:
                c = K
            rect(x, y, x, y, c)

    # ---- 正面：暗筒壳 + 铜面 ----
    erows(CX, FY, RX, RY, 26, 46, D)
    erows(CX, FY, RX - 2, RY - 2, 28, 44, cu2)
    for y in range(29, 44):
        s = espan(CX, FY, RX - 2, RY - 2, y)
        if not s:
            continue
        if y <= 35:
            row(y, s[0] + 1, min(s[0] + 3, s[1] - 1), cu3)
        if y >= 37:
            row(y, max(s[1] - 3, s[0] + 1), s[1] - 1, cu1)

    # ---- 落料管 ----
    rect(21, 16, 27, 26, K)
    rect(21, 16, 21, 26, m)
    rect(27, 16, 27, 26, m)
    rect(22, 19, 26, 19, D)
    rect(22, 22, 26, 22, D)
    rect(22, 25, 26, 25, D)

    # ---- 舱门 ----
    erows(26, 36, 5, 4, 31, 41, K)
    erows(26, 36, 4, 3, 32, 40, L)
    erows(26, 36, 2.6, 2.0, 33, 39, K)
    erows(26, 36, 1.6, 1.2, 34, 38, D)
    row(34, 24, 25, w)

    # ---- 进气口：四周都要有闭合的黑圈，灰不能直接贴橙色 ----
    erows(17, 34, 3.4, 2.8, 30, 38, K)
    erows(17, 34, 2.0, 1.6, 32, 36, D)

    # ---- 门下横杆 ----
    rect(16, 42, 33, 42, w)
    rect(16, 43, 33, 43, m)


def draw_panel():
    """控制面板：机器左边伸出来的一块斜面板。

    形体：一块薄盒子，面板朝左上方，所以先画一小条顶面（受光，D），再画正面（黑）：
    正面左上角装着蓝绿色 LCD，下面是两个红按钮。
    """
    # 顶面（斜的，左低右高）
    poly([(3, 40), (13, 38), (13, 41), (3, 43)], D)
    rect(4, 40, 12, 40, m)

    # 正面
    rect(3, 42, 13, 53, K)
    rect(3, 42, 13, 42, m)
    rect(3, 53, 13, 53, K)
    rect(13, 42, 13, 53, m)

    # LCD：蓝绿底 + 两三颗读数亮点
    rect(5, 44, 11, 47, G)
    rect(5, 44, 11, 44, K)
    rect(5, 47, 11, 47, K)
    rect(6, 45, 7, 45, C)
    rect(9, 45, 10, 45, S)
    rect(6, 46, 6, 46, S)
    rect(9, 46, 9, 46, C)

    # 两个红按钮
    for bx in (6, 10):
        rect(bx, 50, bx + 1, 51, R)
        rect(bx, 50, bx + 1, 50, C)


def draw_tray():
    """冷却盘：照你指的那版——最外圈细黄铜、里面一圈钢、再里面深盘底、三片薄桨。"""
    CX, CY = 27.0, 49.0

    erows(CX, CY, 15.0, 7.0, 42, 56, br2)        # 黄铜外圈
    erows(CX, CY, 14.2, 6.4, 43, 55, br1)
    erows(CX, CY, 13.2, 6.0, 43, 55, B)          # 钢圈
    erows(CX, CY, 12.0, 5.4, 44, 54, L)
    erows(CX, CY, 11.0, 4.7, 44, 53, G)          # 盘内
    erows(CX, CY, 10.0, 4.0, 45, 52, D)

    # 盘内左上反光
    for y in (45, 46):
        s = espan(CX, CY, 9.0, 3.6, y)
        if s:
            row(y, s[0] + 1, min(s[0] + 6, s[1] - 1), L)

    # 三片薄桨 + 中心轴
    d.line([(27, 49), (37, 49)], fill=L + (255,), width=1)
    d.line([(27, 49), (21, 53)], fill=L + (255,), width=1)
    d.line([(27, 49), (21, 45)], fill=L + (255,), width=1)
    rect(26, 48, 28, 50, L)


def draw_base():
    """底座：一个黑色箱子，冷却盘坐在它上面。

    只露出一小条：前脸（K）、上沿一条接缝（m）、左右两侧各一条竖棱、底下两只脚。
    """
    rect(10, 50, 40, 61, K)
    rect(10, 50, 40, 50, m)          # 上沿接缝
    rect(10, 56, 40, 56, D)          # 中间一道横棱
    rect(10, 50, 10, 61, m)          # 左棱
    rect(40, 50, 40, 61, m)          # 右棱
    rect(12, 61, 16, 62, K)          # 左脚
    rect(34, 61, 38, 62, K)          # 右脚


PARTS = {
    "hopper": draw_hopper,
    "drum": draw_drum,
    "panel": draw_panel,
    "tray": draw_tray,
    "base": draw_base,
}

# 先画底座到最上层，保证遮挡关系
ORDER = ["base", "tray", "drum", "panel", "hopper"]


def outline():
    px = img.load()
    edge = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and px[nx, ny][3]:
                    edge.append((x, y))
                    break
    for x, y in edge:
        px[x, y] = E + (255,)


def background_alpha():
    px = img.load()
    for y in range(H):
        for x in range(W):
            if px[x, y][3] == 0:
                px[x, y] = (0, 0, 0, 3)


def report(tag):
    px = img.load()
    filled = [(x, y) for y in range(H) for x in range(W) if px[x, y][3] == 255]
    cols = len({px[t] for t in filled})
    xs = [t[0] for t in filled]
    ys = [t[1] for t in filled]
    print("[%s] %dx%d  colours %d  bbox x %d-%d y %d-%d"
          % (tag, W, H, cols, min(xs), max(xs), min(ys), max(ys)))


ap = argparse.ArgumentParser()
ap.add_argument("--only", default="", help="只画某个部件")
ap.add_argument("--x8", action="store_true")
a = ap.parse_args()

names = [a.only] if a.only else ORDER
for n in names:
    PARTS[n]()

outline()
background_alpha()

tag = a.only or "full"
if a.only:
    img.save(HERE / "art" / ("roaster_%s.png" % a.only))
    p = HERE / "art" / ("roaster_%s.png" % a.only)
    report(tag)
    img.resize((W * 8, H * 8), Image.NEAREST).save(p.with_name(p.stem + "_x8.png"))
else:
    img.save(OUT)
    report(tag)
if a.x8 and not a.only:
    img.resize((W * 8, H * 8), Image.NEAREST).save(OUT.with_name("cc_roaster_x8.png"))