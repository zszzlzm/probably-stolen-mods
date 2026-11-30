from PIL import Image
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
old = Image.open(base + r"\mod\Textures\Paper\cc_manual_stamp.png").convert("RGBA")
# NOTE: source already overwritten? use backup copy of original emblem from delivery
import os
bak = base + r"\art\stamp_original.png"
if not os.path.exists(bak):
    print("no backup")
new = Image.open(base + r"\art\stamp_emblem_new.png").convert("RGBA")
box = (40, 34, 110, 98)
def prep(im):
    w = Image.new("RGBA", im.size, (255,255,255,255)); w.alpha_composite(im)
    c = w.convert("RGB").crop(box)
    return c.resize((c.width*10, c.height*10), Image.LANCZOS)
a = prep(old); b = prep(new)
canvas = Image.new("RGB", (a.width*2+16, a.height), (255,255,255))
canvas.paste(a, (0,0)); canvas.paste(b, (a.width+16,0))
canvas.save(base + r"\art\stamp_emblem_pair.png")
print("ok")
