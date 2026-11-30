import numpy as np
from PIL import Image
p = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\mod\Textures\Paper\cc_manual_stamp.png"
a = np.array(Image.open(p).convert("RGBA"))[:,:,3]
cx, cy = 74.5, 68.5
H,W = a.shape
yy,xx = np.mgrid[0:H,0:W]
r = np.hypot(xx-cx, yy-cy)
core = a[r<18]
print("r<18 ink alpha: mean", round(float(core[core>0].mean()),1), "max", int(core.max()))
print("hist", np.histogram(core[core>0], bins=[0,50,100,150,200,256])[0])
ring = a[(r>52)&(r<59)]
print("ring 52-59 alpha mean", round(float(ring[ring>0].mean()),1))
