from PIL import Image
im = Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Paper\cc_manual_page.png").convert("RGBA")
px = im.load()
def cls(c):
    r, g, b, a = c
    if a == 0: return "."
    if r < 70: return "#"
    if r < 120: return "8"
    if r < 175: return "o"
    if abs(r - 196) < 14 and abs(g - 196) < 14: return " "
    return "+"
print("    " + "".join(str(x % 10) for x in range(0, 34)))
for y in range(24, 40):
    print("%3d " % y + "".join(cls(px[x, y]) for x in range(0, 34)))
