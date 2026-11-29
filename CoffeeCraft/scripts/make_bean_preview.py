# 最终对比图：原版 vs 生豆（颜色取自 refs/photo/ref01.jpg）
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "art")
van = Image.open(os.path.join(ROOT, "refs", "vanilla", "coffee_bean.png")).convert("RGBA")
new = Image.open(os.path.join(ROOT, "mod", "Textures", "Items", "cc_bean_green.png")).convert("RGBA")
ramp = [(0x26,0x30,0x07),(0x36,0x4f,0x0e),(0x5e,0x73,0x32),(0x8f,0x9e,0x5d),(0xbc,0xc5,0x91)]

out = Image.new("RGBA", (600, 400), (24, 24, 28, 255))
d = ImageDraw.Draw(out)
d.rectangle([20, 20, 580, 210], fill=(35, 35, 40, 255))
out.alpha_composite(van.resize((160,160),0), (70, 45))
out.alpha_composite(new.resize((160,160),0), (370, 45))
d.text((70, 212), "vanilla 10x", fill=(190,190,190))
d.text((370, 212), "green bean 10x", fill=(190,190,190))

d.rectangle([20, 240, 580, 380], fill=(45, 45, 50, 255))
for i, c in enumerate(ramp):
    x = 40 + i * 106
    d.rectangle([x, 270, x + 90, 350], fill=c)
d.text((40, 356), "sampled from photo (ref01.jpg), +12 deg hue", fill=(170,170,170))
out.save(os.path.join(A, "bean_final_preview.png"))
print("ok")
