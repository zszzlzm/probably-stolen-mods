"""Draw the Barista scenario icon (19x19, two-colour, hard pixels).

The ring is the exact frame shared by the 12 vanilla scenario icons; only the
silhouette inside is ours.  Content is given as horizontal spans (y, x0, x1).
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

CUP = [(5, 7, 12), (6, 6, 13), (7, 6, 13), (8, 6, 12), (9, 6, 12),
       (10, 7, 12), (11, 7, 12), (12, 7, 11)]
HANDLE = [(7, 15, 16), (8, 16, 16), (9, 16, 16), (10, 15, 16)]

VARIANTS = {
    "w": [(4, 7, 12), (5, 6, 13), (6, 6, 6), (6, 13, 13)] + [(7, 6, 12), (8, 6, 12),
          (9, 7, 12), (10, 7, 11), (11, 7, 11)] + [(7, 14, 15), (8, 15, 15), (9, 15, 15), (10, 14, 15)] + [(12, 1, 17), (13, 5, 13)],
    "x": [(4, 7, 12), (5, 6, 13), (6, 6, 6), (6, 13, 13)] + [(7, 6, 12), (8, 6, 12),
          (9, 7, 12), (10, 7, 11), (11, 7, 11)] + [(7, 13, 15), (8, 15, 15), (9, 15, 15), (10, 13, 15)] + [(12, 2, 16), (13, 5, 13)],
    "y": [(4, 7, 12), (5, 6, 13), (6, 6, 6), (6, 13, 13)] + [(7, 6, 13), (8, 6, 13),
          (9, 6, 12), (10, 7, 12), (11, 7, 11)] + [(7, 15, 16), (8, 16, 16), (9, 15, 16)] + [(12, 3, 15), (13, 5, 13)],
}


def build(spans):
    g = np.zeros((SIZE, SIZE), bool)
    for y, x0, x1 in spans:
        g[y, x0:x1 + 1] = True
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


def big(path, scale=8, pad=4, bg=(255, 255, 255, 255)):
    im = Image.open(path).convert("RGBA")
    b = im.resize((SIZE * scale, SIZE * scale), Image.NEAREST)
    c = Image.new("RGBA", (b.width + pad * 2, b.height + pad * 2), bg)
    c.alpha_composite(b, (pad, pad))
    return c


if __name__ == "__main__":
    tiles = []
    for name, spans in VARIANTS.items():
        g = build(spans)
        p = base + rf"\art\icon_{name}_19.png"
        save(g, p)
        tiles.append(big(p))
        print("variant", name)
        for y in range(19):
            print("  " + "".join("#" if g[y, x] else "." for x in range(19)))
    sheet = Image.new("RGBA", (sum(t.width for t in tiles) + 8 * (len(tiles) - 1), tiles[0].height), (255, 255, 255, 255))
    x = 0
    for t in tiles:
        sheet.alpha_composite(t, (x, 0)); x += t.width + 8
    sheet.convert("RGB").save(base + r"\art\icon_variants.png")