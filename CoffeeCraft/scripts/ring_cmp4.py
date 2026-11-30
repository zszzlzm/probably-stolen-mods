from PIL import Image
import pathlib
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
im = Image.open(P / "cc_manual_page.png").convert("RGBA")
mine = im.crop((0, 100, 40, 140)).resize((160, 160), Image.NEAREST)
ref = Image.open(ART / "ref_ring.png").convert("RGBA")
# 参考那张是 12x 的 34x16
ref_small = ref.resize((int(ref.width / 12 * 4), int(ref.height / 12 * 4)), Image.NEAREST)
H = max(mine.height, ref_small.height)
sheet = Image.new("RGBA", (mine.width + ref_small.width + 24, H), (0x20, 0x1C, 0x28, 255))
sheet.alpha_composite(mine, (0, 0))
sheet.alpha_composite(ref_small, (mine.width + 24, 0))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(ART / "ring_cmp4.png")
print(sheet.size)
