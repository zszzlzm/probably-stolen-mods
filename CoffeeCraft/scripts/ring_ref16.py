from PIL import Image
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\ca\cac163eb4ca834383831cb3619426a82949ef028931740c879c7c46588774424"
OUT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art"
im = Image.open(SRC).convert("RGBA")
c = im.crop((0, 110, 34, 134))
c.resize((c.width * 16, c.height * 16), Image.NEAREST).save(OUT + r"\ref_ring1.png")
print(c.size)
