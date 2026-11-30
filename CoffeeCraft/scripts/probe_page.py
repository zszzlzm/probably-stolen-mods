from PIL import Image
SRC = r"C:\Users\zszzl\.dsh\attachments\v1\objects\ca\cac163eb4ca834383831cb3619426a82949ef028931740c879c7c46588774424"
im = Image.open(SRC).convert("RGBA")
px = im.load()
print("row 200:", [(x, px[x,200]) for x in range(0, 24, 2)])
print("row 118:", [(x, px[x,118]) for x in range(0, 26, 2)])
print("col 5:", [(y, px[5,y]) for y in range(0, 402, 50)])
print("corner:", [(p, px[p]) for p in [(0,0),(1,1),(313,0),(0,401),(313,401),(312,200),(150,401),(150,0)]])
