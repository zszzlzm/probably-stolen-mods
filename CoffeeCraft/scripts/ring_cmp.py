from PIL import Image
import pathlib
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
im = Image.open(P / "cc_manual_page.png").convert("RGBA")
c = im.crop((0, 108, 40, 136))
c = c.resize((c.width * 10, c.height * 10), Image.NEAREST)
ref = Image.open(ART / "ref_ring.png").convert("RGBA")
H = max(c.height, ref.height)
sheet = Image.new("RGBA", (c.width + ref.width + 30, H), (0x20, 0x1C, 0x28, 255))
sheet.alpha_composite(c, (0, 0))
sheet.alpha_composite(ref, (c.width + 30, 0))
sheet.save(ART / "ring_cmp.png")
print(sheet.size)
