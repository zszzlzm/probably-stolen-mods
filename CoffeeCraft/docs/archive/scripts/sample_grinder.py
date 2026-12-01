# -*- coding: utf-8 -*-
from PIL import Image
im = Image.open(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft\art\ref_grinder_user.png").convert("RGB")
pts = {
 "lid_top":(165,60), "lid_top_l":(115,50), "lid_rim_r":(245,85), "lid_side":(160,108),
 "bel_hi":(115,150), "bel_groove":(170,180), "bel_dark":(252,205),
 "collar":(150,382), "dial_black":(100,440), "dial_lip":(205,398),
 "body_hi":(95,700), "body_mid":(160,700), "body_dark":(232,752),
 "chute_hi":(130,520), "chute_flap":(120,470), "stain":(215,560),
 "cup_rim":(60,880), "cup_body":(85,955), "cup_in":(150,880),
 "wood":(120,1150), "plate":(250,1000),
}
px = im.load()
for k,(x,y) in pts.items():
    r=g=b=n=0
    for dy in range(-3,4):
        for dx in range(-3,4):
            p = px[x+dx, y+dy]; r+=p[0]; g+=p[1]; b+=p[2]; n+=1
    print("%-11s #%02X%02X%02X  (%d,%d)" % (k, r//n, g//n, b//n, x, y))
