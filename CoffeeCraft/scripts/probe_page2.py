from PIL import Image
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\ca\cac163eb4ca834383831cb3619426a82949ef028931740c879c7c46588774424"
im = Image.open(SRC).convert("RGBA")
px = im.load()
for y in (52, 96, 140, 200, 300):
    print("y=%3d" % y, " ".join("%3d:%02X%02X%02X,%d" % (x, px[x,y][0], px[x,y][1], px[x,y][2], px[x,y][3]) for x in range(0, 30, 3)))
# alpha 统计
from collections import Counter
c = Counter(px[x, y][3] for y in range(0, 402, 3) for x in range(0, 314, 3))
print("alpha:", sorted(c.items())[:8], "...", sorted(c.items())[-4:])
