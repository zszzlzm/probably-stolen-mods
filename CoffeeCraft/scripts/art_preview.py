from PIL import Image
import pathlib, sys
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
name = sys.argv[1]
out = sys.argv[2]
im = Image.open(P / (name + ".png")).convert("RGBA")
c = Image.new("RGBA", (im.width, im.height), (0xC4, 0xC4, 0xB0, 255))
c.alpha_composite(im)
c.resize((c.width * 3, c.height * 3), Image.LANCZOS).save(ART / out)
print(c.size)
