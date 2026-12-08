"""生成「水培芦苇保留有机废物模组」的两张贴图（纯手排像素，不调模型）。

    python scripts/gen_icon.py

产出（定稿，进 mod/）：
  mod/Textures/Items/hmf_module.png   16x64  模块物品图（和原版 farm_module_l6 同尺寸/同构造语言）
  mod/Textures/Items/hmf_card.png     48x48  研究站解锁卡图标（同一套构造，放大版）

草稿（refs/，可随时删）：两张图的 8 倍放大，方便肉眼检查。

构造照 docs/SPRITES.md：1 px 外描边 #292234、左上光源、无抗锯齿（alpha 只有 0/255）、单张 ≤8 色。
和原版模块的差别只在「面板」：原版是一整块平的绿色，这里上半段是矿物质灰、下半段是有机废物棕，
中间 1 px 暗缝——读法就是「矿物质被滤掉（灰）、有机废物放过去（棕）」，也就是这个模块干的事。
"""
import pathlib

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "mod" / "Textures" / "Items"
DRAFT = ROOT / "refs" / "icon"

K = (41, 34, 52, 255)      # 外描边（原版 #292234）
E = (50, 70, 56, 255)      # 深绿：针脚间隙 / 缝 / 走线断口
C = (61, 130, 63, 255)     # 中绿：板面
D = (132, 186, 81, 255)    # 亮绿：走线（左上光源）
F = (187, 145, 101, 255)   # 针脚（黄铜）
M = (172, 172, 160, 255)   # 矿物质灰（偏冷，避免读成米色标签）
O = (149, 92, 75, 255)     # 有机废物棕


def _blank(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def draw_strip(img, x0, y0, height, width, pin_w=1, panel_frac=0.62):
    """画一条竖直模块：上下切角、左针脚列、板面走线、双色面板。"""
    px = img.load()
    chamfer = max(2, height // 18)

    def right_edge(row):
        if row < chamfer:
            return width - 1 - (chamfer - row)
        if row > height - 1 - chamfer:
            return width - 1 - (row - (height - 1 - chamfer))
        return width - 1

    panel_x0 = int(width * panel_frac)
    split_row = int(height * 0.60)   # 矿物质段 / 有机废物段的分界
    face_x0 = 1 + pin_w + 1          # 针脚 + 阴影之后
    trace_a = face_x0 + 1
    trace_b = face_x0 + 4

    for row in range(height):
        re_ = right_edge(row)
        in_panel_rows = chamfer + 1 <= row <= height - chamfer - 2
        for x in range(re_ + 1):
            gx, gy = x0 + x, y0 + row
            if x == 0 or x == re_ or row == 0 or row == height - 1:
                px[gx, gy] = K
            elif x <= pin_w:
                # 针脚列：隔行黄铜 / 深绿，读起来像插脚
                px[gx, gy] = F if row % 2 == 0 else E
            elif x == pin_w + 1:
                px[gx, gy] = E           # 针脚与板面之间的阴影
            elif x >= panel_x0 and in_panel_rows:
                if row == split_row:
                    px[gx, gy] = E       # 灰 / 棕之间的 1 px 缝
                elif row < split_row:
                    px[gx, gy] = M       # 矿物质段
                else:
                    px[gx, gy] = O       # 有机废物段
            else:
                # 板面走线：两条竖向亮绿，隔几行断一次，再点几处焊点
                if x in (trace_a, trace_b) and row % 5 != 0:
                    px[gx, gy] = D
                elif x == trace_a + 1 and row % 7 in (2, 3):
                    px[gx, gy] = E
                elif x == trace_b - 1 and row % 11 == 4:
                    px[gx, gy] = E
                else:
                    px[gx, gy] = C


def build_module():
    img = _blank(16, 64)
    draw_strip(img, 1, 5, 54, 14, pin_w=1)
    return img


def build_card():
    img = _blank(48, 48)
    draw_strip(img, 11, 2, 44, 26, pin_w=2)
    return img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DRAFT.mkdir(parents=True, exist_ok=True)

    module = build_module()
    card = build_card()

    module.save(OUT / "hmf_module.png")
    card.save(OUT / "hmf_card.png")

    module.resize((module.width * 8, module.height * 8), Image.NEAREST).save(DRAFT / "hmf_module_x8.png")
    card.resize((card.width * 8, card.height * 8), Image.NEAREST).save(DRAFT / "hmf_card_x8.png")

    for name, im in (("hmf_module", module), ("hmf_card", card)):
        colors = {p for p in im.getdata() if p[3] > 0}
        print(f"{name}: {im.size} {len(colors)} colors")


if __name__ == "__main__":
    main()
