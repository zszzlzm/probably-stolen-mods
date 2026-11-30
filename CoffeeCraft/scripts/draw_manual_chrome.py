# -*- coding: utf-8 -*-
"""手册的四个按钮图标 + 标题线。手写墨线，不是矢量几何。

    python scripts\draw_manual_chrome.py

做法：在 4 倍画布上用「设计单位 x4」画，再 LANCZOS 缩回 1 倍，
最后把所有不透明像素的 RGB 统一压成墨色——抗锯齿只走 alpha 通道，
这样颜色数始终是 1 档（检查脚本按 RGB 数色，混色会被判成「混进了渐变」）。
"""
import math
import pathlib
import random

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parents[1]
OUT = HERE / "mod" / "Textures" / "Paper"

INK = (43, 37, 33)
INK_RGB = INK
SS = 4


def render(w, h, fn, name):
    big = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    fn(ImageDraw.Draw(big), float(SS))
    out = big.resize((w, h), Image.LANCZOS)
    px = out.load()
    for y in range(h):
        for x in range(w):
            a = px[x, y][3]
            if a:
                px[x, y] = INK_RGB + (a,)
    out.save(OUT / name)


def sc(pts, s):
    return [(x * s, y * s) for x, y in pts]


def ink_line(d, pts, width, col=INK):
    if len(pts) < 2:
        return
    d.line(pts, fill=col + (255,), width=max(1, int(round(width))), joint="curve")
    r = width / 2.0
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col + (255,))


def wobble(pts, amp, seed, step=1.5):
    rnd = random.Random(seed)
    out = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(n + 1):
            t = k / float(n)
            out.append((x0 + (x1 - x0) * t + rnd.uniform(-amp, amp),
                        y0 + (y1 - y0) * t + rnd.uniform(-amp, amp)))
    return out


def save_close():
    def fn(d, s):
        w = 2.2 * s
        ink_line(d, sc(wobble([(7.2, 8.4), (20.8, 22.6)], 0.45, 11), s), w)
        ink_line(d, sc(wobble([(20.8, 8.4), (7.2, 22.6)], 0.45, 12), s), w)
        ink_line(d, sc([(20.2, 21.9), (20.8, 22.6)], s), w * 0.5)
        ink_line(d, sc([(8.0, 21.9), (7.2, 22.6)], s), w * 0.5)
    render(28, 30, fn, "cc_btn_close.png")


def save_zoom():
    def fn(d, s):
        w = 2.2 * s
        cx, cy, r = 12.2, 12.4, 6.0
        pts = [(cx + r * math.cos(a), cy + r * math.sin(a))
               for a in [i * math.pi / 14 for i in range(29)]]
        ink_line(d, sc(wobble(pts, 0.35, 21), s), w)
        ink_line(d, sc(wobble([(16.8, 17.3), (22.6, 23.8)], 0.35, 22), s), w)
        ink_line(d, sc([(21.9, 23.0), (22.6, 23.8)], s), w * 0.5)
    render(28, 30, fn, "cc_btn_zoom.png")


def save_chevron(name, w, h, pts, seed):
    def fn(d, s):
        ww = 2.2 * s
        ink_line(d, sc(wobble(pts, 0.45, seed), s), ww)
        ink_line(d, sc([pts[-1], pts[-1]], s), ww * 0.45)
    render(w, h, fn, name)


def save_rule():
    def fn(d, s):
        rnd = random.Random(31)
        skips = [(168.0, 172.0), (356.0, 359.0)]
        step = 1.0 / s
        x = 2.0
        while x < 506.0:
            if not any(a <= x <= b for a, b in skips):
                t = (x - 2.0) / 504.0
                thick = 0.35 + 0.95 * min(1.0, min(t, 1 - t) / 0.10)
                hh = thick / 2.0
                j = rnd.uniform(-0.35, 0.35)
                d.line([(x * s, (4.0 - hh + j) * s), (x * s, (4.0 + hh + j) * s)],
                       fill=INK + (255,), width=1)
            x += step
    render(508, 8, fn, "cc_manual_rule.png")


save_close()
save_zoom()
save_chevron("cc_btn_left.png", 32, 32, [(20.8, 8.2), (12.4, 16.0), (20.8, 23.8)], 41)
save_chevron("cc_btn_right.png", 28, 30, [(9.2, 8.2), (17.4, 15.4), (9.2, 23.2)], 42)
save_rule()
print("done")
