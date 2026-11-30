from PIL import Image
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\ca\cac163eb4ca834383831cb3619426a82949ef028931740c879c7c46588774424"
OUT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art"
im = Image.open(SRC).convert("RGBA")
# 找到所有铁环的 y 中心：统计 x=3 列的 alpha
px = im.load()
runs = []
y = 0
while y < im.height:
    if px[3, y][3] > 128:
        y0 = y
        while y < im.height and px[3, y][3] > 128:
            y += 1
        runs.append((y0, y - 1))
    else:
        y += 1
print("ring rows:", runs)
if runs:
    a, b = runs[len(runs)//2]
    c = im.crop((0, a - 6, 34, b + 7))
    c.resize((c.width * 12, c.height * 12), Image.NEAREST).save(OUT + r"\ref_ring.png")
    print("ring crop", a, b, c.size)
