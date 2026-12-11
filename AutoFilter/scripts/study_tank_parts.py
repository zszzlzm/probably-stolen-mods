"""把原版 water_tank 拆成零件并标注出来（只做分析图，不产出贴图）。"""
from PIL import Image, ImageDraw, ImageFont

SRC = 'FilterPrinter/refs/vanilla/items_tool2__water_tank.png'
S = 8
OX, OY = 348, 54                    # 贴图在画布上的位置
W, H = 1000, 560
BG = (26, 26, 32, 255)
FG = (222, 228, 235, 255)
ACC = (120, 200, 235, 255)
ACC2 = (245, 190, 110, 255)

im = Image.open(SRC).convert('RGBA')
cv = Image.new('RGBA', (W, H), BG)
big = im.resize((im.width * S, im.height * S), Image.NEAREST)
cv.alpha_composite(big, (OX, OY))
d = ImageDraw.Draw(cv)
f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)
fs = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 12)

def Y(y):
    return OY + y * S

# ---- 六段括号（左） ----
bands = [
    (2, 11, 'A  盖子  ·  顶板 / 盖面 / 抱箍', 10),
    (12, 24, 'B  罐身上段  ·  米白面 + 右侧背光', 13),
    (25, 34, 'C  笼架上段  ·  上梁 + 网 + 横梁', 10),
    (35, 49, 'D  笼架中段  ·  网 + 中央暗块(20×14)', 15),
    (50, 57, 'E  笼架下段  ·  网 + 亮沿 + 下框', 8),
    (58, 61, 'F  支脚 / 托盘', 4),
]
for (y0, y1, label, rows) in bands:
    ty0, ty1 = Y(y0), Y(y1 + 1) - 1
    d.line([(272, ty0), (282, ty0)], fill=ACC, width=1)
    d.line([(272, ty1), (282, ty1)], fill=ACC, width=1)
    d.line([(277, ty0), (277, ty1)], fill=ACC, width=1)
    d.line([(277, ty0), (340, ty0)], fill=ACC, width=1)
    cy = (ty0 + ty1) // 2
    txt = label
    tw = d.textlength(txt, font=f)
    d.text((266 - tw, cy - 9), txt, font=f, fill=FG)
    d.text((230 - d.textlength('%d行' % rows, font=fs), cy + 8), '%d行' % rows, font=fs, fill=ACC)

# ---- 两个方框（零件，不是横带） ----
def box(x0, y0, x1, y1, col, label, lx, ly):
    d.rectangle([OX + x0 * S, OY + y0 * S, OX + (x1 + 1) * S - 1, OY + (y1 + 1) * S - 1],
                outline=col, width=2)
    d.text((lx, ly), label, font=fs, fill=col)

box(32, 13, 36, 17, ACC2, '旋塞 / 接口  5×5', OX + 40 * S + 8, OY + 12 * S)
box(22, 35, 41, 48, ACC2, '中央暗块 20×14', OX + 43 * S + 8, OY + 44 * S)

# ---- 右侧色块占比 ----
shares = [('深灰 #44464c', '26.9%', (68, 70, 76)), ('网灰 #79746e', '26.8%', (121, 116, 110)),
          ('米白 #a8aea5', '20.7%', (168, 174, 165)), ('藏青 #292234', '12.1%', (41, 34, 52)),
          ('金属 #5f6868', '6.0%', (95, 104, 104)), ('米白暗 #88948a', '3.9%', (136, 148, 138)),
          ('深紫 #373541', '3.2%', (55, 53, 65))]
x = OX + 52 * S + 12
d.text((x, OY - 22), '色量占比（实体 2968px）', font=f, fill=FG)
for i, (name, pct, col) in enumerate(shares):
    yy = OY + 6 + i * 30
    d.rectangle([x, yy, x + 16, yy + 16], fill=col + (255,), outline=(90, 90, 100, 255))
    d.text((x + 24, yy), name, font=fs, fill=(210, 216, 224, 255))
    d.text((x + 24, yy + 14), pct, font=fs, fill=(160, 168, 178, 255))

d.text((OX, OY - 40), '原版 water_tank  50×60 实体 / 画布 64×64', font=f, fill=FG)
cv.save('tmp/tank_parts_annotated.png')
print('ok')
