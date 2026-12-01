import numpy as np
from PIL import Image
p = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Paper\cc_manual_stamp.png"
im = Image.open(p).convert("RGBA")
a = np.array(im)[:,:,3].astype(float)/255.0
ys, xs = np.nonzero(a>0.02)
print("bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
cx, cy = (xs.min()+xs.max())/2, (ys.min()+ys.max())/2
print("centre", cx, cy)
H,W = a.shape
yy,xx = np.mgrid[0:H,0:W]
r = np.hypot(xx-cx, yy-cy)
print("radial coverage (r : frac of pixels at that radius with ink)")
for rr in range(0, 76):
    m = (r>=rr-0.5)&(r<rr+0.5)
    if m.sum()==0: continue
    print(rr, round(float((a[m]>0.3).mean()),3))
