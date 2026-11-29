# -*- coding: utf-8 -*-
"""生豆贴图：颜色从公开照片取，形体照原版 coffee_bean 逐像素改。

取色流程（可复现）
  1. 读 refs/photo/ref01.jpg（未烘焙生豆，Vecteezy 预览图，只取色不随包分发）；
  2. 裁中间 70% 区域，按亮度排序后切 5 段（对应原版的 5 个明度层），每段取均值；
  3. 整条 ramp 往绿推 12°：照片是暖光，采样值整体偏黄（H≈60），
     同一张图阴影处的豆子实测 H≈80，推 12° 落在观测区间里；
  4. 按原版 5 个色的明度顺序替换，剪影/alpha/位置一个像素都不动。

实测样本（2026-11-28，7 张公开照片）：H 34–80、S 10–50%、V 40–80%；
跨照片的共识是 H≈60–70、S≈25–45% 的橄榄/灰绿，不是翠绿。

跑法：
  python scripts/make_bean_green.py
产出：
  art/bean_<变体>.png                    备选，留档
  mod/Textures/Items/cc_bean_green.png   最终
"""
import colorsys
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "refs", "vanilla", "coffee_bean.png")
PHOTO = os.path.join(ROOT, "refs", "photo", "ref01.jpg")
OUT = os.path.join(ROOT, "mod", "Textures", "Items", "cc_bean_green.png")

HUE_SHIFT = 12
BANDS = [(0.02, 0.12), (0.15, 0.30), (0.38, 0.52), (0.62, 0.76), (0.86, 0.97)]

# 照片缺失时的兜底（就是 ref01 采出来的结果，已 +12°）
FALLBACK = [(0x26, 0x30, 0x07), (0x36, 0x4f, 0x0e), (0x5e, 0x73, 0x32), (0x8f, 0x9e, 0x5d), (0xbc, 0xc5, 0x91)]

VANILLA = {
    (0x29, 0x22, 0x34): 0,  # 描边
    (0x39, 0x2e, 0x3c): 1,
    (0x64, 0x34, 0x3b): 2,
    (0x7d, 0x4f, 0x4a): 3,
    (0xa9, 0x68, 0x47): 4,  # 高光
}


def luma(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def shift_hue(c, deg):
    r, g, b = [v / 255.0 for v in c]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    r, g, b = colorsys.hsv_to_rgb((h + deg / 360.0) % 1.0, s, v)
    return (int(r * 255 + 0.5), int(g * 255 + 0.5), int(b * 255 + 0.5))


def sample_ramp(path):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    im = im.crop((int(w * 0.15), int(h * 0.15), int(w * 0.85), int(h * 0.85))).resize((300, 220), 1)
    px = [c for c in im.getdata() if 20 <= luma(c) <= 245]
    px.sort(key=luma)
    ramp = []
    for lo, hi in BANDS:
        seg = px[int(len(px) * lo):int(len(px) * hi)]
        ramp.append(tuple(sum(c[i] for c in seg) // len(seg) for i in range(3)))
    return [shift_hue(c, HUE_SHIFT) for c in ramp]


ramp = sample_ramp(PHOTO) if os.path.exists(PHOTO) else FALLBACK

src = Image.open(SRC).convert("RGBA")
out = src.copy()
px = out.load()
for y in range(out.height):
    for x in range(out.width):
        r, g, b, a = px[x, y]
        if a == 255:
            px[x, y] = ramp[VANILLA[(r, g, b)]] + (255,)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
out.save(OUT)
print("ramp:", " ".join("#%02x%02x%02x" % c for c in ramp))
print("final:", OUT)
