"""抠双格箱左边的「管子接头」——那 4 个蓝色像素的正方形。

原图坐标（items_aquaculture / ras）：
    x31-32 / y38-39   2x2   四个像素，正是用户指的那个正方形
        y38: x31 #355271(亮)  x32 #273456(暗)
        y39: x31 #273456      x32 #273456
    x33 / y37-40      4x1   贴着箱体的一条短柱，但它的左边（x31 的 y37/y40）
                            是机柜色 #5f6868 / #44464c，一起裁会带进杂色，所以不带。
"""
from PIL import Image, ImageDraw, ImageFont

SRC = 'tmp/ras/items_aquaculture__ras.png'
OUT = 'AutoFilter/refs/icon'

PARTS = {'ras_joint': (31, 38, 33, 40)}   # 2x2

src = Image.open(SRC).convert('RGBA')
for name, box in PARTS.items():
    p = src.crop(box)
    px = p.load()
    for y in range(p.height):
        for x in range(p.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    p.save(f'{OUT}/{name}.png')
    cols = sorted({px[x, y][:3] for y in range(p.height) for x in range(p.width) if px[x, y][3]})
    print('%-16s %dx%d  %d 色  %s' % (name, p.width, p.height, len(cols),
          ' '.join('#%02x%02x%02x' % c for c in cols)))

# ---- 预览 ----
S = 10
BIG = 44
GAP = 26
f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 14)
fs = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 11)
BG = (26, 26, 32, 255)
ACC = (245, 190, 110)

srcbig = src.resize((64 * S, 48 * S), Image.NEAREST)
cv = Image.new('RGBA', (64 * S + GAP * 3 + 330, 48 * S + 60), BG)
cv.alpha_composite(srcbig, (GAP, 44))
d = ImageDraw.Draw(cv)
# 标 2x2 位置（放大到 3x3 的框便于看到）
d.ellipse([GAP + 30 * S, 44 + 36 * S, GAP + 34 * S, 44 + 42 * S],
          outline=ACC + (255,), width=2)
d.text((GAP, 12), '原版 ras（圆圈 = 那 4 个蓝色像素）', font=f, fill=(225, 230, 235, 255))

x = 64 * S + GAP * 2
for name in ('ras_joint',):
    p = Image.open(f'{OUT}/{name}.png').convert('RGBA')
    big = p.resize((p.width * BIG, p.height * BIG), Image.NEAREST)
    cv.alpha_composite(big, (x, 44))
    d.text((x, 44 + big.height + 4), '%s  %dx%d' % (name, p.width, p.height),
           font=fs, fill=ACC + (255,))
    x += big.width + 30
cv.save('tmp/ras_joint.png')
print('预览 tmp/ras_joint.png')
