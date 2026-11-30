import numpy as np
from PIL import Image
p = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Paper\cc_manual_stamp.png"
im = Image.open(p).convert("RGBA")
arr = np.array(im)
a = arr[:,:,3]
print("unique rgba colours:", len({tuple(px) for px in arr.reshape(-1,4).tolist()}))
print("rgb sample:", tuple(arr[a>0][0][:3]))
print("alpha values:", np.unique(a)[:20], "... total", len(np.unique(a)))
print("alpha mean over ink:", round(float(a[a>0].mean()),1))
cx, cy = 74.5, 68.5
H,W = a.shape
yy,xx = np.mgrid[0:H,0:W]
r = np.hypot(xx-cx, yy-cy)
print("ink frac r<27:", round(float((a[r<27]>0).mean()),3))
print("ink frac 27..40:", round(float((a[(r>27)&(r<40)]>0).mean()),3))
print("ink frac 42..50:", round(float((a[(r>42)&(r<50)]>0).mean()),3))
print("ink frac 50..60:", round(float((a[(r>50)&(r<60)]>0).mean()),3))
# bbox of emblem ink r<27
m = (a>0)&(r<27)
ys,xs = np.nonzero(m)
print("emblem bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
