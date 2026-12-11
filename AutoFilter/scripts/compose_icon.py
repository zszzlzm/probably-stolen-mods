"""Compose the AutoFilter machine icon: dirty tank + clean tank + filter box (48x48).

    python AutoFilter/scripts/compose_icon.py

Layers, back to front:
    1. A tank (left, dirty water)   refs/icon/tank_left_dirty_24x48.png
    2. B tank (right, clean water)  refs/icon/tank_right_clean_24x48.png
    3. filter box                   refs/icon/ras_box_clean.png

Two middle-frame variants are produced so the seam can be judged by eye:
    a  tanks meet at x24 (两套独立框，中间一道双框)
    b  right tank overlaps by 2 px at x22 (共用一个中框)
"""
import pathlib
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ICON = ROOT / "refs" / "icon"
K = (41, 34, 52, 255)


def ring(mask):
    r = np.zeros_like(mask)
    h, w = mask.shape
    for y in range(h):
        for x in range(w):
            if mask[y, x]:
                continue
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx]:
                    r[y, x] = True
                    break
    return r


def compose(right_x, name, box_dx=0):
    canvas = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    left = Image.open(ICON / "tank_left_24x48.png").convert("RGBA")
    right = Image.open(ICON / "tank_right_24x48.png").convert("RGBA")
    box = Image.open(ICON / "ras_box_clean.png").convert("RGBA")
    lid = Image.open(ICON / "tank_lid_7x5.png").convert("RGBA")
    # 盖子：两只桶都要盖，位置照原版——顶面两根水平铁条（y9 / y16）之间，
    # 盖底那一行阴影正好压在下铁条上沿。
    for tank in (left, right):
        tank.alpha_composite(lid, (9, 11))
    canvas.alpha_composite(left, (0, 0))
    canvas.alpha_composite(right, (right_x, 0))

    bm = np.array(box)[:, :, 3] > 0
    outlined = np.array(box).copy()
    outlined[ring(bm)] = K
    box_o = Image.fromarray(outlined, "RGBA")
    bx = (48 - box.width) // 2 + box_dx
    by = 48 - box.height
    canvas.alpha_composite(box_o, (bx - 1, by - 1))

    # 原版切图背景带 alpha=1（肉眼透明，但像素检查会判半透明）；统一压成 0。
    arr = np.array(canvas)
    arr[arr[:, :, 3] < 8, 3] = 0
    canvas = Image.fromarray(arr, "RGBA")

    canvas.save(ICON / f"af_compose_{name}_48x48.png")
    print(name, "right tank x", right_x, "box", bx, by, "->", ICON / f"af_compose_{name}_48x48.png")

    big = canvas.resize((48 * 8, 48 * 8), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (210, 205, 190, 255))
    bg.alpha_composite(big)
    bg.convert("RGB").save(ICON / f"af_compose_{name}_x8.png")


def normalise(img):
    """桶的素材背景是 alpha=1；机器物品图要 alpha 0/255。"""
    a = np.array(img)
    a[a[:, :, 3] < 128] = (0, 0, 0, 0)
    return Image.fromarray(a, "RGBA")


if __name__ == "__main__":
    compose(24, "a", box_dx=4)   # a 版：箱子右移 4 px
    compose(22, "b")             # b 版：居中不动

    # 定稿：a 版写进 mod
    final = normalise(Image.open(ICON / "af_compose_a_48x48.png").convert("RGBA"))
    mod = ROOT / "mod" / "Textures" / "Items"
    (ROOT / "backups").mkdir(exist_ok=True)
    old = mod / "af_filter.png"
    if old.exists():
        import shutil
        shutil.copy2(old, ROOT / "backups" / "af_filter-pre-compose-20261210.png")
    final.save(mod / "af_filter.png")
    print("wrote", mod / "af_filter.png", final.size)