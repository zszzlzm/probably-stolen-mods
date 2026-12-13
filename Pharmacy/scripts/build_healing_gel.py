# -*- coding: utf-8 -*-
"""治愈凝胶 1x1（16x16）builder，像素资产管线（JSON 事实源 + pixel_check 闸口）。

来源：Lower-District Pharmacy 模组自制品 healing_gel，游戏内 1x1 格 = 16px。
v2 造型：用户拍板用消痛片改色图（白药片 + 绿十字）做底——白色圆片身、
salve 色板（描边 o、奶白 c、中灰 g、暗 d、最暗 p、十字绿 x），
与消痛片同剪影，靠物品名/描述区分。

事实源：pixels/healing_gel_v2.json（本脚本重跑生成）。改形改 ROWS 再重跑。
产物：
  mod/Textures/Items/healing_gel.png   1x 进模组包
  pixels/healing_gel_4x.png            4x 预览（给人眼闸口看）
机器检查：python 04_工具/pixel_check.py pixels/healing_gel_v1.json --outline o --max-orphans 0
"""
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PIXELS = os.path.join(ROOT, "pixels")
MOD_TEX = os.path.join(ROOT, "mod", "Textures", "Items")

# 色板：字母 -> #rrggbb，与 salve_1x1_v1.json / build_pill_salve.py 同色。
PALETTE = {
    "o": "#292234",  # 描边 / 最深
    "c": "#d6d2b7",  # 片身奶白（亮档）
    "g": "#a8aea5",  # 片身侧 shade（中档）
    "d": "#777081",  # 暗 shade
    "p": "#6b5269",  # 最暗（偏紫，角点）
    "x": "#3d823f",  # 十字绿
}


# 事实源网格：取自消痛片改色图（build_pill_salve.py 产出）的 16x16 像素。
# 5 个孤立 shade 点 (6,3)(4,4)(11,4)(4,11)(11,11) 按用户拍板保留（孤立检查 opt-in）。
ROWS = [
    "................",
    "................",
    "......oooo......",
    "....oogccgoo....",
    "...odcccccgpo...",
    "...ogccxxccgo...",
    "..ogcccxxcccdo..",
    "..ogcxxxxxxcdo..",
    "..ogcxxxxxxcdo..",
    "..ogcccxxcccdo..",
    "...ogccxxccgo...",
    "...opgccccgpo...",
    "....ooddddoo....",
    "......oooo......",
    "................",
    "................",
]


def main():
    assert len(ROWS) == 16, f"rows={len(ROWS)}"
    for i, r in enumerate(ROWS):
        assert len(r) == 16, f"row {i} len={len(r)}"
        for ch in r:
            assert ch == "." or ch in PALETTE, f"row {i} bad char {ch!r}"

    doc = {
        "version": 2,
        "size": [16, 16],
        "palette": PALETTE,
        "layers": [
            {"id": "icon", "name": "healing_gel 1x1 白片绿十字", "z": 0, "rows": ROWS},
        ],
        "meta": {
            "source": "Lower-District Pharmacy mod item 'healing_gel', hand-laid for pixel pipeline",
            "grid": "1x1 (16px cell)",
            "light": "左上",
        },
    }
    os.makedirs(PIXELS, exist_ok=True)
    json_path = os.path.join(PIXELS, "healing_gel_v2.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print("wrote", json_path)

    # 渲染 1x（与 pixel_text.render_doc 同口径：字母查色板，点透明，alpha 只 0/255）
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(ROWS):
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = tuple(int(PALETTE[ch][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
    os.makedirs(MOD_TEX, exist_ok=True)
    png_path = os.path.join(MOD_TEX, "healing_gel.png")
    img.save(png_path)
    print("wrote", png_path)

    preview_path = os.path.join(PIXELS, "healing_gel_4x.png")  # 人眼闸口版本
    img.resize((64, 64), Image.NEAREST).save(preview_path)
    print("wrote", preview_path)


if __name__ == "__main__":
    main()