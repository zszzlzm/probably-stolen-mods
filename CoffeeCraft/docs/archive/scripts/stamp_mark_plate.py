from PIL import Image, ImageDraw
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
im = Image.open(base + r"\art\stamp_original.png").convert("RGBA")
w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
c = w.convert("RGB").crop((42, 56, 108, 84))
S = 10
big = c.resize((c.width*S, c.height*S), Image.LANCZOS)
d = ImageDraw.Draw(big)
marks = [
    ((57.0, 69.5), "1"),
    ((74.0, 75.0), "2"),
    ((74.0, 65.0), "3"),
    ((91.5, 70.5), "4"),
]
for (x, y), label in marks:
    px, py = (x-42)*S, (y-56)*S
    r = 15
    d.ellipse([px-r, py-r, px+r, py+r], outline=(0, 80, 200), width=3)
    d.text((px+18, py-8), label, fill=(0, 80, 200))
big.save(base + r"\art\stamp_plate_marks.png")
print(big.size)
