"""拆原版 RAS（循环水养殖系统）的右侧水处理单元，只做分析图。"""
from PIL import Image, ImageDraw, ImageFont

src = Image.open('tmp/ras/items_aquaculture__ras.png').convert('RGBA')
S = 15
CROP = (28, 0, 64, 48)
OX, OY = 250, 60
W, H = 900, CROP[3] * S + 140

cv = Image.new('RGBA', (W, H), (26, 26, 32, 255))
big = src.crop(CROP).resize(((CROP[2] - CROP[0]) * S, (CROP[3] - CROP[1]) * S), Image.NEAREST)
cv.alpha_composite(big, (OX, OY))
d = ImageDraw.Draw(cv)
f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 14)
fs = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 12)

def X(x): return OX + (x - CROP[0]) * S
def Y(y): return OY + (y - CROP[1]) * S

parts = [
    (45, 1, 58, 10, '顶部小水箱  14x10', (120, 200, 235)),
    (45, 11, 58, 26, '圆柱滤芯桶  14x16（中央竖管穿过）', (120, 200, 235)),
    (34, 33, 58, 44, '双格滤芯/泵箱  25x12（中缝 x47）', (245, 190, 110)),
]
for (x0, y0, x1, y1, label, col) in parts:
    d.rectangle([X(x0), Y(y0), X(x1 + 1) - 1, Y(y1 + 1) - 1], outline=col + (255,), width=2)
    tw = d.textlength(label, font=fs)
    ly = Y(y0) - 16 if label.startswith('顶部') else Y(y1 + 1) + 4
    d.text((min(X(x0), W - tw - 8), ly), label, font=fs, fill=col + (255,))

# 管
d.line([(X(28), Y(3)), (X(28), Y(5))], fill=(150, 190, 255, 255), width=2)
d.text((4, Y(4) - 6), '蓝色管道：顶部长管 y3-4 / 右侧立管 x60-61 / 中央穿桶管 x50-51', font=fs, fill=(150, 190, 255, 255))

d.text((OX, 22), '原版 items_aquaculture / ras  64x48（右半 ⊂ x28-63 放大 15 倍）', font=f, fill=(225, 230, 235, 255))
cv.save('tmp/ras_parts.png')
print('ok')
