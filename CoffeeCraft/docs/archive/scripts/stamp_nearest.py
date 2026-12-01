from PIL import Image
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
im = Image.open(base + r"\art\stamp_original.png").convert("RGBA")
w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
c = w.convert("RGB").crop((44, 54, 104, 82))
c.resize((c.width*14, c.height*14), Image.NEAREST).save(base + r"\art\stamp_orig_plate14.png")
print(c.size)
