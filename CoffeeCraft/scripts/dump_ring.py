import numpy as np
from PIL import Image
a = np.array(Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\refs\vanilla\scenarios\icons_chemist.png").convert("RGBA"))
m = a[:,:,3] > 0
yy, xx = np.mgrid[0:19,0:19]
r = np.hypot(xx-9.0, yy-9.0)
ring = m & (r > 7.3)
for y in range(19):
    print('    "' + "".join("#" if ring[y,x] else "." for x in range(19)) + '",')
print("ink", int(ring.sum()))
