from PIL import Image
import pathlib
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
im = Image.open(P / "cc_art_roaster.png").convert("RGBA")
c = Image.new("RGBA", (im.width, im.height), (0xC4, 0xC4, 0xB0, 255))
c.alpha_composite(im)
c.resize((c.width * 3, c.height * 3), Image.LANCZOS).save(ART / "art_roaster_x3.png")
print("ok")
