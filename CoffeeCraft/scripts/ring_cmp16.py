from PIL import Image
import pathlib
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\ca\cac163eb4ca834383831cb3619426a82949ef028931740c879c7c46588774424"
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
mine = Image.open(P / "cc_manual_page.png").convert("RGBA").crop((0, 24, 34, 36))
theirs = Image.open(SRC).convert("RGBA").crop((0, 192, 34, 204))
S = 14
m = mine.resize((mine.width * S, mine.height * S), Image.NEAREST)
t = theirs.resize((theirs.width * S, theirs.height * S), Image.NEAREST)
sheet = Image.new("RGBA", (m.width + t.width + 24, m.height), (0x20, 0x1C, 0x28, 255))
sheet.alpha_composite(m, (0, 0))
sheet.alpha_composite(t, (m.width + 24, 0))
sheet.save(ART / "ring_cmp16.png")
print(sheet.size)
