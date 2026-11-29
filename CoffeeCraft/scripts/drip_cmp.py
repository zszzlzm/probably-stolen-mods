from PIL import Image
import pathlib
ART = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft") / "art"
im = Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Items\cc_brewer.png").convert("RGBA")
c = im.crop((5, 43, 42, 63))
t = c.resize((c.width * 16, c.height * 16), Image.NEAREST)
ref = Image.open(r"C:\Users\zszzl\.dsh\attachments\v1\objects\37\37d6f01c3f799ab25214197367ca38e311d566d187dc2f5df632a6d904dac15e").convert("RGB")
ref = ref.crop((330, 330, 2160, 1330))
ref = ref.resize((int(ref.width * t.height / ref.height), t.height), Image.LANCZOS)
W = t.width + ref.width + 54
canvas = Image.new("RGBA", (W, t.height + 30), (0x8C, 0x88, 0x80, 255))
canvas.alpha_composite(t, (18, 15))
canvas.alpha_composite(ref.convert("RGBA"), (t.width + 36, 15))
canvas.save(ART / "drip_cmp.png")
print(canvas.size)
