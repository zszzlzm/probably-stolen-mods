import numpy as np
from PIL import Image
base = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
a = np.array(Image.open(base + r"\art\stamp_original.png").convert("RGBA")).astype(int)
b = np.array(Image.open(base + r"\art\stamp_plate_v2.png").convert("RGBA")).astype(int)
da = np.abs(a[:,:,3] - b[:,:,3])
ys, xs = np.nonzero(da > 0)
print("alpha changed px:", len(ys), "/", a.shape[0]*a.shape[1])
print("alpha changed bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
print("max alpha delta:", int(da.max()))
mask = np.ones(da.shape, bool); mask[62:79, 44:104] = False
print("alpha changed outside plate bbox:", int(((da>0) & mask).sum()))
rgb = np.abs(a[:,:,:3] - b[:,:,:3]).max(axis=2)
print("rgb changed where alpha>0:", int(((rgb>0) & (a[:,:,3]>0)).sum()))
