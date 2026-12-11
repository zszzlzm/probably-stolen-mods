import pathlib
from PIL import Image
src = pathlib.Path(r"C:\Users\zszzl\.dsh\attachments\v1\objects\74\74da7e7f51ab2daa70ea0c884fbe3460b285d6340c97637241b9857562dd36c3")
im = Image.open(src).convert("RGB")
print("user image", im.size)
w, h = im.size
left = im.crop((0, 0, w // 2, h))
right = im.crop((w // 2, 0, w, h))
left.save(pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "tmp" / "_user_left.png")
right.save(pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "AutoFilter" / "tmp" / "_user_right.png")
print("halves", left.size)
