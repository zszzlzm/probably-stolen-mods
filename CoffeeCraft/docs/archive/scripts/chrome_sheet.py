from PIL import Image
import pathlib
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
names = ["cc_btn_close", "cc_btn_zoom", "cc_btn_left", "cc_btn_right"]
tiles = []
for n in names:
    im = Image.open(P / (n + ".png")).convert("RGBA")
    tiles.append(im.resize((im.width * 8, im.height * 8), Image.NEAREST))
rule = Image.open(P / "cc_manual_rule.png").convert("RGBA")
rt = rule.resize((rule.width * 2, rule.height * 4), Image.NEAREST)
W = sum(t.width for t in tiles) + 20 * (len(tiles) + 1)
H = max(t.height for t in tiles) + 40 + rt.height
c = Image.new("RGBA", (W, H), (0xC4, 0xC4, 0xB0, 255))
x = 20
for t in tiles:
    c.alpha_composite(t, (x, 20))
    x += t.width + 20
c.alpha_composite(rt, (20, max(t.height for t in tiles) + 30))
c.save(ART / "chrome_sheet.png")
print(c.size)
