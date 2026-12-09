"""生成「买垃圾」图标（纯手排像素，不调模型）。

    python scripts/gen_icon.py

产出：
  mod/Textures/Items/jo_scrap.png   36x36  人脉网络卡的图标（一箱垃圾）
  （草稿）refs/icon/jo_scrap_x8.png  8 倍放大，方便肉眼检查

尺寸为什么是 36 而不是 48：原版 40 多个网络图标（`networkIcons` 图集）实测全是 36x36，
`WildNetworkUI.BuildSlot` 的 icon rect 是 72x72 且 `preserveAspect = true`，
36 整数 2 倍正好填满；48 会以 1.5 倍非整数放大而发糊。

构图：箱子四壁贴边（2px），垃圾在箱内 32x32 撑满——
L 形弯管贴后壁、斜板 30 度斜置、横管两端贴壁并压住前壁、碎片与亮片填空。
每件单独 1px `#292234` 描边（照原版 junk 贴图的主色，它 321px 全是描边）。
36x36 上画不下原版那三件的细节，靠「形体多样 + 明暗分明 + 四边顶满」表达「杂」。
"""
import pathlib
from collections import Counter

from PIL import Image, ImageDraw

import parts_lib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "mod" / "Textures" / "Items"
DRAFT = ROOT / "refs" / "icon"

N = 36
K = (41, 34, 52, 255)          # 描边（原版 #292234）

# 箱：光从前上方照进来，后壁最亮、前壁最暗、箱底最沉
BACK_L = (111, 120, 131, 255)
BACK = (95, 104, 104, 255)
LEFT = (74, 80, 87, 255)
RIGHT = (67, 73, 80, 255)
FRONT = (61, 67, 74, 255)
FRONT_L = (77, 84, 92, 255)
FLOOR = (52, 59, 69, 255)
SHADOW = (38, 45, 55, 255)     # 后壁投在箱底的影；也是管口内壁
SEAM = (24, 28, 34, 255)       # 箱底拼板缝；也是壁与底的交界
SEAM_L = (74, 82, 94, 255)     # 缝下沿 1px 亮线 = 纸板厚度
JUNC = SEAM

# 废料色：照原版 scrap_metal_2 / scrap_metal
CYAN = (95, 122, 128, 255)
CYAN_L = (143, 165, 170, 255)
CYAN_D = (58, 74, 80, 255)
RUST = (133, 55, 55, 255)
RUST_L = (155, 74, 61, 255)
RUST_H = (178, 92, 75, 255)
RUST_D = (100, 52, 59, 255)
METAL = (95, 104, 104, 255)
METAL_L = (138, 148, 154, 255)
METAL_D = (61, 67, 74, 255)
METAL_E = (74, 80, 87, 255)
PIT = SHADOW                 # 管口内壁
OLIVE = (77, 84, 56, 255)
OLIVE_L = (109, 117, 80, 255)
PALE = (121, 116, 110, 255)
PALE_L = (168, 167, 156, 255)


def outline(img):
    """任一像素的四邻里有透明像素 -> 描边。先收集再统一涂，
    边扫边涂会把刚涂上的描边当成内容，整张被吃掉。"""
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


def piece(layer, draw_fn):
    """画一件东西：单独一层 -> 描边 -> 叠上去。这样每件都有自己的轮廓，
    后画的会压住先画的描边，前后关系自然成立。"""
    tmp = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(tmp))
    outline(tmp)
    layer.alpha_composite(tmp)


def box():
    im = Image.new("RGBA", (N, N), FLOOR)
    d = ImageDraw.Draw(im)
    # 箱底拼板：两横 + 一竖错缝
    d.line([(2, 13), (N - 3, 13)], fill=SEAM)
    d.line([(2, 14), (N - 3, 14)], fill=SEAM_L)
    d.line([(2, 22), (N - 3, 22)], fill=SEAM)
    d.line([(2, 23), (N - 3, 23)], fill=SEAM_L)
    d.line([(20, 14), (20, 22)], fill=SEAM)
    d.line([(21, 14), (21, 22)], fill=SEAM_L)
    d.rectangle([2, 2, N - 3, 3], fill=SHADOW)
    # 四壁
    d.rectangle([0, 0, N - 1, 1], fill=BACK)
    d.rectangle([0, 0, N - 1, 0], fill=BACK_L)
    d.rectangle([0, 0, 1, N - 1], fill=LEFT)
    d.rectangle([N - 2, 0, N - 1, N - 1], fill=RIGHT)
    d.rectangle([0, N - 3, N - 1, N - 1], fill=FRONT)
    # 壁与底的交界（深度）
    d.line([(0, 2), (N - 1, 2)], fill=JUNC)
    d.line([(2, 0), (2, N - 1)], fill=JUNC)
    d.line([(N - 3, 0), (N - 3, N - 1)], fill=JUNC)
    d.line([(0, N - 3), (N - 1, N - 3)], fill=JUNC)
    return im


# 箱内小件的叠放表：(件名, 箱内相对 x, y, 旋转) —— 顺序 = 从后往前。
# 坐标是箱内相对坐标（0..31），落图时 +2 进四壁内侧；y 可以给负数让件越过后壁。
# 单独抽成模块级常量，好让诊断脚本算「每件还剩多少可见像素」，不至于嘴上说用了、实际被压没。
LAYOUT = [
    # 后层：两件大的先占住上半
    ("crate", 0, -1, None),                    # 后左：木箱，顶边被后壁挡掉
    ("cloth", 15, -2, None),                   # 后右：帆布越过箱沿搭在壁上（只用这一块布）
    ("barrel", -2, 7, None),                   # 左：圆桶，左沿被箱壁切掉
    ("wheel", 19, 8, None),                    # 右：轮胎，压住帆布下摆
    # 中层：压住后层的下沿
    ("can", 12, 13, None),                     # 中：铁罐（全图唯一高饱和色）
    ("pipe", 1, 24, None),                     # 左下：弯管横着，下沿被前壁挡
    ("plate", 18, 18, None),                   # 右下：铁板压住右下角
    # 最上层：三块碎屑，位置由 tmp/opt_layout.py 搜出来（右下填满、桶边不挤）
    ("wood_chip", 11, 25, None),
    ("metal_chip", 21, 24, None),
    ("rag_ball", 7, 15, None),
]


def junk():
    """箱内的垃圾：按「后 -> 前」一层层叠小件（LAYOUT 表，parts_lib 里的每一件）。

    三条硬约束（v1 就是栽在这里，读成了"摆格子"）：
      1. 每件必须和邻居**压住 2px 以上**，不能只挨着；留均匀缝 = 货架。
      2. 位置**不许对齐成行**，各件的 y 要错开。
      3. 允许件被四壁**切掉一角**（塞满的箱子本来就会挡掉一部分）。
    """
    parts = parts_lib.build_all()
    layer = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    for name, rx, ry, rot in LAYOUT:
        im = parts[name]
        if rot:
            im = im.transpose(rot)
        layer.alpha_composite(im, (rx + 2, ry + 2))

    # 零碎小屑：只补看得见的缝，不撒满（撒满会变噪点）
    d = ImageDraw.Draw(layer)
    for x, y in ((17, 11), (29, 18), (3, 15)):
        d.point((x, y), fill=K)
    return layer


def deorphan(img, passes=4):
    """清掉「八邻没有同色」的孤立像素（不只描边色，任何颜色）。

    叠件时小件的边角会留下一颗孤零零的亮/暗点，1x 看在眼里就是噪点。
    规则：八邻里没有任何同色、且有非空邻居 -> 换成四邻里出现最多的邻色。
    迭代几轮，因为改一个点可能让旁边变成新的孤点。真实的结构线（上下左右连着的）不会被碰。
    """
    px = img.load()
    w, h = img.size
    total = 0
    for _ in range(passes):
        fix = []
        for y in range(h):
            for x in range(w):
                c = px[x, y]
                if c[3] == 0:
                    continue
                has_same = False
                near = []
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = x + dx, y + dy
                        if not (0 <= nx < w and 0 <= ny < h):
                            continue
                        nb = px[nx, ny]
                        if nb[3] == 0:
                            continue
                        if nb == c:
                            has_same = True
                        near.append(nb)
                if has_same or not near:
                    continue
                fix.append((x, y, Counter(near).most_common(1)[0][0]))
        if not fix:
            break
        for x, y, col in fix:
            px[x, y] = col
        total += len(fix)
    return total


def build():
    img = box()
    img.alpha_composite(junk())
    # 前壁沿口压在最前：垃圾在壁后面，壁沿还在前面。
    # 用壁与底交界那条暗线（JUNC #181c22）而不是亮唇——亮唇在 1x 下会成一条灰线，
    # 和"其他边缘都是暗线"不一致。暗线同样能切断垃圾下沿，且更像箱口。
    ImageDraw.Draw(img).line([(0, N - 3), (N - 1, N - 3)], fill=JUNC)
    fixed = deorphan(img)
    # 原版物品图都铺一层 (0,0,0,3) 的底，网络卡图标也照做：
    # 既保留透明观感，又让采样行为和原版一致。
    base = Image.new("RGBA", img.size, (0, 0, 0, 3))
    base.alpha_composite(img)
    print(f"deorphan: 修掉 {fixed} 个孤立描边点")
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
