from PIL import Image
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\ca\cac163eb4ca834383831cb3619426a82949ef028931740c879c7c46588774424"
im = Image.open(SRC).convert("RGBA")
px = im.load()
def cls(c):
    r, g, b, a = c
    if a == 0: return "."
    if r < 60: return "#"          # 深色描边
    if r < 120: return "8"         # 中暗
    if r < 175: return "o"         # 钢色
    if abs(r - 196) < 12 and abs(g - 196) < 12: return " "  # 纸
    return "+"                     # 其他（亮芯/影）
print("    " + "".join(str(x % 10) for x in range(0, 34)))
for y in range(190, 210):
    print("%3d " % y + "".join(cls(px[x, y]) for x in range(0, 34)))
