"""生成「垃圾订购」的两张贴图（纯手排像素，不调模型）。

    python scripts/gen_icon.py

产出：
  mod/Textures/Items/jo_scrap.png   48x48  人脉网络卡的图标（一箱垃圾）
  （草稿）refs/icon/jo_scrap_x8.png  8 倍放大，方便肉眼检查

配色照原版垃圾/废金属（`Items/items_material` 的 `scrap_metal_2`）：青灰金属 + 锈红 + 深描边，
形状也是原版那套「几块带斜边的板子堆在一起」的语言——玩家一眼能认出这是垃圾，而不是一张新卡。
额外加一条箱沿，让它读起来像「一箱送来的货」而不是散落的一堆。
"""
import pathlib

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "mod" / "Textures" / "Items"
DRAFT = ROOT / "refs" / "icon"

K = (41, 34, 52, 255)      # 外描边（原版 #292234）
METAL = (68, 70, 76, 255)
METAL_LIGHT = (95, 104, 104, 255)
METAL_PALE = (121, 116, 110, 255)
RUST = (133, 55, 55, 255)
RUST_DARK = (100, 52, 59, 255)
RUST_LIGHT = (155, 74, 61, 255)
CRATE = (58, 62, 70, 255)


def outline(img):
    """任一像素的四邻里有透明像素 -> 描边。这样形状可以随手画，边永远干净。"""
    px = img.load()
    w, h = img.size
    edges = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or nx >= w or ny >= h or px[nx, ny][3] == 0:
                    edges.append((x, y))
                    break
    for x, y in edges:
        px[x, y] = K


def build():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 箱子：先说「这是一箱货」
    d.polygon([(7, 28), (40, 28), (40, 43), (7, 43)], fill=CRATE)
    d.rectangle([7, 28, 40, 30], fill=METAL)          # 箱口朝上的亮边
    d.line([(23, 31), (23, 42)], fill=K)              # 中间那道箍
    d.line([(10, 38), (19, 38)], fill=METAL)          # 箱面上一点磨痕，别让正面太干净

    # 箱口里先垫一层「内容物」，否则板子与箱沿之间会露透明缝
    d.polygon([(8, 24), (39, 24), (39, 30), (8, 30)], fill=METAL)

    # 垃圾：三块带斜边的板子 + 一根料条，照原版 scrap_metal_2 的体积语言
    d.polygon([(9, 20), (20, 12), (27, 18), (22, 29), (11, 29)], fill=METAL_LIGHT)
    d.polygon([(10, 20), (20, 13), (20, 18), (12, 25)], fill=METAL_PALE)   # 左上受光面
    d.polygon([(24, 26), (31, 9), (41, 13), (37, 28)], fill=RUST)
    d.polygon([(31, 10), (41, 14), (40, 17), (32, 14)], fill=RUST_LIGHT)   # 顶面高光
    d.polygon([(27, 24), (38, 23), (43, 28), (30, 30)], fill=RUST_DARK)
    d.rectangle([11, 24, 22, 26], fill=METAL)                              # 横着的一根
    d.point([(15, 15), (16, 15), (34, 12)], fill=METAL_PALE)

    outline(img)

    # 原版物品图都铺一层 (0,0,0,3) 的底，网络卡图标也照做：
    # 既保留透明观感，又让 48×48 的占格/采样行为和原版一致。
    base = Image.new("RGBA", img.size, (0, 0, 0, 3))
    base.alpha_composite(img)
    return base


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DRAFT.mkdir(parents=True, exist_ok=True)
    icon = build()
    icon.save(OUT / "jo_scrap.png")
    icon.resize((icon.width * 8, icon.height * 8), Image.NEAREST).save(DRAFT / "jo_scrap_x8.png")
    pixels = icon.get_flattened_data() if hasattr(icon, "get_flattened_data") else icon.getdata()
    colors = {p for p in pixels if p[3] > 0}
    print(f"jo_scrap: {icon.size} {len(colors)} colors")


if __name__ == "__main__":
    main()
