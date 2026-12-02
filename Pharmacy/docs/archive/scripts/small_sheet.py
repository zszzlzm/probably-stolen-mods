"""All 16x16 (one cell) sprites from the atlas, to check whether any bottle fits a single cell."""
import pathlib
from PIL import Image, ImageDraw
base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
src = base / "refs" / "vanilla_sprites"
picked = []
for p in sorted(src.glob("*.png")):
    im = Image.open(p).convert("RGBA")
    if im.size == (16, 16):
        picked.append((p.stem.split("_")[0], im))
S = 5
cols = 10
cw = 16 * S + 16
ch = 16 * S + 30
rows = (len(picked) + cols - 1) // cols
sheet = Image.new("RGBA", (cw * cols, ch * rows), (210, 205, 185, 255))
d = ImageDraw.Draw(sheet)
for i, (name, im) in enumerate(picked):
    cx, cy = (i % cols) * cw, (i // cols) * ch
    sheet.alpha_composite(im.resize((16 * S, 16 * S), Image.NEAREST), (cx + 8, cy + 16))
    d.text((cx + 4, cy + 2), name, fill=(20, 20, 20))
sheet.convert("RGB").save(base / "refs" / "small_sheet.png")
print("16x16 sprites:", len(picked))
