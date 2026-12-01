from PIL import Image, ImageDraw
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
def crop(p, s=11):
    im = Image.open(base + p).convert("RGBA")
    w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
    c = w.convert("RGB").crop((43, 40, 105, 92))
    return c.resize((c.width*s, c.height*s), Image.LANCZOS)
a = crop(r"\art\stamp_original.png"); b = crop(r"\mod\Textures\Paper\cc_manual_stamp.png")
canvas = Image.new("RGB", (a.width*2+16, a.height+24), (255,255,255))
canvas.paste(a, (0, 24)); canvas.paste(b, (a.width+16, 24))
d = ImageDraw.Draw(canvas)
d.text((6, 6), "before", fill=(0,0,0)); d.text((a.width+22, 6), "after (only the plate changed)", fill=(0,0,0))
canvas.save(base + r"\art\stamp_plate_final.png")
print(canvas.size)
