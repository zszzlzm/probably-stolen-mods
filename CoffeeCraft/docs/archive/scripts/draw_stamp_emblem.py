"""Redraw the coffee emblem inside the round stamp (cup + saucer + beans).

Silhouette style: draw at SS x for alpha AA, give it stamp-like chipping,
then composite over the untouched ring artwork.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

SRC = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Paper\cc_manual_stamp.png"
OUT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_emblem_new.png"
CMP = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_cmp.png"
SIZE = 144
SS = 6
INK = (158, 43, 30)
CX, CY = 74.5, 68.5
W = SIZE * SS

# geometry (image px)
CUPX, CUPY = 73.5, 47.6        # rim ellipse centre
RXR, RYR = 14.2, 5.5           # rim radii
BASEX, BASEY = 73.5, 70.6      # base ellipse centre
RXB, RYB = 8.6, 2.6
SAUX, SAUY = 74.0, 68.8        # saucer centre
RXS, RYS = 24.2, 6.8
WELL_RX, WELL_RY = 19.0, 5.0


def rot_ellipse(cx, cy, a, b, deg=0.0, n=128):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    th = math.radians(deg)
    return [(cx + a * math.cos(t[i]) * math.cos(th) - b * math.sin(t[i]) * math.sin(th),
             cy + a * math.cos(t[i]) * math.sin(th) + b * math.sin(t[i]) * math.cos(th))
            for i in range(n)]


def draw():
    layer = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(layer)

    def S(pts):
        return [(x * SS, y * SS) for x, y in pts]

    def ell(cx, cy, rx, ry, fill=255, deg=0.0):
        d.polygon(S(rot_ellipse(cx, cy, rx, ry, deg)), fill=fill)

    # ---------- saucer ----------
    sau = Image.new("L", (W, W), 0)
    ds = ImageDraw.Draw(sau)
    ds.polygon(S(rot_ellipse(SAUX, SAUY, RXS, RYS)), fill=255)
    ds.polygon(S(rot_ellipse(SAUX, SAUY + 1.5, RXS - 0.7, RYS - 0.3)), fill=255)  # front lip drop
    # recess groove: thin white line just inside the rim
    ds.ellipse([(SAUX - WELL_RX) * SS, (SAUY - WELL_RY) * SS,
                (SAUX + WELL_RX) * SS, (SAUY + WELL_RY) * SS],
               outline=0, width=int(1.15 * SS))
    layer.paste(255, mask=sau)

    # ---------- cup ----------
    cup = Image.new("L", (W, W), 0)
    dc = ImageDraw.Draw(cup)
    pts = []
    # upper (back) arc of the rim, right -> left
    for i in range(49):
        a = math.pi * i / 48.0
        pts.append((CUPX + RXR * math.cos(a), CUPY - RYR * math.sin(a)))
    # left wall down
    steps = 20
    for i in range(1, steps + 1):
        t = i / steps
        k = t ** 1.05
        pts.append((CUPX - (RXR + (RXB - RXR) * k), CUPY + (BASEY - CUPY) * t))
    # base front arc, left -> right
    for i in range(33):
        a = math.pi * (1 - i / 32.0)
        pts.append((BASEX - RXB * math.cos(a), BASEY + RYB * math.sin(a)))
    # right wall up
    for i in range(1, steps + 1):
        t = 1 - i / steps
        k = t ** 1.05
        pts.append((CUPX + (RXR + (RXB - RXR) * k), CUPY + (BASEY - CUPY) * t))
    dc.polygon(S(pts), fill=255)
    dc.polygon(S(rot_ellipse(CUPX, CUPY - 0.6, 11.4, 3.9)), fill=0)   # opening
    layer.paste(255, mask=cup)

    # contact gap: thin white arc where the foot meets the plate floor
    gap = Image.new("L", (W, W), 0)
    dg = ImageDraw.Draw(gap)
    dg.ellipse([(CUPX - 9.3) * SS, (70.5 - 3.2) * SS, (CUPX + 9.3) * SS, (70.5 + 3.2) * SS],
               outline=255, width=int(1.05 * SS))
    ga = np.array(gap)
    ga[:int(70.2 * SS), :] = 0
    ga[:, :int((CUPX - 7.0) * SS)] = 0
    ga[:, int((CUPX + 7.0) * SS):] = 0
    gap = Image.fromarray(ga)
    layer.paste(0, mask=gap)

    # ---------- handle ----------
    p0 = (CUPX + RXR - 3.2, CUPY + 0.2)
    p1 = (CUPX + RXR + 8.0, CUPY + 6.4)
    p2 = (CUPX + RXR - 3.4, CUPY + 13.8)
    curve = []
    for i in range(41):
        t = i / 40.0
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        curve.append((x, y))
    handle = Image.new("L", (W, W), 0)
    dh = ImageDraw.Draw(handle)
    dh.line([(x * SS, y * SS) for x, y in curve], fill=255, width=int(2.4 * SS), joint="curve")
    layer.paste(255, mask=handle)

    # ---------- beans ----------
    for bx, by, ang in ((64.8, 82.8, -14.0), (81.4, 83.6, 10.0)):
        b = Image.new("L", (W, W), 0)
        db = ImageDraw.Draw(b)
        db.polygon(S(rot_ellipse(bx, by, 6.9, 4.4, ang)), fill=255)
        # curved crease along the long axis
        th = math.radians(ang)
        crease = []
        for i in range(25):
            u = -3.9 + 7.8 * i / 24.0
            v = 0.9 * (1 - (u / 3.9) ** 2) * 0.9
            crease.append((bx + u * math.cos(th) - v * math.sin(th),
                           by + u * math.sin(th) + v * math.cos(th)))
        db.line([(x * SS, y * SS) for x, y in crease], fill=0, width=int(0.9 * SS), joint="curve")
        layer.paste(255, mask=b)

    m = np.array(layer.resize((SIZE, SIZE), Image.LANCZOS)).astype(np.float32) / 255.0
    return np.clip(m, 0, 1)


def noise_field(h, w, seed=11):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for weight, scale in ((0.45, 1.5), (0.35, 3.0), (0.20, 6.5)):
        sh, sw = max(2, int(h / scale)), max(2, int(w / scale))
        small = (rng.random((sh, sw)) * 255).astype(np.uint8)
        img = Image.fromarray(small).resize((w, h), Image.BICUBIC)
        out += weight * (np.array(img).astype(np.float32) / 255.0)
    out -= out.min()
    out /= max(out.max(), 1e-6)
    return out


def main():
    src = Image.open(SRC).convert("RGBA")
    arr = np.array(src).astype(np.float32)
    a = arr[:, :, 3] / 255.0

    yy, xx = np.mgrid[0:SIZE, 0:SIZE]
    rr = np.hypot(xx - CX, yy - CY)
    keep = np.clip((rr - 29.0) / 1.5, 0, 1).astype(np.float32)
    a = a * keep

    shape = draw()
    tex = noise_field(SIZE, SIZE)
    mult = 0.84 + 0.16 * np.clip((tex - 0.28) / 0.40, 0.0, 1.0)
    tone = 1.0 - 0.13 * np.clip((xx - 52.0) / 46.0, 0.0, 1.0)   # ink a touch heavier on the left
    alpha = np.clip(shape * mult * tone, 0, 1)

    a_new = np.maximum(a, alpha * 0.72)
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = INK
    out[:, :, 3] = np.round(np.clip(a_new, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(OUT)

    old = Image.open(SRC).convert("RGBA")
    white = Image.new("RGBA", old.size, (255, 255, 255, 255))
    left = white.copy(); left.alpha_composite(old)
    right = white.copy(); right.alpha_composite(Image.open(OUT).convert("RGBA"))
    canvas = Image.new("RGB", (SIZE * 2 * 6 + 20, SIZE * 6), (255, 255, 255))
    canvas.paste(left.convert("RGB").resize((SIZE * 6, SIZE * 6), Image.LANCZOS), (0, 0))
    canvas.paste(right.convert("RGB").resize((SIZE * 6, SIZE * 6), Image.LANCZOS), (SIZE * 6 + 20, 0))
    canvas.save(CMP)
    print("wrote", OUT)


main()
