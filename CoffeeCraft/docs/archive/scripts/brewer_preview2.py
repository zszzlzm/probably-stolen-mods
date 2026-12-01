from PIL import Image
import pathlib
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
im = Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Items\cc_brewer.png").convert("RGBA")
b = im.split()[3].getbbox()
crop = im.crop(b)
tiles = [crop.resize((crop.width * s, crop.height * s), Image.NEAREST) for s in (2, 4, 8)]
tiles.append(crop.resize((crop.width * 10, crop.height * 10), Image.NEAREST))
pad = 16
H = max(t.height for t in tiles) + pad * 2
W = sum(t.width for t in tiles) + pad * (len(tiles) + 1)
c = Image.new("RGBA", (W, H), (0x8C, 0x88, 0x80, 255))
x = pad
for t in tiles:
    c.alpha_composite(t, (x, H - pad - t.height))
    x += t.width + pad
out = ART / "brewer_preview_v2.png"
c.save(str(out))
print(out)
