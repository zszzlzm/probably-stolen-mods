import numpy as np
from PIL import Image
a = np.array(Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\stamp_original.png").convert("RGBA"))[:,:,3]
x0,x1,y0,y1 = 44,106,40,92
print("    " + "".join(str((x//10)%10) for x in range(x0,x1)))
print("    " + "".join(str(x%10) for x in range(x0,x1)))
for y in range(y0,y1):
    row = ""
    for x in range(x0,x1):
        v = a[y,x]
        row += "." if v==0 else ("#" if v>140 else ("+" if v>60 else "-"))
    print("%3d "%y + row)
