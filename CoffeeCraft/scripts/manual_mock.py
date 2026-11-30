from PIL import Image
import pathlib
P = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "mod" / "Textures" / "Paper"
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"

page = Image.open(P / "cc_manual_page.png").convert("RGBA")
sheet = Image.new("RGBA", (page.width + 40, page.height + 40), (0x2B, 0x25, 0x30, 255))
sheet.alpha_composite(page, (20, 20))

def put(name, x, y):
    im = Image.open(P / name).convert("RGBA")
    sheet.alpha_composite(im, (20 + x, 20 + y))

put("cc_btn_zoom.png", 246, 12)
put("cc_btn_close.png", 278, 12)
rule = Image.open(P / "cc_manual_rule.png").convert("RGBA")
rule = rule.resize((254, 4), Image.LANCZOS)
sheet.alpha_composite(rule, (20 + 30, 20 + 52))
put("cc_btn_left.png", 108, 356)
put("cc_btn_right.png", 156, 358)
sheet.resize((sheet.width * 2, sheet.height * 2), Image.LANCZOS).save(ART / "manual_mock.png")
print(sheet.size)
