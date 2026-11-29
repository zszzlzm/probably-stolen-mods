import colorsys, os
from PIL import Image
ROOT = r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft"
A = os.path.join(ROOT, "art")
V = os.path.join(ROOT, "refs", "vanilla", "coffee_bean.png")
VAN = {(0x29,0x22,0x34):0,(0x39,0x2e,0x3c):1,(0x64,0x34,0x3b):2,(0x7d,0x4f,0x4a):3,(0xa9,0x68,0x47):4}
photo = [(0x2e,0x30,0x07),(0x43,0x4f,0x0e),(0x6b,0x73,0x32),(0x9c,0x9e,0x5d),(0xc5,0xc4,0x91)]

def shift(c, deg):
    r,g,b = [x/255 for x in c]
    h,s,v = colorsys.rgb_to_hsv(r,g,b)
    h = (h + deg/360.0) % 1.0
    r,g,b = colorsys.hsv_to_rgb(h,s,v)
    return (int(r*255+.5),int(g*255+.5),int(b*255+.5))

src = Image.open(V).convert("RGBA")
def paint(ramp, name):
    out = src.copy(); px = out.load()
    for y in range(16):
        for x in range(16):
            r,g,b,a = px[x,y]
            if a == 255: px[x,y] = ramp[VAN[(r,g,b)]] + (255,)
    out.save(os.path.join(A, "bean_"+name+".png"))
    return out

k = [shift(c, 12) for c in photo]
m = [shift(c, 20) for c in photo]
ik = paint(k, "k_h80"); im_ = paint(m, "m_h88")
print("photo:", " ".join("#%02x%02x%02x" % c for c in photo))
print("k +12:", " ".join("#%02x%02x%02x" % c for c in k))
print("m +20:", " ".join("#%02x%02x%02x" % c for c in m))

ims = [Image.open(p).convert("RGBA") for p in [V, os.path.join(A,"bean_d_jade_hi.png"), os.path.join(A,"bean_j_photo.png"), os.path.join(A,"bean_k_h80.png"), os.path.join(A,"bean_m_h88.png")]]
sc,gap=10,12
c = Image.new("RGBA",(len(ims)*(160+gap)+gap,160+gap*2),(0x1b,0x1b,0x1f,255))
x=gap
for i in ims: c.alpha_composite(i.resize((160,160),0),(x,gap)); x+=160+gap
c.save(os.path.join(A,"bean_compare5.png"))
