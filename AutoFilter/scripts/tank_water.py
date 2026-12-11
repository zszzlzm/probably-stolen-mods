"""给左罐灌水：从原版最大水位水贴图（water_container4/xl_blue_100）的「边内」截一块。

那张贴图的结构（逐行量过）：
    y15-y17   波浪顶边（左右有缺口，alpha 不满）
    y18-y19   纯白  ← 这是贴图的**边**，不是水面线
    y20-y21   米黄
    y22       纯白
    y23       米黄高光
    y24-y25   纯白
    y26-y47   #dfe2d4 均匀水体
    y48-y58   #9fb2bc 转青
    y59-y61   #5d919c / #496489 深底   ← 也是边
    左右 x5-x7 / x56-x58  容器侧壁的米黄暗边

所以「边内」= x8-x55 × y26-y58，这块区域是 33 行，格子只有 17 行。
**隔行取**正好 17 行：y26, y28, …, y58 —— 不加一个色，原图的渐变按比例压进来。
横向取 x20-x36 这 17 列（同样在边内）。

**染色**：`xl_blue_100` 只是底图，游戏在 WaterHelper.cs:198 里把它乘以液体颜色：
    Liquid.color 默认值 "67aaa5"（liquid_water 没单独设，所以水就是这个色）
    liquid_alcohol 才是 "ffffff" —— 白色是酒精的
底图像素 x 液体色 / 255 就是最终颜色，和游戏里显示的一致。
"""
from PIL import Image

BASE = 'AutoFilter/refs/icon/water_tank_24x48_scissor.png'
WATER = 'tmp/water_container/water_container4__xl_blue_100.png'
CELL_X0, CELL_X1 = 3, 19          # 笼架格子的左右（17 列）
CAGE_Y0, CAGE_Y1 = 24, 40         # 第 41 行是下框亮边，不能碰
SRC_X = 20                        # 边内窗口左边界
SRC_ROWS = list(range(26, 59, 2))  # 边内 33 行隔行取 → 17 行
LIQUID = (0x67, 0xaa, 0xa5)        # Liquid.color 默认值 = 水

sp = Image.open(WATER).convert('RGBA').load()
GREY = (121, 116, 110)
BARS = {(68, 70, 76), (55, 53, 65)}
HL = (213, 210, 184, 255)     # #d5d2b8 水面高光（原版 hl 层唯一色）
DARKCORNER = (83, 88, 91)


def fill(tank):
    px = tank.load()
    for ty in range(CAGE_Y1 - CAGE_Y0 + 1):
        for tx in range(CELL_X1 - CELL_X0 + 1):
            x, y = CELL_X0 + tx, CAGE_Y0 + ty
            if px[x, y][:3] not in (GREY, DARKCORNER):
                continue                       # 铁筋、框、底座一律不动
            p = sp[SRC_X + tx, SRC_ROWS[ty]]
            if p[3] != 255:
                continue
            # 按液体色染色（和游戏 MetaHelper.HexToColor 的乘法一致）
            px[x, y] = (p[0] * LIQUID[0] // 255,
                        p[1] * LIQUID[1] // 255,
                        p[2] * LIQUID[2] // 255, 255)
    # 高光层（游戏里的 xl_hl_*：1px 横线 #d5d2b8，不染色）画在水面那一行
    hl_y = CAGE_Y0                        # 高光贴在水面那一行（下移过两行，读成浮在水里的横线，已回滚）
    for x in range(CELL_X0, CELL_X1 + 1):
        if px[x, hl_y][:3] in BARS:
            continue                      # 竖筋上不画
        px[x, hl_y] = HL
    return tank


if __name__ == '__main__':
    base = Image.open(BASE).convert('RGBA')
    left = fill(base.copy())
    right = base.copy()                        # 右罐空着
    left.save('AutoFilter/refs/icon/tank_left_24x48.png')
    right.save('AutoFilter/refs/icon/tank_right_24x48.png')

    pair = Image.new('RGBA', (48, 48), (0, 0, 0, 1))
    pair.alpha_composite(left, (0, 0))
    pair.alpha_composite(right, (24, 0))
    pair.save('AutoFilter/refs/icon/af_pair_48x48.png')

    from collections import Counter
    c = Counter(p for y in range(48) for x in range(24) if (p := left.load()[x, y])[3] == 255)
    print('左罐 %d 色' % len(c))
