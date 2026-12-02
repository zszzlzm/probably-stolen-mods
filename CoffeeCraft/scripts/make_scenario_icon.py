"""Final Barista scenario icon (19x19) + 8x preview.

Ring = the exact frame the 12 vanilla scenario icons share.
Cup shape follows the manual's stamp cup: rim, tapered body, right handle,
wide shallow saucer.
"""
import numpy as np
from PIL import Image

base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
INK = (41, 34, 52)
SIZE = 19

RING = [
    ".......#####.......",
    ".....##.....##.....",
    "...##.........##...",
    "..##...........##..",
    "..#.............#..",
    ".#...............#.",
    ".#...............#.",
    "#.................#",
    "#.................#",
    "#.................#",
    "#.................#",
    "#.................#",
    ".#...............#.",
    ".#...............#.",
    "..#.............#..",
    "..##...........##..",
    "...##.........##...",
    ".....##.....##.....",
    ".......#####.......",
]

# N-1: the plate from the first draft + the second draft's cup, shifted up
# so it stands on the plate; handle attached to the body, no bean.
N1 = [
    (5, 6, 13), (6, 6, 6), (6, 13, 13),            # rim + 1 px opening
    (7, 6, 12), (8, 6, 12), (9, 7, 12), (10, 7, 12), (11, 8, 11),
    (7, 13, 15), (8, 15, 15), (9, 15, 15), (10, 13, 15),   # handle loop, joined to the body
    (12, 2, 16), (13, 5, 13),                       # saucer
]

# N-2: same cup, no saucer, one bean resting on the rim
N2 = [
    (4, 11, 13), (5, 10, 14), (6, 10, 14), (7, 11, 13),    # bean
    (8, 6, 13), (9, 6, 6), (9, 13, 13),                    # rim + hollow mouth
    (10, 6, 12), (11, 6, 12), (12, 7, 12), (13, 7, 11), (14, 8, 11),
    (10, 14, 15), (11, 15, 15), (12, 14, 15),              # handle
]
N2_CUT = [(5, 12, 12), (6, 11, 11)]                        # bean crease


def build(spans, cuts=()):
    g = np.zeros((SIZE, SIZE), bool)
    for y, x0, x1 in spans:
        g[y, x0:x1 + 1] = True
    for y, x0, x1 in cuts:
        g[y, x0:x1 + 1] = False
    for i, row in enumerate(RING):
        for x, ch in enumerate(row):
            if ch == "#":
                g[i, x] = True
    return g


def save(g, path):
    out = np.zeros((SIZE, SIZE, 4), np.uint8)
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = INK
    out[:, :, 3] = np.where(g, 255, 0)
    Image.fromarray(out, "RGBA").save(path)


def preview(path, out):
    im = Image.open(path).convert("RGBA")
    big = im.resize((SIZE * 8, SIZE * 8), Image.NEAREST)
    canvas = Image.new("RGBA", (19 * 8, 19 * 8), (208, 202, 178, 255))
    canvas.alpha_composite(big)
    canvas.convert("RGBA").save(out)


if __name__ == "__main__":
    items = base + r"\mod\Textures\Items"
    for name, spans, cuts in (("cc_icon_barista", N1, ()),):
        g = build(spans, cuts)
        save(g, rf"{items}\{name}.png")
        preview(rf"{items}\{name}.png", base + rf"\art\{name}_x8.png")
        print(name)
        for y in range(19):
            print("  " + "".join("#" if g[y, x] else "." for x in range(19)))