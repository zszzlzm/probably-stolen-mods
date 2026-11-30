"""Replace ONLY the saucer inside the round stamp.

Cup, handle, beans and the ring artwork keep their original pixels; the plate
silhouette, its front lip and its recess groove are drawn new, and the groove
is cut over the old merged ink so the cup reads as sitting inside the plate.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

SRC = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_original.png"
OUT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_plate_v2.png"
SIZE, SS = 144, 6
INK = (158, 43, 30)
W = SIZE * SS

SAUX, SAUY = 74.0, 70.2
RXS, RYS = 25.6, 6.4
GROOVE_RX, GROOVE_RY = 19.2, 4.8

CUP_X0, CUP_X1 = 55.0, 93.0        # cup body + handle keep original pixels above the rim
FOOT_HALF, FOOT_Y = 10.6, 74.6     # cup foot keeps original pixels down here


def pts(cx, cy, a, b, n=160):
    return [(cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n)) for i in range(n)]


def plate_mask():
    img = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(img)
    S = lambda p: [(x * SS, y * SS) for x, y in p]
    d.polygon(S(pts(SAUX, SAUY, RXS, RYS)), fill=255)
    d.polygon(S(pts(SAUX, SAUY + 1.3, RXS - 0.6, RYS - 0.25)), fill=255)   # front lip
    return np.clip(np.array(img.resize((SIZE, SIZE), Image.LANCZOS)).astype(np.float32) / 255.0, 0, 1)


def groove_mask():
    img = Image.new("L", (W, W), 0)
    ImageDraw.Draw(img).ellipse([(SAUX - GROOVE_RX) * SS, (SAUY - GROOVE_RY) * SS,
                                 (SAUX + GROOVE_RX) * SS, (SAUY + GROOVE_RY) * SS],
                                outline=255, width=int(1.1 * SS))
    return np.clip(np.array(img.resize((SIZE, SIZE), Image.LANCZOS)).astype(np.float32) / 255.0, 0, 1)


def noise_field(seed=17):
    rng = np.random.default_rng(seed)
    out = np.zeros((SIZE, SIZE), np.float32)
    for weight, scale in ((0.45, 1.5), (0.35, 3.0), (0.20, 6.5)):
        sh = max(2, int(SIZE / scale))
        small = (rng.random((sh, sh)) * 255).astype(np.uint8)
        img = Image.fromarray(small).resize((SIZE, SIZE), Image.BICUBIC)
        out += weight * (np.array(img).astype(np.float32) / 255.0)
    out -= out.min()
    return out / max(out.max(), 1e-6)


def main():
    orig = np.array(Image.open(SRC).convert("RGBA")).astype(np.float32)
    oa = orig[:, :, 3] / 255.0
    yy, xx = np.mgrid[0:SIZE, 0:SIZE]

    plate_zone = (((xx - SAUX) / (RXS + 2.0)) ** 2 + ((yy - SAUY) / (RYS + 2.2)) ** 2) <= 1.0
    body = (yy <= 63.5) & (xx >= CUP_X0) & (xx <= CUP_X1)
    foot = (np.abs(xx - 73.5) <= FOOT_HALF) & (yy <= FOOT_Y)
    cup_keep = (body | foot) & (oa > 0)
    rest = oa * (1.0 - plate_zone.astype(np.float32))

    tex = noise_field()
    mult = 0.84 + 0.16 * np.clip((tex - 0.28) / 0.40, 0.0, 1.0)
    tone = 1.0 - 0.12 * np.clip((xx - 52.0) / 46.0, 0.0, 1.0)
    plate_a = np.clip(plate_mask() * mult * tone * 0.74, 0, 1)

    alpha = np.maximum(np.maximum(rest, cup_keep * oa), plate_a)

    # recess groove, occluded by the cup's body
    protect = (np.abs(xx - 73.5) <= FOOT_HALF) & (yy < 68.0)
    groove = groove_mask() * (1.0 - protect.astype(np.float32))
    alpha = alpha * (1.0 - np.clip(groove * 1.25, 0, 1))

    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = INK
    out[:, :, 3] = np.round(np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(OUT)
    print("wrote", OUT)


main()
