# -*- coding: utf-8 -*-
from PIL import Image
im = Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\roaster_hopper.png")
p = im.load()
sym = {(0,0,0):"#",(0x29,0x22,0x34):"K",(0x44,0x46,0x4C):"m",(0x3F,0x4A,0x52):"D",(0x5F,0x68,0x68):"B",
       (0x88,0x94,0x8A):"L",(0xA8,0xAE,0xA5):"w",(0xD5,0xD2,0xB8):"C",(0x4B,0x5B,0x5D):"G"}
for y in range(0, 20):
    row = ""
    for x in range(0, 48):
        r,g,b,a = p[x,y]
        if a == 0: row += "."
        elif a == 3: row += "."
        else: row += sym.get((r,g,b), "?")
    print("%2d %s" % (y, row))
