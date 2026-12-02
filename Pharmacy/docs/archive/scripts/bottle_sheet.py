"""Pick the bottle-shaped sprites out of the vanilla atlas and lay them out for review."""
import pathlib
import shutil
from PIL import Image, ImageDraw

base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
src = base / "refs" / "vanilla_sprites"
out = base / "refs" / "vanilla_bottles"
out.mkdir(parents=True, exist_ok=True)

picked = []
for p in sorted(src.glob("*.png")):
    im = Image.open(p).convert("RGBA")
    w, h = im.size
    if h >= 20 and h >= w * 1.25:
        picked.append((p, im))
picked.sort(key=lambda t: (t[1].width * t[1].height, t[0].stem))

S = 7
cols = 6
cw = max(im.width for _, im in picked) * S + 24
ch = max(im.height for _, im in picked) * S + 40
rows = (len(picked) + cols - 1) // cols
sheet = Image.new("RGBA", (cw * cols, ch * rows), (210, 205, 185, 255))
d = ImageDraw.Draw(sheet)
for i, (p, im) in enumerate(picked):
    cx, cy = (i % cols) * cw, (i // cols) * ch
    big = im.resize((im.width * S, im.height * S), Image.NEAREST)
    sheet.alpha_composite(big, (cx + (cw - big.width) // 2, cy + 18))
    d.text((cx + 6, cy + 4), f"{p.stem.split('_')[0]}  {im.width}x{im.height}", fill=(20, 20, 20))
    shutil.copy2(p, out / f"{p.stem.split('_')[0]}_bottle.png")
sheet.convert("RGB").save(base / "refs" / "bottle_sheet.png")
print("bottles", len(picked), "->", out)
for p, im in picked:
    print(" ", p.stem.split('_')[0], im.size)
