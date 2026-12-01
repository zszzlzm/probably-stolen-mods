from PIL import Image
import pathlib
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
im = Image.open(P / "cc_art_cup.png").convert("RGBA")
c = Image.new("RGBA", (im.width, im.height), (0xC4, 0xC4, 0xB0, 255))
c.alpha_composite(im)
c.resize((c.width * 4, c.height * 4), Image.LANCZOS).save(ART / "cup_zoom.png")
print(c.size)
