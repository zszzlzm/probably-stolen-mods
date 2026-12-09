"""生成「水培芦苇保留有机废物模组」的两张贴图（纯手排像素，不调模型）。

    python scripts/gen_icon.py

产出（定稿，进 mod/）：
  mod/Textures/Items/hmf_module.png   16x64  模块物品图（和原版 farm_module_l6 同尺寸/同构造语言）
  mod/Textures/Items/hmf_card.png     36x36  研究网络解锁图标（同一套青蓝骨架，槽位 72x72 正好 2x）

草稿（refs/，可随时删）：两张图的 8 倍放大，方便肉眼检查。

构造照 docs/SPRITES.md：1 px 外描边 #292234、左上光源、无抗锯齿（alpha 只有 0/255）。
色数按类别：模块 12–14 色（原版 farm_module_l5–l8 实测 12–14；本图 13 总色 / 12 实色）。
和原版模块的差别只在身份色：原版是绿板，这里是青蓝板 + 青端盖，避开原版绿系。
"""
import pathlib

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "mod" / "Textures" / "Items"
DRAFT = ROOT / "refs" / "icon"

# ---- 模块（16x64）专用色板 ------------------------------------------------
# 原版那几张不是"滤网"，是**电路板**：
#   x2-x3 的黄铜点   = 板边的镀金触点（金手指）
#   x4-x8 的亮色线   = 绿油下面的铜走线（l6 是绿油绿、l8 是裸露的橙铜）
#   x10-x13 那条实心 = 模块右端的塑料端盖（l6 绿 / l7 红 / l8 暗紫）
# 骨架（744px 轮廓）五张完全一致，74% 的像素恒定，换的只有"走线填充色"和"端盖色"。
# 这里保留骨架与金手指，板材换成青蓝（水/矿物），端盖用更亮的青，避开原版绿系。
MK = (41, 34, 52, 255)      # #292234 外描边（= 原版）
MF = (187, 145, 101, 255)   # #bb9165 镀金触点 / 焊盘（原版 G，裸露的铜，受光面）
MG = (204, 185, 135, 255)   # #ccb987 触点受光（原版 g，只用在底部 4 枚的收口）
MO = (178, 107, 78, 255)    # #b26b4e 触点背光（原版 o，只出现在 y6 两格 / y8、y50 右格）
MW = (196, 196, 176, 255)   # #c4c4b0 元件的引脚/焊端（原版 w）。米白是焊锡色，
                            # 和走线（亮青）、金手指（铜金）都不是一路，不能并进走线色。
MU = (18, 44, 51, 255)      # #122c33 元件落地影（原版 u）：元件本体再暗一档，垫在最底行
MR = (149, 92, 75, 255)     # #955c4b 元件体内的标记点（原版 r）：暖棕，全图唯一的暖暗色
MM = (47, 107, 120, 255)    # #2f6b78 板面（阻焊层，青蓝）。亮度 91，是按原版的三档间距
                            # 反推的：原件 板面102/元件62/走线158，间距 39 与 56；
                            # 这里 91-52=39、145-91=54，两档间距和原版一致，
                            # 元件才会像原版那样"陷进板面"，而不是只暗一点点。
MT = (27, 61, 70, 255)      # #1b3d46 板面暗档：走线间隙 / 芯片底影 / 触点缝
ML = (95, 165, 173, 255)    # #5fa5ad 铜走线（阻焊层下的铜，同色系提亮）
MP = (61, 143, 160, 255)    # #3d8fa0 端盖主色（青）—— 整张图的身份色。亮度 120，
                            # 比板面(91)高一档：原版 l6 的端盖和板面同色，右端糊成一片，
                            # l8 换成暗紫后才看得出"右缘有一条独立的板"，所以这里必须拉开。
MH = (120, 194, 207, 255)   # #78c2cf 端盖高光。亮度 174，比走线(145)还高一档 ——
                            # 原版端盖高光和走线同色，塑料壳的反射面跟着走线一起读成"线"；
                            # 单开一档才读得出"壳面反光"。这是第 12 色，原版没有。
# 两处并色，为了腾出 MG/MO 两格还给金手指的三档明暗（原版就是三档：G/g/o）：
#   端盖受光边 #4fa3b0 并入走线 ML —— 原版端盖受光边和板面走线本来就是同一个亮色 L；
#   芯片本体 #1b1e24 并入描边 MK —— 两者色差 (21,4,18)，肉眼分不出，且芯片不贴外缘。

# 骨架：原版五张 16x64 模块完全一致的轮廓。
# 本体占 x1-x14 / y5-y58，上留 4 行、下留 5 行、x0 与 x15 整列透明。
# 左边 x1 是直边；右上、右下各 3 级台阶（宽 11 -> 12 -> 13 -> 14，反之亦然）。
MODULE_ROWS = {5: (1, 11), 6: (1, 12), 7: (1, 13),
               56: (1, 13), 57: (1, 12), 58: (1, 11)}
for _y in range(8, 56):
    MODULE_ROWS[_y] = (1, 14)

# 36x36 卡的 20x32 本体轮廓：右上/右下各 3 级台阶，和 16x64 模块同一套切角。
# 画布 36x36，四周留透明；网络槽 72x72，整数 2x，不出现 1.5x 的粗细不匀。
CARD_SIZE = 36
CARD_BODY_W, CARD_BODY_H = 20, 32
CARD_OX, CARD_OY = (CARD_SIZE - CARD_BODY_W) // 2, 2
CARD_ROWS = {0: 16, 1: 17, 2: 18, 29: 18, 30: 17, 31: 16}
for _y in range(3, 29):
    CARD_ROWS[_y] = 19

# 纹理颗粒尺寸 (宽, 高)。1 = 逐像素（会读成噪点）；2 = 2x2 小块（接近原版的
# 「细碎填充物」）。只是给调参用的，正式出图是 (2, 2)。
TEXTURE_CELL = (2, 2)


def _blank(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def build_module():
    """16x64 模块：照原版 farm_module_l6 的骨架，内部换成青蓝的「滤网 + 结晶」。

    列分区（和原版逐列对齐）：
        x1 描边 | x2-x3 齿列 | x4-x8 滤网 5px | x9 隔断 | x10-x13 色板 4px | x14 描边
    行分区：y5 顶横档(11) / y6-7 右上台阶 / y8-55 主体(14) / y56-57 右下台阶 / y58 底横档(11)

    为什么不自造结构：原版五张 16x64 模块逐像素比，74% 的像素是完全一致的，
    差异全部是「换色」。这套骨架就是原版的模具，照着套才会被认成一族。
    """
    img = _blank(16, 64)
    px = img.load()

    def inside(x, y):
        r = MODULE_ROWS.get(y)
        return r is not None and r[0] <= x <= r[1]

    # 1) 描边：轮廓边界一律 #292234（顶/底横档整行都是描边）
    for y, r in MODULE_ROWS.items():
        for x in range(r[0], r[1] + 1):
            if (x == r[0] or x == r[1]
                    or not inside(x, y - 1) or not inside(x, y + 1)):
                px[x, y] = MK

    # 2) 内部：按列分区铺色
    #    板面先铺阻焊，再画铜走线（阻焊下的铜 = 同色系提亮）、金手指、芯片、焊盘。
    for y in range(6, 58):
        r = MODULE_ROWS[y]
        lo, hi = r[0] + 1, r[1] - 1          # 去掉左右描边，只填内部
        for x in range(lo, hi + 1):
            px[x, y] = MM

    # ---- 元件：照原版 farm_module_l6 的六颗，位置和尺寸逐格对齐 ---------------
    # 原版布线区里"换色的那批像素"就是元件本体（五张同位置、只换色），共六颗：
    #   x7-8/y7-8   2x2                    小方块，无引脚
    #   x5-7/y14-18 3x5  + 左侧 x4 三枚引脚（y14/16/18）   ← 带引脚
    #   x4-6/y22-27 3x6                    最长的一颗，体内一点标记、底行压暗当落地影
    #   x6-7/y37-38 2x2                    小方块
    #   x4-5/y44-48 2x5  + 右侧 x6 两枚引脚（y45/47）      ← 带引脚
    #   x4-6/y52-53 3x2  + 下方 y54 两枚焊点
    # 色：本体 MT（= 原版 e，原版本体和走线间隙本来就同色）；引脚 ML（= 原版 w 米白）；
    #     焊点 MF（= 原版 G 金）。引脚比本体亮一档，才读得出"从本体伸出来"。
    PARTS = [(7, 7, 2, 2), (5, 14, 3, 5), (4, 22, 3, 6),
             (6, 37, 2, 2), (4, 44, 2, 5), (4, 52, 3, 2)]
    PINS = [(4, 14), (4, 16), (4, 18), (6, 45), (6, 47)]
    PADS = [(4, 54), (6, 54), (8, 11), (8, 13)]

    blocked = set()
    for (x0, y0, w, h) in PARTS:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                blocked.add((x, y))
                px[x, y] = MT
    px[5, 26] = MR                      # 最长那颗体内的标记点（原版 r）
    for x in (4, 5, 6):
        px[x, 27] = MU                  # 底行压暗，读成贴着板面的落地影（原版 u）
    for (x, y) in PINS:
        blocked.add((x, y))
        px[x, y] = MW                   # 引脚是焊端，用原版的米白 #c4c4b0，不是走线色
    # 焊点不进 blocked：原版的过孔本来就压在走线端头上，走线要先过去、焊点最后盖上。

    # ---- 走线：在元件之间自动绕线（直角、少拐弯），两条并行 -------------------
    import heapq

    def walkable(x, y):
        if y not in MODULE_ROWS:
            return False
        r = MODULE_ROWS[y]
        return r[0] < x < r[1] and 4 <= x <= 8

    def route(start, goal, turn_cost, taken, avoid_cost):
        """Dijkstra，只走直角；拐弯和踩到已有走线都额外计费 → 出来是横平竖直的布线。"""
        best, prev = {}, {}
        pq = [(0, start[0], start[1], 4)]        # (代价, x, y, 上次方向)
        while pq:
            c, x, y, d = heapq.heappop(pq)
            key = (x, y, d)
            if key in best and best[key] <= c:
                continue
            best[key] = c
            if (x, y) == goal:
                path, k = [(x, y)], key
                while k in prev:
                    k = prev[k]
                    path.append((k[0], k[1]))
                return path[::-1]
            for nd, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
                nx, ny = x + dx, y + dy
                if not walkable(nx, ny) or (nx, ny) in blocked:
                    continue
                step = 1 + (0 if nd == d else turn_cost)
                if (nx, ny) in taken:
                    step += avoid_cost
                nk = (nx, ny, nd)
                if nk in best and best[nk] <= c + step:
                    continue
                prev.setdefault(nk, key)
                heapq.heappush(pq, (c + step, nx, ny, nd))
        return None

    taken = set()

    def chain(points, turn_cost, avoid_cost):
        """按途经点逐段求路，拼成一条蛇形走线。"""
        full = []
        for a, b in zip(points, points[1:]):
            seg = route(a, b, turn_cost, taken, avoid_cost)
            if not seg:
                return None
            full += seg if not full else seg[1:]
        return full

    # 主走线：一条蛇形，途经点全落在"整行无元件"的空行，幅度只到 x5（整行 5 格全亮
    # 会读成横条纹，原版最长的横穿也只有 3 格）。两条并行会把布线区占到 55%，
    # 原版是 37%，所以只留一条主干，密度靠下面的短支线补。
    TRACES = (
        [(8, 6), (8, 13), (5, 19), (8, 29), (5, 40), (8, 56)],
    )
    for pts in TRACES:
        path = chain(pts, 2, 8)
        if not path:
            continue
        for (x, y) in path:
            px[x, y] = ML
        taken |= set(path)

    # 短支线：3 格一条，散在空行里，让布线区不至于只剩一根主干
    for (y, x0, x1) in ((10, 4, 6), (21, 4, 6), (34, 4, 6), (41, 5, 7), (49, 4, 6)):
        if y not in MODULE_ROWS:
            continue
        r = MODULE_ROWS[y]
        for x in range(x0, x1 + 1):
            if r[0] < x < r[1] and (x, y) not in blocked:
                px[x, y] = ML

    # 焊点最后盖：压在走线上，读成"走线端头的过孔"
    for (x, y) in PADS:
        if y in MODULE_ROWS and MODULE_ROWS[y][0] < x < MODULE_ROWS[y][1]:
            px[x, y] = MF

    # 金手指（板边触点列 x2-x3）：逐枚照抄原版 farm_module_l6 的排布——
    #   y6 起每 2 行一枚，一直排到 y56（紧贴上下横档），共 26 枚。
    #   三档明暗也和原版对齐，不是单色：
    #     y6 两格都是背光 MO（第一枚整枚压在顶横档的阴影里）
    #     y8 / y50 左格受光 MF、右格背光 MO（侧壁转过去的那一格）
    #     y10-y48 两格全受光 MF
    #     y52 左格高光 MG、右格 MF；y54 / y56 两格全高光 MG（底部收口渐亮）
    PIN_ROWS = {6: (MO, MO), 8: (MF, MO), 50: (MF, MO),
                52: (MG, MF), 54: (MG, MG), 56: (MG, MG)}
    for y in range(6, 57):
        r = MODULE_ROWS[y]
        for x in (2, 3):
            if not (r[0] < x < r[1]):
                continue
            if y % 2 == 0:
                px[x, y] = PIN_ROWS.get(y, (MF, MF))[x - 2]
            else:
                px[x, y] = MT           # 触点之间的缝：板面暗档，不是黑

    # 隔断 x9：板面与端盖之间的缝
    for y in range(6, 58):
        r = MODULE_ROWS[y]
        if r[0] < 9 < r[1]:
            px[9, y] = MT

    # 端盖 x10-x13：塑料壳。**不是**一条通亮的边，是一块素色壳 + 几段高光 + 底部倒角。
    # 明暗位置逐格照抄原版 farm_module_l6（原版 c/L/t 三档 → 这里 MP/ML/MM）：
    #   主体       x10-x13 全铺 MP（塑料壳平面）
    #   右缘高光   x13 的 y33-y40 与 y44-y53 两段（中间 y41-y43 断开，原版如此）
    #   左缘受光   x10 只有下半段 y46-y56 亮，上半段是素色 —— 这是原版最容易被漏掉的一笔
    #   底部倒角   y54 起沿右下台阶向内推进的暗部（竖直面亮 L、水平面暗 t）
    ENDCAP_LIGHT = ({(13, y) for y in range(33, 41)} | {(13, y) for y in range(44, 54)}
                    | {(10, y) for y in range(46, 57)}
                    | {(12, 54), (11, 55)})
    ENDCAP_DARK = ({(13, 54), (13, 55), (12, 55), (12, 56), (11, 56), (11, 57), (10, 57)})
    for y in range(6, 58):
        r = MODULE_ROWS[y]
        for x in (10, 11, 12, 13):
            if not (r[0] < x < r[1]):
                continue
            if (x, y) in ENDCAP_LIGHT:
                px[x, y] = MH          # 受光面（壳面反光，比走线再亮一档）
            elif (x, y) in ENDCAP_DARK:
                px[x, y] = MM          # 台阶倒角的水平面（暗一档，复用板面主色）
            else:
                px[x, y] = MP          # 塑料壳平面

    return img


def build_card():
    """36x36 解锁图标：把 16x64 模块的骨架/金手指/青蓝色板压成 20x32 的竖版。

    为什么不直接缩 16x64：16x64 缩到 32 高只剩 8 宽，金手指会糊成一条黄线；
    这里按同一套列分区重新排：x1-x2 金手指 / x3 阴影 / x4-x13 板面 /
    x14 隔断 / x15-x18 端盖，右端保留 3 级台阶。72x72 槽位正好 2x。
    """
    img = _blank(CARD_SIZE, CARD_SIZE)
    px = img.load()

    def right(y):
        return CARD_ROWS[y]

    # 本体：先铺板面，再画元件、走线、端盖；描边最后统一压一遍。
    for y, edge in CARD_ROWS.items():
        for x in range(edge + 1):
            gx, gy = CARD_OX + x, CARD_OY + y
            if x == 0 or x == edge or y == 0 or y == CARD_BODY_H - 1:
                px[gx, gy] = MK
            elif x <= 2:
                px[gx, gy] = MF if y % 2 == 0 else MT
            elif x == 3:
                px[gx, gy] = MT          # 针脚与板面之间的阴影
            elif x <= 13:
                px[gx, gy] = MM
            elif x == 14:
                px[gx, gy] = MT          # 板面 / 端盖隔断
            elif x == 15:
                px[gx, gy] = MM          # 端盖内侧暗边
            else:
                px[gx, gy] = MP          # 端盖壳面 x16-x18

    # 四颗元件，位置照 16x64 模块的疏密重新排；底行压暗当落地影。
    for x0, y0, w, h in ((5, 4, 3, 5), (8, 12, 3, 4), (4, 22, 3, 5), (9, 25, 2, 2)):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if 1 <= x < right(y):
                    px[CARD_OX + x, CARD_OY + y] = MT
    px[CARD_OX + 9, CARD_OY + 13] = MR
    for x in (4, 5, 6):
        px[CARD_OX + x, CARD_OY + 26] = MU
    for x, y in ((4, 5), (4, 7), (7, 23), (7, 25), (7, 13)):
        px[CARD_OX + x, CARD_OY + y] = MW
    for x, y in ((3, 10), (11, 3), (11, 16), (7, 28), (10, 29)):
        if x < right(y):
            px[CARD_OX + x, CARD_OY + y] = MF

    # 一条蛇形主走线 + 几段短支线；只走直角，和模块的布线语言一致。
    trace = [(11, y) for y in range(3, 8)]
    trace += [(10, 8), (10, 9), (10, 10), (10, 11),
              (11, 12), (11, 13), (11, 14), (11, 15), (11, 16), (11, 17),
              (11, 18), (11, 19), (10, 20), (10, 21), (10, 22), (10, 23),
              (10, 24), (10, 25), (10, 26), (10, 27), (11, 28)]
    for x, y in trace:
        if x < right(y) - 1:
            px[CARD_OX + x, CARD_OY + y] = ML
    for x, y in ((3, 6), (4, 6), (4, 18), (5, 18), (6, 18),
                 (3, 19), (7, 27), (8, 27), (9, 27)):
        if x < right(y) - 1:
            px[CARD_OX + x, CARD_OY + y] = ML

    # 端盖：右缘两段高光 + 左缘下半段受光，底部台阶压暗。
    for y in range(10, 17):
        if 18 < right(y):
            px[CARD_OX + 18, CARD_OY + y] = MH
    for y in range(20, 28):
        if 18 < right(y):
            px[CARD_OX + 18, CARD_OY + y] = MH
    for y in range(25, 31):
        if 15 < right(y):
            px[CARD_OX + 15, CARD_OY + y] = ML
    for x, y in ((17, 29), (16, 30)):
        px[CARD_OX + x, CARD_OY + y] = MM

    # 首尾两枚金手指压暗/提亮，和模块的上下收口一致。
    for y in (2, 30):
        for x in (1, 2):
            px[CARD_OX + x, CARD_OY + y] = MG if y == 30 else MO

    # 最后再压一遍外轮廓，保证台阶边不被元件/走线吃掉。
    for y, edge in CARD_ROWS.items():
        for x in (0, edge):
            px[CARD_OX + x, CARD_OY + y] = MK
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DRAFT.mkdir(parents=True, exist_ok=True)

    module = build_module()
    card = build_card()

    module.save(OUT / "hmf_module.png")
    card.save(OUT / "hmf_card.png")

    module.resize((module.width * 8, module.height * 8), Image.NEAREST).save(DRAFT / "hmf_module_x8.png")
    card.resize((card.width * 8, card.height * 8), Image.NEAREST).save(DRAFT / "hmf_card_x8.png")

    for name, im in (("hmf_module", module), ("hmf_card", card)):
        colors = {p for p in im.getdata() if p[3] > 0}
        print(f"{name}: {im.size} {len(colors)} colors")


if __name__ == "__main__":
    main()
