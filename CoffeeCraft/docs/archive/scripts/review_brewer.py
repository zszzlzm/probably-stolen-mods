from PIL import Image
import pathlib, sys
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
def tile(name, s, box):
    im = Image.open(ART / name).convert("RGBA")
    if box:
        im = im.crop(box)
    else:
        b = im.split()[3].getbbox()
        im = im.crop(b) if b else im
    return im.resize((im.width * s, im.height * s), Image.NEAREST)

name = sys.argv[1]
box = tuple(int(v) for v in sys.argv[2:6]) if len(sys.argv) >= 6 else None
t = tile(name, 10, box)
ref = Image.open(ART / "ref_brewer_user.png").convert("RGB").crop((0, 0, 1300, 320))
ref = ref.resize((int(ref.width * t.height / ref.height), t.height), Image.LANCZOS)
pad = 14
W = t.width + pad * 3 + ref.width
c = Image.new("RGBA", (W, t.height + pad * 2), (0x8C, 0x88, 0x80, 255))
c.alpha_composite(t, (pad, pad))
c.alpha_composite(ref.convert("RGBA"), (pad * 2 + t.width, pad))
c.save(ART / "review.png")
print(c.size)
