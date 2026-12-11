"""把原版 water_tank 剪成 24x48：四角各取一块，删掉中间的网面。

原版实体 x7-56 / y2-61（50x60）。24x48 = 2x2 块 12x24，四块分别取自原图四角：
    左上 x7..x18  / y2..y25        右上 x45..x56 / y2..y25
    左下 x7..x18  / y38..y61       右下 x45..x56 / y38..y61
即：列切 x18|x45（删 x19..x44 共 26 列），行切 y25|y38（删 y26..y37 共 12 行）。
"""
from PIL import Image, ImageDraw, ImageFont

SRC = 'FilterPrinter/refs/vanilla/items_tool2__water_tank.png'
COLS = list(range(7, 19)) + list(range(45, 57))
ROWS = list(range(2, 26)) + list(range(38, 62))
W, H = len(COLS), len(ROWS)

src = Image.open(SRC).convert('RGBA')
sp = src.load()
out = Image.new('RGBA', (W, H), (0, 0, 0, 1))
op = out.load()
for ty, sy in enumerate(ROWS):
    for tx, sx in enumerate(COLS):
        op[tx, ty] = sp[sx, sy]
# ---- 补刀：列切把两处「横跨接缝」的横向元素切成了两截，需要修 ----
# 1) 第 26/27 行 = 原版 y40/y41，是暗块底缘，左右两段本来就差一行，
#    切开后成了一根错位的铁条 → 用第 28 行的干净网面覆盖。
for y in (26, 27):
    for x in range(W):
        op[x, y] = op[x, 28]
# 2) 第 22 行 = 原版 y24，那里有一道 10px 的金属高光，被砍成中段一小截，
#    孤零零挂在罐身上会读成故障 → 回归米白。
for x in range(W):
    if op[x, 22][:3] in ((95, 104, 104), (121, 116, 110)):
        op[x, 22] = (168, 174, 165, 255)

out.save('AutoFilter/refs/icon/water_tank_24x48_scissor.png')

if __name__ == '__main__':
    seam_x, seam_y = 12, 24
    S = 8
    gap = 30
    tiles = [('原版 64x64（实体50x60）', src), ('四角拼出的 24x48', out)]
    Wc = sum(t[1].width * S for t in tiles) + gap * (len(tiles) + 1) + 30
    Hc = 62 * S + 100
    cv = Image.new('RGBA', (Wc, Hc), (30, 30, 38, 255))
    d = ImageDraw.Draw(cv)
    f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
    fs = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 12)
    x = gap
    for label, img in tiles:
        big = img.resize((img.width * S, img.height * S), Image.NEAREST)
        cv.alpha_composite(big, (x, 54 * S - big.height + 40))
        d.text((x, 14), label, font=f, fill=(225, 230, 235, 255))
        x += big.width + gap
    bx = gap + src.width * S + gap
    top = 54 * S - H * S + 40
    d.line([(bx + seam_x * S, top), (bx + seam_x * S, top + H * S)], fill=(120, 200, 235, 160), width=1)
    d.line([(bx, top + seam_y * S), (bx + W * S, top + seam_y * S)], fill=(120, 200, 235, 160), width=1)
    d.text((bx + W * S + 6, top + seam_y * S - 8), '行缝', font=fs, fill=(120, 200, 235, 255))
    d.text((bx + seam_x * S - 14, top + H * S + 4), '列缝', font=fs, fill=(120, 200, 235, 255))
    cv.alpha_composite(out, (gap, 54 * S + 52))
    d.text((gap + 28, 54 * S + 56), '← 1:1 实际大小', font=fs, fill=(190, 198, 208, 255))
    cv.save('tmp/tank24_scissor.png')
    print('saved', W, H)
