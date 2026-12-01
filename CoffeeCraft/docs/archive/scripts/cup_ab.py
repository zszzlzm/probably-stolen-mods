from PIL import Image
import pathlib
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
def tile(name, s, box):
    im = Image.open(ART / name).convert("RGBA").crop(box)
    return im.resize((im.width * s, im.height * s), Image.NEAREST)
a = tile("grinder_base+body+wood+dial+chute+cup+collar+bellows+lid.png", 18, (7, 28, 25, 43))
b = tile("grinder_base+body+wood+dial+chute+cup_b+collar+bellows+lid.png", 18, (7, 28, 25, 43))
pad = 18
W = a.width + b.width + pad * 3
H = a.height + pad * 2
c = Image.new("RGBA", (W, H), (0x8C, 0x88, 0x80, 255))
c.alpha_composite(a, (pad, pad))
c.alpha_composite(b, (pad * 2 + a.width, pad))
c.save(ART / "cup_ab.png")
print(c.size)
