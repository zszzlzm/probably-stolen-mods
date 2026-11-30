from PIL import Image, ImageDraw
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
def crop(p, box, s=9):
    im = Image.open(base + p).convert("RGBA")
    w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
    c = w.convert("RGB").crop(box)
    return c.resize((c.width*s, c.height*s), Image.LANCZOS)
box = (42, 56, 108, 84)
a = crop(r"\art\stamp_original.png", box)
b = crop(r"\art\stamp_emblem_new.png", box)
c = crop(r"\art\stamp_plate_v2.png", box)
canvas = Image.new("RGB", (a.width*3+32, a.height+26), (255,255,255))
for i, im in enumerate((a, b, c)):
    canvas.paste(im, (i*(a.width+16), 26))
d = ImageDraw.Draw(canvas)
for i, t in enumerate(("A original", "B my redraw", "C plate B + original cup")):
    d.text((i*(a.width+16)+6, 6), t, fill=(0,0,0))
canvas.save(base + r"\art\stamp_plate_abc.png")
im = Image.open(base + r"\art\stamp_plate_v2.png").convert("RGBA")
w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
w.convert("RGB").resize((im.width*2, im.height*2), Image.LANCZOS).save(base + r"\art\stamp_plate_v2_x2.png")
print(canvas.size)
