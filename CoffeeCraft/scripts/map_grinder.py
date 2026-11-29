# -*- coding: utf-8 -*-
from PIL import Image
im = Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Items\cc_grinder.png").convert("RGBA")
px = im.load()
seen = {}
order = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
for y in range(im.height):
    for x in range(im.width):
        c = px[x, y]
        key = (c[0], c[1], c[2]) if c[3] > 3 else None
        if key and key not in seen:
            seen[key] = order[len(seen) % len(order)]
for i, (k, v) in enumerate(seen.items()):
    print("  %s = #%02X%02X%02X" % (v, k[0], k[1], k[2]))
print("   . = 背景(alpha<=3)")
print("    " + "".join(str(x % 10) for x in range(im.width)))
for y in range(im.height):
    line = ""
    for x in range(im.width):
        c = px[x, y]
        line += "." if c[3] <= 3 else seen[(c[0], c[1], c[2])]
    print("%2d  %s" % (y, line))
