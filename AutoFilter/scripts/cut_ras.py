"""从原版 RAS（items_aquaculture / ras）抠出「双格滤芯/泵箱」。

原图 64x48。箱子位置（逐行量过）：
    粉色实体 bbox  x34-x58 / y33-y44  = 25x12   （正好是 25x12，和预期一致）
    但深色描边在粉色外面：左 x33、右 x59、底 y45
    中缝 x46：左格 x35-45（11 宽）、右格 x47-57（11 宽），对称
    左边有一个 2x3 的蓝色接口 x32-33 / y38-40
    底部支脚 y46：x36-37 与 x55-56 各 2px（y45 是箱底框 x34-58）

裁切范围取「含描边 + 支脚的完整箱子」：x33-x59 / y33-y46 = 27x14。
只剔除机身色（#5f6868 金属 / #44464c 深灰 / #88948a 灰亮），
这几色属于旁边的机柜，不是箱子。
"""
from PIL import Image

SRC = 'tmp/ras/items_aquaculture__ras.png'
OUT = 'AutoFilter/refs/icon'
BOX = (33, 33, 60, 47)                  # 27x14（含底部两只脚）
BODY = {(0x5f, 0x68, 0x68), (0x44, 0x46, 0x4c), (0x88, 0x94, 0x8a)}

src = Image.open(SRC).convert('RGBA')
p = src.crop(BOX)
px = p.load()
kept = set()
for y in range(p.height):
    for x in range(p.width):
        r, g, b, a = px[x, y]
        if a < 128:
            px[x, y] = (0, 0, 0, 0)
            continue
        px[x, y] = (r, g, b, 255)
        if (r, g, b) in BODY:
            px[x, y] = (0, 0, 0, 0)
        else:
            kept.add((r, g, b))
# 四周逐像素核过：除了箱子自己的描边和左右那两小段蓝管，没有任何外来像素。
# 之前补的 3 个角属于「多余像素」，已去掉。
# 不补任何角。原图这个箱子顶上收 1px、箱底框两端也各收 1px，
# 那是它自己的轮廓；补了反而让边缘出现「同色连成两格/三格」的多余像素。
kept.add((0x37, 0x35, 0x41)); kept.add((0x29, 0x22, 0x34))

p.save(f'{OUT}/ras_box_plain.png')      # 纯箱子，留档
print('ras_box %dx%d  %d 色  %d px' % (p.width, p.height, len(kept),
      sum(1 for y in range(p.height) for x in range(p.width) if p.load()[x, y][3] == 255)))
print('  色:', ' '.join('#%02x%02x%02x' % c for c in sorted(kept, key=lambda c: sum(c))))

# ---- 预览 ----
from PIL import ImageDraw, ImageFont
S = 10
GAP = 26
f = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 14)
fs = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 12)
BG = (26, 26, 32, 255)
ACC = (245, 190, 110)

srcbig = src.resize((64 * S, 48 * S), Image.NEAREST)
cv = Image.new('RGBA', (64 * S + GAP * 3 + 320, 48 * S + 70), BG)
cv.alpha_composite(srcbig, (GAP, 46))
d = ImageDraw.Draw(cv)
d.rectangle([GAP + BOX[0] * S, 46 + BOX[1] * S,
             GAP + BOX[2] * S - 1, 46 + BOX[3] * S - 1], outline=ACC + (255,), width=2)
# 中缝标线
d.line([(GAP + 46 * S + S // 2, 46 + BOX[1] * S), (GAP + 46 * S + S // 2, 46 + BOX[3] * S)],
       fill=(120, 200, 235, 255), width=1)
d.text((GAP, 14), '原版 ras  64x48（橙=双格箱 蓝线=中缝 x46）', font=f, fill=(225, 230, 235, 255))

x = 64 * S + GAP * 2
big = p.resize((p.width * 9, p.height * 9), Image.NEAREST)
cv.alpha_composite(big, (x, 46))
d.text((x, 46 + big.height + 4), 'ras_box  %dx%d' % (p.width, p.height), font=f, fill=ACC + (255,))
cv.save('tmp/ras_box_cut.png')

# ---- 把 2x2 接头贴回它在原图里的位置 ----------------------------------
# 接头原坐标 x31-32 / y38-39，箱子框从 x33 / y33 起，
# 所以往左加 2 列、往下 5 行（38-33=5）。
# 不直接扩框重裁：x31-32 那两列在 y43 是整台机器的底边线（#292234），
# 扩框会把那 2px 横线带进来。
JOINT = (31, 38, 33, 40)
joint = src.crop(JOINT)
jp = joint.load()
for y in range(joint.height):
    for x in range(joint.width):
        r, g, b, a = jp[x, y]
        jp[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)

# 右侧对称补一个镜像接头：箱子右边缘 x28（原 x59）的 y5/y6 本来就是两格蓝管
# （#355271 / #273456），向外一格贴镜像件，左右结构就对称了。
mirror = joint.transpose(Image.FLIP_LEFT_RIGHT)
JY = JOINT[1] - BOX[1]                    # 5
full = Image.new('RGBA', (p.width + 4, p.height), (0, 0, 0, 0))
full.alpha_composite(p, (2, 0))
full.alpha_composite(joint, (0, JY))
full.alpha_composite(mirror, (p.width + 2, JY))
# 两侧的透明列会透出底层（贴在罐子上时，右罐的竖筋 #292234 正好露在
# 设备右上角的缺口里，读成「多出三个黑点」）。把 y0..y12 两侧的透明格
# 封成描边色，让轮廓闭合；最下面一行（支脚）不封，保留两条腿。
EDGE = (0x29, 0x22, 0x34, 255)
for yy in range(full.height - 1):
    for xx in (0, 1, full.width - 2, full.width - 1):
        if full.getpixel((xx, yy))[3] == 0:
            full.putpixel((xx, yy), EDGE)

full.save(f'{OUT}/ras_box.png')
print('ras_box %dx%d（左右各一个接头，右为镜像）' % (full.width, full.height))

# ---- 预览：带接头的成品 ----
BW = 22
cv2 = Image.new('RGBA', (full.width * BW + 90, full.height * BW + 90), (26, 26, 32, 255))
d2 = ImageDraw.Draw(cv2)
cv2.alpha_composite(full.resize((full.width * BW, full.height * BW), Image.NEAREST), (45, 60))
d2.text((45, 26), 'ras_box  %dx%d（左：原接头  右：镜像补的）' % (full.width, full.height),
        font=f, fill=(225, 230, 235, 255))
d2.rectangle([45, 60 + JY * BW, 45 + 2 * BW - 1, 60 + (JY + 2) * BW - 1],
             outline=ACC + (255,), width=2)
d2.rectangle([45 + (p.width + 2) * BW, 60 + JY * BW,
              45 + (p.width + 4) * BW - 1, 60 + (JY + 2) * BW - 1],
             outline=(120, 200, 235, 255), width=2)
cv2.save('tmp/ras_box_full.png')
print('预览 tmp/ras_box_full.png')
print('预览 tmp/ras_box_cut.png')
