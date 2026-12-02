"""Draw 澄心剂 (calm_agent) 16x16 - step 1: the vial itself, empty.

Shape follows the lyophilised-vial reference: cap and body the same width,
a very short neck, a straight cylindrical body, contents will fill it right
up to the neck (no long empty headspace).
"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw

base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
OUT = base / "mod" / "Textures" / "Items" / "calm_agent.png"
CMP = base / "refs" / "calm_agent_cmp12.png"

PAL = {
    ".": (0, 0, 0, 0),
    "K": (41, 34, 52, 255),      # ink outline (vanilla)
    "C": (213, 210, 184, 255),   # cap cream
    "S": (168, 174, 165, 255),   # crimp ring silver
    "s": (121, 116, 110, 255),   # crimp ring shadow
    "G": (216, 220, 212, 255),   # glass
    "W": (238, 240, 234, 255),   # glass shine
    "g": (176, 186, 182, 255),   # glass shadow
}

ART = [
    "................",
    ".....KKKKKK.....",
    "....KCCCCCCK....",
    "....KSSSSsSK....",
    "......KGGK......",
    "......KGGK......",
    "....KGGGGGGK....",
    "....KGWGGGGK....",
    "....KGWGGGGK....",
    "....KGWGGgGK....",
    "....KGWGGgGK....",
    "....KGWGGgGK....",
    "....KGGGGGGK....",
    "....KGGGGGGK....",
    ".....KKKKKK.....",
    "................",
]


def build(art):
    h, w = len(art), len(art[0])
    out = np.zeros((h, w, 4), np.uint8)
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            out[y, x] = PAL[ch]
    return out


def big(arr, s=14, bg=(210, 205, 185, 255), label=None):
    im = Image.fromarray(arr, "RGBA")
    c = Image.new("RGBA", (im.width * s, im.height * s + 16), bg)
    c.alpha_composite(im.resize((im.width * s, im.height * s), Image.NEAREST), (0, 16))
    if label:
        ImageDraw.Draw(c).text((2, 2), label, fill=(0, 0, 0))
    return c


def row(tiles, gap=10):
    w = sum(t.width for t in tiles) + gap * (len(tiles) - 1)
    s = Image.new("RGBA", (w, max(t.height for t in tiles)), (255, 255, 255, 255))
    x = 0
    for t in tiles:
        s.alpha_composite(t, (x, 0)); x += t.width + gap
    return s


if __name__ == "__main__":
    arr = build(ART)
    Image.fromarray(arr, "RGBA").save(OUT)
    dust = np.array(Image.open(base / "refs" / "dream_dust.png").convert("RGBA"))
    rows = [
        row([big(arr, 14, label="vial (empty)"), big(dust, 14, label="dream_dust")]),
        row([big(arr, 6, label="x6"), big(dust, 6), big(arr, 4, label="x4"), big(dust, 4),
             big(arr, 2, label="x2"), big(dust, 2)]),
    ]
    W = max(r.width for r in rows)
    H = sum(r.height for r in rows) + 8
    sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y)); y += r.height + 8
    sheet.convert("RGB").save(CMP)
    print("wrote", OUT)
    for y in range(16):
        print("  " + ART[y])