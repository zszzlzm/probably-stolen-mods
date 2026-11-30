from PIL import Image
p = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Paper\cc_manual_stamp.png"
im = Image.open(p).convert("RGBA")
print("size", im.size)
bg = Image.new("RGBA", im.size, (255,255,255,255))
bg.alpha_composite(im)
bg.convert("RGB").resize((im.width*6, im.height*6), Image.LANCZOS).save(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_zoom6.png")
im.resize((im.width*4, im.height*4), Image.NEAREST).save(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_zoom4.png")
cols = {}
for px in im.getdata():
    if px[3] > 0:
        cols[px[:3]] = cols.get(px[:3], 0) + 1
print("rgba colours", len(cols), "opaque px", sum(cols.values()))
