# -*- coding: utf-8 -*-
"""32x48 磨豆机贴图，按部件分开画，一件一件对齐实物照片（art/ref_grinder_user.png）。

    python scripts\\draw_grinder.py --only lid --scale 12
    python scripts\\draw_grinder.py --scale 8

部件（自上而下）：木盖 lid / 风箱 bellows / 机身 body（含刻度环）/ 出粉口 chute / 接粉杯 cup / 底座 base
"""
import argparse
import pathlib

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parents[1]
OUT = HERE / "mod" / "Textures" / "Items" / "cc_grinder.png"

W, H = 32, 48
CX = 16.0

# 钢：沿用烘焙机那套，两台机器摆一起才像同一台游戏里的东西
E  = (0x00, 0x00, 0x00)   # 描边
D  = (0x3C, 0x41, 0x48)   # 铝 暗
B  = (0x5E, 0x65, 0x6C)   # 铝 中暗
L  = (0x8D, 0x95, 0x9C)   # 铝 中
w  = (0xB4, 0xBC, 0xC2)   # 铝 亮
hw = (0xD3, 0xDA, 0xE0)   # 铝 高光
# 风箱：黑胶，要留三档才看得出褶
K  = (0x17, 0x18, 0x1C)
X  = (0x26, 0x27, 0x2C)
x  = (0x3A, 0x3B, 0x42)
hs = (0x4F, 0x52, 0x5C)   # 黑胶的中调
hh = (0x63, 0x67, 0x74)   # 黑胶的反光（褶顶最亮那一条）
# 木：竹木盖 / 木桩
t1 = (0x7F, 0x64, 0x44)
t2 = (0xAE, 0x91, 0x71)
t3 = (0xD8, 0xC2, 0x9A)
t4 = (0xE6, 0xD6, 0xB6)
st = (0x6B, 0x4A, 0x33)   # 机身咖啡渍

# ---- 竖向分配（画完描边前）----
Y_LID      = 1     # 木盖
Y_BELLOWS  = 6     # 风箱（y6-y15）
Y_COLLAR   = 16    # 风箱下的银柱（y16-y17）
Y_DIAL     = 18    # 刻度环
Y_BODY     = 20    # 机身
Y_BODY_END = 33
Y_CUP      = 29    # 接粉杯口
Y_WOOD     = 37    # 木桩
Y_PLATE    = 41    # 银底盘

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


def erows(cx, cy, hw, hh, y0, y1, c):
    for y in range(y0, y1 + 1):
        s = espan(cx, cy, hw, hh, y)
        if s:
            row(y, s[0], s[1], c)


def rect(x0, y0, x1, y1, c):
    d.rectangle([x0, y0, x1, y1], fill=c + (255,))


def ell(x0, y0, x1, y1, c):
    d.ellipse([x0, y0, x1, y1], fill=c + (255,))


def poly(pts, c):
    d.polygon(pts, fill=c + (255,))


def spans(rows):
    """[(y, x0, x1), ...] 逐排填，用来手调椭圆弧（低角度看圆片时数学椭圆太尖）"""
    for y, x0, x1 in rows:
        row(y, x0, x1, None)


# =====================================================================
# 木盖：一块矮圆片（竹拼），俯视压扁
#   轮廓 = 顶面椭圆 ∪ 下移「厚度」的同一椭圆 → 宽 11,15,15,15,15,11
#   顶面椭圆自己只有 11,15,15,11；y4 两侧各剩 2 px 的侧面耳朵
# =====================================================================
LID_SIL = [(1, 12, 20), (2, 9, 23), (3, 9, 23), (4, 10, 22), (5, 11, 21)]
LID_TOP = [(1, 12, 20), (2, 9, 23), (3, 9, 23)]


def draw_lid():
    """先铺整块轮廓（侧面色），再把顶面椭圆盖上去；侧面只在「前下」露出来。

    顶面宽 11/15/15/11 —— 收尾那排要收窄，收不住就成一块方面包。
    """
    for y, x0, x1 in LID_SIL:
        row(y, x0, x1, t2)

    for y, x0, x1 in LID_TOP:
        row(y, x0, x1, t3)
    row(1, 12, 20, t4)                    # 后缘：斜对上方的光，最亮
    row(2, 9, 9, t4)                      # 左端受光（1 px，给多了成白块）
    row(3, 9, 9, t4)
    row(2, 23, 23, t2)                    # 右端背光
    row(3, 23, 23, t2)

    # ---- 侧面明细（y4 前脸 + y5 收口）----
    row(4, 10, 11, t3)                    # 侧面左侧还吃到光
    row(4, 21, 22, t1)                    # 右侧落进暗部
    row(5, 11, 12, t2)
    row(5, 13, 19, t1)                    # 底缘接触影



# =====================================================================
# 风箱：黑胶手风琴，压在木盖下面那摞「甜甜圈」
#   四道褶，每道两排：上排是受光的冠（比下面宽 2 px，所以轮廓是锯齿状）
#   光从左上：每排左端亮、右端落进暗部，沟里只剩一条微光
# =====================================================================



# (y, x0, x1, 类型)：3 道褶 × 3 排（褶顶亮 / 褶面中调 / 沟黑）
BELLOWS = [
    (6, 12, 20, "shadow"),
    (7, 10, 22, "crown_dim"), (8, 10, 22, "face_dim"),
    (9, 11, 21, "groove"),
    (10, 9, 23, "crown"), (11, 9, 23, "face"),
    (12, 11, 21, "groove"),
    (13, 9, 23, "crown"), (14, 9, 23, "face"),
    (15, 11, 21, "groove"),
    (16, 12, 20, "foot"),
]


def draw_bellows():
    for y, x0, x1, k in BELLOWS:
        if k == "shadow":
            row(y, x0, x1, K)
        elif k == "groove":
            row(y, x0, x1, K)
            row(y, x0, x0, X)
        elif k == "foot":
            row(y, x0, x1, x)
            row(y, x0, x0 + 2, hs)
        elif k == "crown_dim":           # 最上面一道褶，在木盖阴影里
            row(y, x0, x1, hs)
            row(y, x0 + 1, x0 + 4, hh)
            row(y, x1 - 1, x1, X)
        elif k == "face_dim":
            row(y, x0, x1, x)
            row(y, x0 + 1, x0 + 2, hs)
            row(y, x1 - 1, x1, X)
        elif k == "crown":               # 褶顶：整摞最亮的一条
            row(y, x0, x1, hs)
            row(y, x0 + 1, x0 + 6, hh)
            row(y, x1 - 1, x1, X)
        else:                            # 褶的肚子
            row(y, x0, x1, x)
            row(y, x0 + 1, x0 + 3, hs)
            row(y, x1 - 1, x1, X)


# =====================================================================
# 银柱：风箱和刻度环之间最细的一节（照片里只有机身宽度的 44%）
#   整台上半身全靠这一节跟机身分开，画粗了就变成一只桶
# =====================================================================
def draw_collar():
    for y in (17, 18):
        row(y, 12, 20, B)
    row(17, 12, 20, L)            # 顶面受光
    row(17, 12, 14, hw)
    row(18, 12, 12, D)            # 左缘转进暗部
    row(18, 20, 20, D)            # 右缘


# =====================================================================
# 刻度环：机身顶上一圈黑色阳极化铝，正面一圈白色细刻度
# =====================================================================
def draw_dial():
    row(19, 9, 23, K)
    row(20, 8, 24, K)             # 刻度这一排：上下都是黑，白点才不变成牙
    row(21, 8, 24, K)
    for x in range(10, 23, 2):
        rect(x, 20, x, 20, w)
    row(19, 9, 9, X)
    row(19, 23, 23, X)
    row(21, 8, 8, X)
    row(21, 9, 23, K)


# =====================================================================
# 机身：拉丝铝圆柱，19 宽
#   左边一条竖向高光（光从左上来），往右渐暗；右侧 1/3 是竖纹面板
#   机身前面有一圈咖啡渍（实物用得久了）
# =====================================================================
BODY_TOP, BODY_BOT = 22, 41
STAIN = [(10, 27), (9, 24), (21, 26), (20, 29), (12, 28)]


def draw_body():
    for y in range(BODY_TOP, BODY_BOT + 1):
        row(y, 7, 25, B)
        row(y, 7, 7, B)           # 左缘已经开始转走
        row(y, 8, 9, w)           # 主高光：圆柱上唯一正对光的窄带
        row(y, 10, 13, L)
        row(y, 14, 17, B)
        row(y, 18, 25, D)
        rect(25, y, 25, y, X)     # 最右缘
    # 右侧竖纹面板：暗底上一道道凸棱
    for y in range(BODY_TOP, BODY_BOT + 1):
        for x in (19, 21, 23):
            rect(x, y, x, y, L)
    row(BODY_TOP, 7, 25, D)       # 顶沿压进刻度环的影子里
    for x, y in STAIN:
        rect(x, y, x, y, st)


# =====================================================================
# 出粉口：一个装在机身正面的方盒子
#   上面是翻盖（比盒身宽一点，带个小缺口当抠手），中间是盒身，下面是下料嘴
#   盒子正对光，所以是整台机器上最亮的一块
# =====================================================================
def draw_chute():
    # 一圈暗底：盒子压在机身上，四周有阴影，否则和机身糊在一起
    for x0, y0, x1, y1 in ((12, 21, 20, 24), (11, 25, 21, 29), (13, 30, 19, 31), (14, 32, 18, 33)):
        rect(x0, y0, x1, y1, X)
    # 翻盖：比盒身窄，顶面斜着看到一条，正中开个抠手缺口
    rect(13, 22, 19, 24, L)
    row(22, 13, 19, B)
    rect(16, 22, 16, 22, K)
    row(24, 13, 19, B)
    # 盒身：全机最亮的一块，竖长方形
    rect(12, 25, 20, 29, w)
    rect(12, 25, 12, 29, L)
    rect(20, 25, 20, 29, B)
    row(25, 12, 20, B)             # 盖子投下来的一道影
    row(26, 13, 19, L)
    # 下料柱：收窄
    rect(14, 30, 18, 31, w)
    rect(14, 30, 14, 31, L)
    rect(18, 30, 18, 31, B)
    # 料嘴：口朝下，里面是暗的
    rect(15, 32, 17, 32, L)
    rect(16, 33, 16, 33, K)


# =====================================================================
# 接粉杯：叮叮杯，两个件——广口浅杯 + 杯里那把压粉锤
#   杯：口沿一圈薄唇，唇内是斜着往下的内壁，杯身 1/3 高处一道接缝，底下收出小圈足
#   锤：小球 + 细杆，球露在杯沿上方
# =====================================================================
def draw_cup():
    CX = 16.0
    # 杯子左右各一条暗影：杯和机身都是银的，没这两条就分不开
    for y in range(29, 39):
        rect(8, y, 8, y, D)
        rect(24, y, 24, y, D)
    # 杯身：几乎是直筒，只在底部收一点
    for y in range(34, 39):
        t = (y - 34) / 4.0
        hwid = 6.5 - t * 0.9
        x0, x1 = int(round(CX - hwid)), int(round(CX + hwid))
        row(y, x0, x1, w)
        row(y, x0, x0, hw)             # 左缘受光
        row(y, x1, x1, L)
    # 口沿：用「外圈减内圈」画环，唇才不会断成一截一截
    #   唇=抛光铝最亮的一圈，内壁略暗，杯底再亮回来（照片里杯子内部是反光的）
    for y in range(29, 35):
        so = espan(CX, 31.5, 7.4, 2.4, y)
        if not so:
            continue
        x0, x1 = so
        if x1 - x0 <= 3:                     # 最后一两排没有内腔，就是前唇
            row(y, x0, x1, hw)
            continue
        row(y, x0, x0, hw)                   # 唇：只有 1 px，粗了就成镜头
        row(y, x1, x1, hw)
        row(y, x0 + 1, x1 - 1, X if y <= 31 else B)   # 杯腔：远侧最暗，近侧见底
    row(35, 11, 21, hw)                      # 前唇最亮
    row(36, 11, 21, B)                       # 两件套的接缝
    row(38, 12, 20, L)                       # 圈足
    # 压粉锤：整支画出来（球 + 杆），居中，用亮色——暗腔里只有亮才看得出是什么
    row(30, 15, 16, hw)                # 球顶：最亮
    rect(17, 30, 17, 30, w)
    row(31, 15, 17, hw)
    rect(14, 31, 14, 31, w)
    rect(18, 31, 18, 31, L)
    row(32, 15, 17, L)                 # 球的底面，压一档才有球的样子
    rect(16, 32, 16, 32, w)            # 杆
    row(33, 14, 18, w)                 # 底盘：坐在杯底，露一圈边


    row(40, 12, 20, t1)                     # 杯子压在木桩上的影

# =====================================================================
# 木桩：杯子坐的木座，露出上沿和一圈柱身
# =====================================================================
def draw_wood():
    erows(16, 37.2, 7.2, 1.9, 35, 40, t3)      # 顶面：杯子坐进去，挡住中间
    rect(9, 37, 23, 42, t2)                    # 柱身
    rect(9, 37, 9, 42, t3)
    rect(23, 37, 23, 42, t1)
    row(42, 10, 22, t1)

# =====================================================================
# 底盘：一块圆形银盘，边缘一圈立起来的唇边
# =====================================================================
def draw_plate():
    erows(16, 43.5, 10.5, 2.6, 41, 46, B)     # 盘身
    erows(16, 43.5, 9.6, 2.1, 41, 45, L)      # 盘面
    erows(16, 43.5, 8.2, 1.5, 42, 45, B)      # 木桩四周的凹
    row(41, 9, 14, w)                         # 后缘高光
    row(46, 10, 22, D)                        # 前唇下沿


PARTS = {
    "lid": draw_lid,
    "cup": draw_cup,
    "wood": draw_wood,
    "base": draw_plate,
    "chute": draw_chute,
    "body": draw_body,
    "collar": draw_collar,
    "dial": draw_dial,
    "bellows": draw_bellows,
}

# 遮挡：底盘最里面，往上依次木桩、机身、刻度环、出粉口、接粉杯、银柱、风箱、木盖
ORDER = ["base", "body", "wood", "dial", "chute", "cup", "collar", "bellows", "lid"]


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


def dump():
    px = img.load()
    for y in range(H):
        line = ""
        for x in range(W):
            a = px[x, y][3]
            line += "." if a == 0 else ("#" if px[x, y][:3] == E else "o")
        print("%2d %s" % (y, line))


ap = argparse.ArgumentParser()
ap.add_argument("--only", default="")
ap.add_argument("--scale", type=int, default=8)
ap.add_argument("--dump", action="store_true")
a = ap.parse_args()

names = [n for n in ORDER if n in a.only.split(",")] if a.only else ORDER
for n in names:
    PARTS[n]()

outline()

tag = a.only or "full"
print(tag)
report(tag)
if a.dump:
    dump()
if a.only:
    p = HERE / "art" / ("grinder_%s.png" % a.only.replace(",", "+"))
    img.save(p)
    img.resize((W * a.scale, H * a.scale), Image.NEAREST).save(p.with_name(p.stem + "_x%d.png" % a.scale))
else:
    background_alpha()
    img.save(OUT)
    img.resize((W * a.scale, H * a.scale), Image.NEAREST).save(OUT.with_name("cc_grinder_x%d.png" % a.scale))
