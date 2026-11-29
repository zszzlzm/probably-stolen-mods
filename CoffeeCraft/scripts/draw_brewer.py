# -*- coding: utf-8 -*-
"""48x64 咖啡机贴图，按部件分开画，一件一件对齐实物照片（art/ref_brewer_user.png）。

    python scripts\draw_brewer.py --only tank --scale 8
    python scripts\draw_brewer.py --scale 8

部件（自上而下）：水箱 tank / 面板 panel（含按键）/ 冲煮头 head / 手柄 portafilter /
                  表盘+旋钮 gauge / 蒸汽棒 wand / 接水盘 drip / 底盘 base
"""
import argparse
import pathlib

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parents[1]
OUT = HERE / "mod" / "Textures" / "Items" / "cc_brewer.png"

W, H = 48, 64
CX = 23.5          # 机身 x2..45 的中心就是 23.5，别用 24

E  = (0x00, 0x00, 0x00)
# 奶油色机壳（照片里是米白/象牙）
cr1 = (0xEE, 0xE7, 0xD6)
cr2 = (0xDA, 0xD0, 0xB9)
cr3 = (0xC0, 0xB4, 0x9A)
cr4 = (0x9A, 0x8F, 0x78)
# 镀铬：高光到死黑五档，镜面不这么拆就没有金属感
ck0 = (0xF4, 0xF6, 0xF6)
ck1 = (0xC6, 0xCD, 0xD0)
ck2 = (0x8B, 0x95, 0x9A)
ck3 = (0x56, 0x60, 0x66)
ck4 = (0x2E, 0x36, 0x3A)
# 黑塑胶：手柄、旋钮、胶套
bk1 = (0x1B, 0x1C, 0x1F)
bk2 = (0x33, 0x35, 0x39)
# 水箱的玻璃/水
gl = (0xD3, 0xDD, 0xDA)
gl2 = (0xAD, 0xBB, 0xB9)

# ---- 竖向分配（画完描边前）----
Y_TANK      = (2, 12)
Y_PANEL     = (13, 23)
Y_HEAD      = (24, 44)
Y_DRIP      = (45, 55)
Y_BASE      = (56, 59)

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def espan(cx, cy, hw, hh, y):
    t = (y - cy) / hh
    if abs(t) > 1:
        return None
    dx = hw * (1 - t * t) ** 0.5
    return int(round(cx - dx)), int(round(cx + dx))


def row(y, x0, x1, c):
    d.line([(x0, y), (x1, y)], fill=c + (255,))


def rect(x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y1], fill=c + (255,))


def ell(x0, y0, x1, y1, c):
    d.ellipse([x0, y0, x1, y1], fill=c + (255,))


def erows(cx, cy, hw, hh, y0, y1, c):
    for y in range(y0, y1 + 1):
        s = espan(cx, cy, hw, hh, y)
        if s:
            row(y, s[0], s[1], c)


# =====================================================================
# 水箱：一块透明的亚克力方箱，横跨整个顶部，两侧是机壳立起来的「耳朵」
#   箱体内部不是空的：透过去能看见后壁和反光，所以画成浅灰绿 + 一条斜高光
#   顶面一直条边线（俯角下能看见一点点箱口），中间一个金属提手
# =====================================================================
def draw_tank():
    # 两侧「耳朵」：机壳的侧板立到顶上的那一截，先画，水箱压在上面


    # 水箱：透明亚克力，透过去看得见后壁，所以是浅灰绿而不是白
    rect(6, 2, 41, 11, gl)
    rect(6, 2, 41, 2, gl2)                 # 箱口（俯视看到的一线厚度）
    rect(6, 3, 41, 9, gl)
    rect(6, 10, 41, 11, gl2)               # 箱底的水色
    rect(6, 3, 6, 11, gl2)                 # 左壁
    rect(41, 3, 41, 11, gl2)               # 右壁
    # 亚克力的反光：一道从左下往右上的斜光 + 右端一条竖光
    for i, y in enumerate(range(7, 2, -1)):
        x = 9 + i
        if 7 <= x <= 40:
            rect(x, y, x + 1, y, ck0)

    # 前面那道钢横挡：照片里水箱前面横着一根不锈钢杆
    row(8, 6, 41, ck1)
    row(8, 7, 12, ck0)
    row(9, 6, 41, ck2)
    # 提手：金属 U 形，压在水箱口上
    rect(21, 0, 26, 1, ck2)
    rect(21, 1, 21, 2, ck2)
    rect(26, 1, 26, 2, ck2)
    row(0, 22, 25, ck0)



# =====================================================================
# 前面板：奶油色机壳正面，略往前倾；上沿一排 5 个圆按键
#   按键是镀铬圈 + 深色键面，直径 4 px —— 再小就只剩几个黑点
# =====================================================================
def draw_panel():
    # 两根侧墙：从顶上一直落到地，是整台机器最外侧的东西
    for x0 in (2, 42):
        rect(x0, 2, x0 + 3, 58, cr2)
        rect(x0, 3, x0 + 3, 57, cr1)
        rect(x0, 2, x0 + 3, 2, cr1)        # 顶上受光
        rect(x0, 3, x0 + 3, 57, cr2)
        rect(x0 + 3, 3, x0 + 3, 57, cr3)   # 内侧转暗
    rect(2, 3, 2, 57, cr1)
    rect(45, 3, 45, 57, cr3)

    # 正面：整块奶油色面板，从上沿一直落到接水盘
    rect(6, 13, 41, 59, cr1)
    rect(6, 13, 41, 13, cr2)           # 和水箱接缝的一道影
    rect(6, 14, 41, 30, cr1)
    rect(6, 31, 41, 59, cr2)           # 下半段开始背光，暗一档
    rect(6, 13, 6, 59, cr2)            # 左缘
    rect(41, 13, 41, 59, cr3)          # 右缘
    rect(7, 13, 8, 46, cr1)            # 左缘内侧的反光
    # 一排 5 个按键：镀铬圈 + 深色键面，4 px 直径
    for bx in (12, 17, 22, 27, 32):
        ell(bx, 15, bx + 3, 18, ck2)
        ell(bx + 1, 16, bx + 2, 17, bk1)
        rect(bx + 1, 16, bx + 1, 16, ck1)


# =====================================================================
# 冲煮头：一个巨大的镀铬圆鼓，正面几乎全是镜面反射
#   形体是竖着的圆柱：左边一条白热高光、中间过渡、右缘压死黑
#   顶面是圆的（能看见三个闷头螺丝），下半截有一圈不锈钢箍
# =====================================================================
def draw_head():
    X0, X1 = 14, 32          # 19 宽：机身竖向被压了 1.3 倍，鼓面得加宽才不显瘦
    # 主体：镜子不做渐变，做四段反射——
    #   亮（映窗）→ 过渡 → 一条死黑（映屋子）→ 右缘再亮一下
    for y in range(23, 42):
        row(y, X0, X1, ck1)
        row(y, X0, X0, ck2)
        row(y, X0 + 1, X0 + 3, ck0)    # 白热高光
        row(y, X0 + 4, X0 + 6, ck1)
        row(y, X0 + 7, X0 + 8, ck3)    # 中间那条黑反射只留 2 px，宽了就成了黑条
        row(y, X0 + 9, X0 + 12, ck2)
        row(y, X0 + 13, X0 + 15, ck1)
        row(y, X0 + 16, X0 + 17, ck2)
        row(y, X1, X1, ck4)
    # 顶面：俯视看到的一个椭圆盖子，上面三个闷头
    erows(23.5, 20.5, 9.5, 2.6, 18, 23, ck1)
    erows(23.5, 20.5, 8.4, 2.0, 19, 22, ck2)
    row(18, 17, 30, ck0)
    for mx in (17, 22, 27):
        rect(mx, 19, mx + 1, 19, ck4)
        rect(mx, 20, mx + 1, 20, ck1)
    # 腰箍：下半截一圈不锈钢条
    row(33, X0, X1, ck0)
    row(34, X0, X1, ck2)
    row(35, X0, X1, ck1)
    # 底下那截看不到（这个俯角下被机身挡住），只给一道接触影就收边
    row(41, X0, X1, ck3)
    row(42, X0 + 2, X1 - 2, ck4)


# =====================================================================
# 左压力表 + 右旋钮：两个圆盘嵌在面板上，一左一右
# =====================================================================
def draw_gauge():
    # 左：压力表（镀铬圈 + 黑面 + 白针 + 下沿一点红）
    ell(6, 26, 14, 34, ck1)
    ell(7, 27, 13, 33, bk1)
    rect(8, 32, 9, 32, (0xA8, 0x3A, 0x30))   # 表盘下沿的红区，只给两个点
    rect(10, 29, 10, 31, ck0)                # 指针
    rect(9, 30, 10, 30, ck2)
    # 右：黑色旋钮，银边
    ell(32, 26, 40, 34, ck1)
    ell(33, 27, 39, 33, bk1)
    row(27, 35, 37, bk2)
    rect(33, 30, 33, 31, ck2)


# =====================================================================
# 手柄（portafilter）：冲煮头下面挂的三通 + 一根朝左下方伸的黑色长柄
# =====================================================================
def draw_portafilter():
    # 三通：镀铬的一节
    rect(19, 42, 28, 45, ck2)
    rect(19, 42, 19, 45, ck1)
    rect(28, 42, 28, 45, ck4)
    row(42, 20, 27, ck0)
    row(45, 20, 27, ck3)
    # 长柄：从三通往左下，3 px 粗
    for i in range(15):
        x = 24 - i
        y = 46 + i
        if i < 3:
            rect(x - 1, y, x + 1, y, ck2)
        else:
            rect(x - 1, y, x, y, bk1)
            rect(x - 1, y, x - 1, y, bk2)   # 柄的左上一条反光
    rect(7, 59, 11, 61, bk1)           # 柄尾
    row(59, 8, 10, bk2)

# =====================================================================
# 两根竖杆：左边蒸汽棒、右边热水口，中段都套着黑色胶套
# =====================================================================
def draw_wand():
    for x0 in (11, 33):
        rect(x0, 29, x0 + 1, 33, ck1)   # 上段：钢
        rect(x0, 29, x0, 33, ck0)
        rect(x0, 34, x0 + 1, 39, bk1)   # 胶套
        rect(x0, 34, x0, 39, bk2)
        rect(x0, 40, x0 + 1, 46, ck2)   # 下段：钢
        rect(x0, 40, x0, 46, ck1)
        ell(x0 - 1, 46, x0 + 2, 49, ck1)  # 头
    row(29, 11, 12, ck0)
    row(29, 33, 34, ck0)

# =====================================================================
# 接水盘：一块不锈钢格栅，横条一条亮一条暗
# =====================================================================
def draw_drip():
    """接水盘：托盘嵌在一个凹槽里，格栅是一根根横杆，前面一道镜面唇边。

    照片里横杆有二十来根，48 px 宽时只能给 5 根——但「一根亮一根暗」的
    节奏必须留着，少了这个节奏就不像格栅。
    """
    # 托盘左右不留黑边，上下各只留一行暗缝
    row(45, 7, 40, ck4)
    for y in range(46, 56):
        c = ck1 if y % 2 == 0 else ck4
        rect(7, y, 40, y, c)
    # 前面那道镜面唇边：一根圆柱——上沿暗、中间一条白热、下沿再暗回去
    rect(6, 56, 41, 59, ck2)
    row(56, 7, 40, ck3)
    row(57, 7, 40, ck0)
    row(58, 7, 40, ck1)
    row(59, 7, 40, ck2)

# =====================================================================
# 底座：一条镀铬的裙边，最下面一道暗边
# =====================================================================
def draw_base():
    rect(4, 60, 43, 62, ck2)
    row(60, 5, 42, ck1)
    row(61, 5, 42, ck3)
    row(62, 6, 41, ck4)

PARTS = {
    "tank": draw_tank,
    "drip": draw_drip,
    "base": draw_base,
    "gauge": draw_gauge,
    "panel": draw_panel,
    "head": draw_head,
}

# 手柄和两根竖杆不画：游戏里没用途，实物上也是跟机器分开的两件东西
ORDER = ["base", "panel", "gauge", "head", "drip", "tank"]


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
ap.add_argument("--only", default="")
ap.add_argument("--scale", type=int, default=8)
a = ap.parse_args()

names = [n for n in ORDER if n in a.only.split(",")] if a.only else ORDER
for n in names:
    PARTS[n]()

outline()

tag = a.only or "full"
report(tag)
if a.only:
    p = HERE / "art" / ("brewer_%s.png" % a.only.replace(",", "+"))
    img.save(p)
    img.resize((W * a.scale, H * a.scale), Image.NEAREST).save(p.with_name(p.stem + "_x%d.png" % a.scale))
else:
    background_alpha()
    img.save(OUT)
    img.resize((W * a.scale, H * a.scale), Image.NEAREST).save(OUT.with_name("cc_brewer_x%d.png" % a.scale))
