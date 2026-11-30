from PIL import Image
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
new = Image.open(base + r"\mod\Textures\Paper\cc_manual_stamp.png").convert("RGBA")
old = Image.open(base + r"\art\stamp_original.png").convert("RGBA")
def flat(im):
    w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im); return w.convert("RGB")
def emblem(im, s=9):
    c = flat(im).crop((46, 36, 104, 96))
    return c.resize((c.width*s, c.height*s), Image.LANCZOS)
a = emblem(old); b = emblem(new)
canvas = Image.new("RGB", (a.width*2+14, a.height), (255,255,255))
canvas.paste(a, (0,0)); canvas.paste(b, (a.width+14,0))
canvas.save(base + r"\art\stamp_before_after.png")
flat(new).resize((new.width*2, new.height*2), Image.LANCZOS).save(base + r"\art\stamp_final_x2.png")
print("ok")
