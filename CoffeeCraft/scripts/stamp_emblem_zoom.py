from PIL import Image
p = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_emblem_new.png"
im = Image.open(p).convert("RGBA")
w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
box = (40, 34, 110, 98)
crop = w.convert("RGB").crop(box)
crop.resize((crop.width*12, crop.height*12), Image.LANCZOS).save(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_emblem_zoom12.png")
# actual-ish size view
w.convert("RGB").resize((im.width*2, im.height*2), Image.LANCZOS).save(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_x2.png")
print("ok")
