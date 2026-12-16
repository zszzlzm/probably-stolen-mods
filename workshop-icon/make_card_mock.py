from PIL import Image, ImageDraw, ImageFont

OUT = r"C:/Users/zszzl/Documents/deepseek-harness/default-workspace/workshop-icon"
ICON = OUT + "/合集图标_1024.png"
F = "C:/Windows/Fonts/msyh.ttc"
FB = "C:/Windows/Fonts/msyhbd.ttc"

PAGE = (23, 25, 30)
CARD = (42, 45, 52)
TITLE = (230, 232, 234)
MUTED = (138, 143, 152)
BODY = (184, 189, 198)
RED = (224, 96, 88)

W, H = 1000, 760
im = Image.new("RGB", (W, H), PAGE)
d = ImageDraw.Draw(im)

f_h = ImageFont.truetype(FB, 17)
f_t = ImageFont.truetype(FB, 21)
f_b = ImageFont.truetype(F, 13)
f_s = ImageFont.truetype(F, 12)

# ---- 上半：上传的方形图 + 裁切边界 ----
d.text((40, 28), "上传的就是这张（正方形）", font=f_h, fill=TITLE)
icon = Image.open(ICON).convert("RGB")
SQ = 340
sq = icon.resize((SQ, SQ), Image.LANCZOS)
im.paste(sq, (40, 62))
d.rectangle([40, 62, 40 + SQ, 62 + SQ], outline=(90, 95, 104))

# 1.7:1 居中裁切后的安全区
keep_h = SQ / 1.70
top = 62 + (SQ - keep_h) / 2
bot = top + keep_h
for yy in (top, bot):
    for x in range(40, 40 + SQ, 12):
        d.line([(x, yy), (min(x + 6, 40 + SQ), yy)], fill=RED, width=2)
d.text((40 + SQ + 24, top - 26), "这两条虚线外的部分会被裁掉", font=f_s, fill=RED)
d.line([(40 + SQ + 16, top - 8), (40 + SQ + 2, top)], fill=RED, width=1)
d.text((40 + SQ + 24, top + 10), "1.7 : 1 居中裁切", font=f_s, fill=MUTED)
d.text((40 + SQ + 24, top + 30), "文字全在安全区内，不会被切", font=f_s, fill=MUTED)
d.text((40 + SQ + 24, top + 58), "按 16:9 或更宽的裁法也一样安全", font=f_s, fill=MUTED)
d.text((40, 62 + SQ + 10), "合集图标_1024.png", font=f_s, fill=MUTED)

# ---- 下半：卡片里实际看到的样子 ----
cy = 500
d.text((40, cy - 34), "列表里实际渲染成横版卡片", font=f_h, fill=TITLE)
card_x, card_y, card_w, card_h = 40, cy, 920, 216
d.rounded_rectangle([card_x, card_y, card_x + card_w, card_y + card_h],
                    radius=6, fill=CARD)

slot_w, slot_h = 300, 175
sx, sy = card_x + 20, card_y + 20
_ar = slot_w / slot_h
_ch = int(icon.height / _ar)
_top = (icon.height - _ch) // 2
slot = icon.crop((0, _top, icon.width, _top + _ch)).resize((slot_w, slot_h), Image.LANCZOS)
im.paste(slot, (sx, sy))

tx = sx + slot_w + 26
d.text((tx, card_y + 28), "超级无压力简单上手超级小店铺", font=f_t, fill=TITLE)
d.text((tx, card_y + 60), "By 一般路过的路人M", font=f_b, fill=MUTED)
d.multiline_text((tx, card_y + 88),
                 "基本上是我从游戏正式版开始收集的模组，简单易上手完全没有任何\n压力帮助你制作霸下层市场，基本上把各个方便都照顾到了但可能有些小问题……",
                 font=f_b, fill=BODY, spacing=6)
d.text((tx, card_y + 168), "包含 151 件商品", font=f_s, fill=MUTED)

im.save(OUT + "/裁切与卡片效果.png")
print("ok")
