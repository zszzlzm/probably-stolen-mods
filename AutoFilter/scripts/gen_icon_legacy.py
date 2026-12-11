"""生成自动滤水机的机器贴图（纯手排像素，不调模型）。

    python scripts/gen_icon.py

产出：
  mod/Textures/Items/af_filter.png   48x48   机器物品图（3x3 格）
  refs/icon/af_filter_x8.png                 8 倍放大，方便肉眼检查

构图：**两个水罐就是整张图**，左右各 24px 等分，顶天立地铺满画布。
泵和滤芯仓是前层的一小块，直接叠在画好的罐子上，不单独占地。
  A 罐（左）装待滤的浊水，水位低；B 罐（右）装滤后的清水，水位高
  泵压在 A 罐右下，滤芯仓跨在两罐交界处偏上
不画集管、法兰、指示灯——48px 里塞五样东西就糊了。

规则照 docs/SPRITES.md 机器类：2px 黑 + 1px 藏青描边、左上光源、
alpha 只有 0/255、不加抗锯齿。
"""
import pathlib

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "mod" / "Textures" / "Items"
DRAFT = ROOT / "refs" / "icon"

# ---- 机器色板（docs/SPRITES.md §4）----------------------------------------
E = (0, 0, 0, 255)          # 最外 2px 黑
K = (41, 34, 52, 255)       # #292234 描边 / 凹槽深处
M = (39, 52, 86, 255)       # #273456 深藏青
m = (68, 70, 76, 255)       # #44464c 接缝 / 分模线
B = (95, 104, 104, 255)     # #5f6868 机身主色
D = (63, 74, 82, 255)       # #3f4a52 机身暗部
d = (54, 63, 74, 255)       # #363f4a 最深阴影
L = (136, 148, 138, 255)    # #88948a 亮斜面
w = (168, 174, 165, 255)    # #a8aea5 亮灰
C = (213, 210, 184, 255)    # #d5d2b8 米白（滤芯）
c = (185, 180, 154, 255)    # #b9b49a 米白暗部
G = (75, 91, 93, 255)       # #4b5b5d 玻璃
S = (128, 146, 155, 255)    # #80929b 玻璃反光
T = (39, 86, 84, 255)       # #275654 青暗（浊水）
t = (69, 145, 139, 255)     # #45918b 青亮（清水）
u = (111, 183, 168, 255)    # #6fb7a8 青高光
y = (213, 165, 74, 255)     # #d5a54a 琥珀（叶轮）

W = H = 48


def fill(im, x0, y0, x1, y1, col):
    ImageDraw.Draw(im).rectangle([x0, y0, x1, y1], fill=col)


def tank(im, x0, x1, water_top, water_col, surf_col):
    """水罐：4 行台阶收出椭圆顶 + 透明罐身 + 水位 + 左受光右背光。"""
    mid = (x0 + x1) // 2
    fill(im, mid - 4, 2, mid + 4, 2, L)          # 顶椭圆：11 -> 17 -> 21 -> 22
    fill(im, x0 + 3, 3, x1 - 3, 3, L)
    fill(im, x0 + 1, 4, x1 - 1, 4, L)
    fill(im, x0, 5, x1, 5, L)
    fill(im, x0, 6, x1, 44, G)                   # 罐身（玻璃）
    fill(im, x0 + 1, water_top, x1 - 1, 43, water_col)   # 水体
    fill(im, x0 + 1, water_top, x1 - 1, water_top, surf_col)   # 水面
    fill(im, x0 + 1, water_top + 1, x1 - 1, water_top + 1, water_col)
    fill(im, x0 + 1, 6, x0 + 1, 43, S)           # 左壁反光
    fill(im, x0 + 2, 6, x0 + 2, 43, G)           # 反光内侧回暗，避免读成描边
    fill(im, x1, 6, x1, 44, D)                   # 右壁背光
    fill(im, x0 + 1, 43, x1 - 1, 43, d)          # 罐底积垢


def build():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # ---- 两个水罐，各 22px 宽，铺满画布 ---------------------------------
    tank(im, 2, 23, 23, T, t)        # A 罐：浊水，水位低
    tank(im, 24, 45, 13, t, u)       # B 罐：清水，水位高
    # 两罐之间的分模线
    fill(im, 23, 4, 23, 44, K)
    fill(im, 24, 5, 24, 44, D)

    # ---- 前层：滤芯仓（跨两罐交界，偏上）--------------------------------
    fill(im, 19, 16, 27, 16, L)                  # 仓顶
    fill(im, 18, 17, 28, 37, G)                  # 仓体（加宽到 11，滤芯才看得清）
    fill(im, 18, 17, 18, 36, S)                  # 左壁反光
    fill(im, 28, 17, 28, 37, D)                  # 右壁背光
    fill(im, 18, 37, 28, 37, d)                  # 仓底阴影
    # 滤芯：宽帽 + 细柱（原版 water_filter 12x28 的 1:2.3，这里 9x21）
    fill(im, 19, 19, 27, 23, C)                  # 帽
    fill(im, 19, 19, 27, 19, w)                  # 帽顶受光
    fill(im, 19, 23, 27, 23, c)                  # 帽底暗
    fill(im, 20, 24, 26, 34, c)                  # 柱身
    fill(im, 20, 24, 20, 33, C)                  # 柱身受光
    fill(im, 26, 24, 26, 34, m)                  # 柱身背光
    fill(im, 21, 35, 25, 35, d)                  # 柱底

    # ---- 前层：泵（压在 A 罐右下）--------------------------------------
    fill(im, 9, 29, 18, 29, L)                   # 泵顶受光
    fill(im, 9, 30, 18, 38, B)                   # 泵体
    fill(im, 18, 30, 18, 38, D)                  # 右侧背光
    fill(im, 9, 38, 18, 38, d)                   # 泵底阴影
    fill(im, 11, 31, 16, 36, M)                  # 叶轮腔
    fill(im, 12, 32, 15, 35, y)                  # 叶轮
    fill(im, 13, 33, 14, 34, w)                  # 轴心

    outline(im)
    return im


def outline(im):
    """机器类描边：机身外沿 1px 藏青 K，外面再包 2px 纯黑 E。"""
    px = im.load()
    edge = []
    for y in range(H):
        for x in range(W):
            if px[x, y][3] == 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < W and 0 <= ny < H) or px[nx, ny][3] == 0:
                    edge.append((x, y))
                    break
    for (x, y) in edge:
        px[x, y] = K
    prev, seen = edge, set(edge)
    for _ in range(2):
        ring = []
        for (x, y) in prev:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if (0 <= nx < W and 0 <= ny < H and px[nx, ny][3] == 0
                        and (nx, ny) not in seen):
                    seen.add((nx, ny))
                    ring.append((nx, ny))
        for (x, y) in ring:
            px[x, y] = E
        prev = ring


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    DRAFT.mkdir(parents=True, exist_ok=True)
    im = build()
    im.save(OUT / "af_filter.png")
    im.resize((W * 8, H * 8), Image.NEAREST).save(DRAFT / "af_filter_x8.png")
    cols = {p for p in im.getdata() if p[3] > 0}
    print(f"af_filter: {im.size} {len(cols)} colors")


if __name__ == "__main__":
    main()
