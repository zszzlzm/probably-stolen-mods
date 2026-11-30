from PIL import Image
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
im = Image.open(base + r"\art\stamp_plate_v2.png").convert("RGBA")
w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
c = w.convert("RGB").crop((42, 54, 108, 86))
c.resize((c.width*12, c.height*12), Image.LANCZOS).save(base + r"\art\stamp_plate_v2_zoom.png")
print(c.size)
