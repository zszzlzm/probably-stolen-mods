"""24x48 water_tank（IBC 吨桶）—— 笼架到底画多少个格子。

v3 的问题：4x4 等宽小格 = 窗户。原版的关键是**框粗、洞口大、只有一两根筋**。
两版试：F 洞口里透出水（能看出是装水的桶）/ G 洞口里是暗的内部（纯结构）。
"""
from PIL import Image, ImageDraw, ImageFont

E = (0, 0, 0, 255)
K2 = (41, 34, 52, 255)
M5 = (95, 104, 104, 255)
D4 = (68, 70, 76, 255)
G7 = (121, 116, 110, 255)
B8 = (168, 174, 165, 255)
B9 = (136, 148, 138, 255)

T = (39, 86, 84, 255)       # 深水（机器类色板 T）
t = (69, 145, 139, 255)     # 水面 / 亮水（t）

W, H = 24, 48


def build(mode: str) -> Image.Image:
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    px = im.load()

    def row(y, x0, x1, c):
        for x in range(x0, x1 + 1):
            px[x, y] = c

    def col(x, y0, y1, c):
        for y in range(y0, y1 + 1):
            px[x, y] = c

    # ---- 顶部 -------------------------------------------------------------
    row(0, 0, W - 1, E)
    row(1, 0, W - 1, E)
    row(2, 3, 20, K2)
    row(3, 1, 22, M5)
    for y in range(4, 8):
        row(y, 1, 22, B8)
    for y in range(4, 7):
        for x in range(10, 14):
            px[x, y] = D4
    for x in range(10, 14):
        px[x, 7] = K2
    row(8, 1, 22, M5)

    # ---- 机身（水位以上，塑料罐体）---------------------------------------
    for y in list(range(9, 14)) + list(range(15, 20)):
        px[1, y] = K2
        for x in range(2, 19):
            px[x, y] = B8
        for x in range(19, 22):
            px[x, y] = B9
        px[22, y] = K2
    row(14, 1, 22, M5)
    px[4, 14] = K2
    px[19, 14] = K2

    # ---- 笼架：粗框 + 大洞口 ---------------------------------------------
    cy0, cy1 = 20, 41
    row(cy0, 1, 22, M5)
    row(cy0 + 1, 1, 22, M5)                 # 上梁 2px
    row(cy1 - 1, 1, 22, M5)
    row(cy1, 1, 22, M5)                     # 下梁 2px
    col(1, cy0, cy1, M5)
    col(2, cy0, cy1, M5)                    # 左框 2px
    col(21, cy0, cy1, M5)
    col(22, cy0, cy1, M5)                   # 右框 2px
    row(30, 1, 22, M5)
    row(31, 1, 22, M5)                      # 中横梁
    col(11, cy0 + 2, cy1 - 2, D4)
    col(12, cy0 + 2, cy1 - 2, D4)           # 中纵筋（暗）

    # 洞口
    for y in range(cy0 + 2, cy1 - 1):
        for x in range(3, 21):
            if x in (11, 12) or y in (30, 31):
                continue
            if mode == 'F':
                px[x, y] = T
            else:
                px[x, y] = D4
    if mode == 'F':
        for x in range(3, 21):
            if x in (11, 12):
                continue
            px[x, cy0 + 2] = t              # 水面
        px[4, cy0 + 2] = B9                 # 水面反光
    else:
        for x in range(3, 21):
            if x in (11, 12):
                continue
            px[x, cy0 + 2] = G7             # 洞口上沿受光

    # ---- 底座 -------------------------------------------------------------
    row(42, 1, 22, D4)
    row(43, 1, 22, M5)
    row(44, 1, 22, D4)
    row(45, 1, 22, D4)
    row(46, 0, W - 1, K2)
    row(47, 0, W - 1, E)

    col(0, 0, H - 1, E)
    col(W - 1, 0, H - 1, E)
    return im


if __name__ == '__main__':
    ref = Image.open('../FilterPrinter/refs/vanilla/items_tool2__water_tank.png').convert('RGBA')
    ref = ref.resize((int(ref.width * 48 / 60), 48), Image.NEAREST)
    tiles = [('原版（缩到48高）', ref)]
    for mode, name in (('F', 'F 洞口透出水'), ('G', 'G 洞口是暗内部')):
        im = build(mode)
        im.save(f'refs/icon/water_tank_24x48_{mode}.png')
        tiles.append((name, im))

    S = 7
    gap = 26
    Wc = sum(t_[1].width * S for t_ in tiles) + gap * (len(tiles) + 1)
    cv = Image.new('RGBA', (Wc, 48 * S + 100), (30, 30, 38, 255))
    d = ImageDraw.Draw(cv)
    f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 14)
    x = gap
    for label, img in tiles:
        big = img.resize((img.width * S, img.height * S), Image.NEAREST)
        cv.alpha_composite(big, (x, 44))
        d.text((x, 20), label, font=f, fill=(225, 230, 235, 255))
        x += big.width + gap
    cv.save('tmp/tank24_v4.png')
    print('ok')
