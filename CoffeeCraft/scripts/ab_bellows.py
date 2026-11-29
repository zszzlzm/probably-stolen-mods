from PIL import Image
import pathlib, sys
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
def tile(name, s):
    im = Image.open(ART / name).convert("RGBA")
    b = im.split()[3].getbbox()
    c = im.crop(b)
    return c.resize((c.width * s, c.height * s), Image.NEAREST)
names = sys.argv[1].split(",")
tiles = [tile(n, 9) for n in names]
ref = Image.open(ART / "ref_grinder_user.png").convert("RGB").crop((40, 15, 290, 400))
h = max(t.height for t in tiles)
ref = ref.resize((int(ref.width * h / ref.height), h), Image.LANCZOS)
pad = 14
W = sum(t.width for t in tiles) + ref.width + pad * (len(tiles) + 2)
canvas = Image.new("RGBA", (W, h + pad * 2), (0x8C, 0x88, 0x80, 255))
x = pad
for t in tiles:
    canvas.alpha_composite(t, (x, pad))
    x += t.width + pad
canvas.alpha_composite(ref.convert("RGBA"), (x, pad))
canvas.save(ART / "ab_bellows.png")
print(canvas.size)
