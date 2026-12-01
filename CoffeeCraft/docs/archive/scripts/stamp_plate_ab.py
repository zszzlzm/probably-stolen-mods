from PIL import Image, ImageDraw
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
def crop(p):
    im = Image.open(base + p).convert("RGBA")
    w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
    c = w.convert("RGB").crop((42, 56, 108, 84))
    return c.resize((c.width*9, c.height*9), Image.LANCZOS)
a = crop(r"\art\stamp_original.png")
b = crop(r"\art\stamp_emblem_new.png")
canvas = Image.new("RGB", (a.width*2+16, a.height+26), (255,255,255))
canvas.paste(a, (0, 26)); canvas.paste(b, (a.width+16, 26))
d = ImageDraw.Draw(canvas)
d.text((6, 6), "A  original", fill=(0,0,0))
d.text((a.width+22, 6), "B  my redraw", fill=(0,0,0))
canvas.save(base + r"\art\stamp_plate_ab.png")
print(canvas.size)
