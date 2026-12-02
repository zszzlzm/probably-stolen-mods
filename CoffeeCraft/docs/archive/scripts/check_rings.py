import pathlib, numpy as np
from PIL import Image
d = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\refs\vanilla\scenarios")
rings = {}
for p in sorted(d.glob("icons_*.png")):
    a = np.array(Image.open(p).convert("RGBA"))
    m = a[:,:,3] > 0
    # ring = border band: keep pixels within 2 px of the border circle
    yy, xx = np.mgrid[0:19,0:19]
    r = np.hypot(xx-9.0, yy-9.0)
    ring = m & (r > 7.3)
    rings[p.stem] = ring
base_ring = rings["icons_chemist"]
for k, v in rings.items():
    print(k, "diff vs chemist:", int((v ^ base_ring).sum()), "px, ink:", int(v.sum()))
