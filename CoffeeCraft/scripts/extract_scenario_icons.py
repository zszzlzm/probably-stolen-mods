# -*- coding: utf-8 -*-
"""导出原版「专精」图标，给贴图管线当参考（只读游戏、只写 refs/ 与 art/）。

原版新游戏的图标全在 `meta_ui/new_game/icons.png` 这张图集里，Sprite 名字是
`icons_` + 方案 id（`NewGameSpecializationFrame.FindIcon` 按名字查）。图集本身模组取不到
（`PaperAssetCatalog` 里没有，见 K-95），所以只能从 `resources.assets` 导。

跑完产出两样：
  * `refs/vanilla/scenarios/icons_*.png` —— 单张，19×19 左右，管线按名字对得上；
  * `art/ref_scenario_icons_x8.png`     —— 一张 8 倍接触表（带名字），给人看风格用。

依赖 UnityPy（不属构建依赖，和 `extract_vanilla_lamps.py` 一样只在本机跑）。

    python scripts\\extract_scenario_icons.py
    python scripts\\extract_scenario_icons.py --list     # 只列名字，不写文件
"""

import argparse
import os
import re
import sys
from pathlib import Path

GAME = os.environ.get(
    "PS_GAME_DATA",
    r"F:\SteamLibrary\steamapps\common\Probably Stolen\Probably Stolen_Data",
)
FILES = ["resources.assets", "sharedassets0.assets", "sharedassets1.assets",
         "globalgamemanagers.assets"]

HERE = Path(__file__).resolve().parents[1]
OUT = HERE / "refs" / "vanilla" / "scenarios"
SHEET = HERE / "art" / "ref_scenario_icons_x8.png"


def safe(name):
    return re.sub(r"[^A-Za-z0-9_.-]", "_", name)


def collect():
    import UnityPy
    found = {}
    for fname in FILES:
        path = os.path.join(GAME, fname)
        if not os.path.exists(path):
            continue
        env = UnityPy.load(path)
        for obj in env.objects:
            if obj.type.name != "Sprite":
                continue
            try:
                data = obj.read()
            except Exception:
                continue
            name = getattr(data, "m_Name", "") or ""
            if not name.startswith("icons_"):
                continue
            tex_name = ""
            try:
                tex_name = data.m_RD.texture.read().m_Name
            except Exception:
                pass
            if tex_name and "new_game" not in tex_name.lower() and "icon" not in tex_name.lower():
                continue
            if name in found:
                continue
            try:
                found[name] = data.image
            except Exception as e:
                print("  skip", name, e)
    return found


def sheet(images):
    from PIL import Image, ImageDraw
    if not images:
        return
    names = sorted(images)
    scale, pad, label_h = 8, 12, 14
    cols = 6
    rows = (len(names) + cols - 1) // cols
    cell = 19 * scale + pad
    W = cols * cell
    H = rows * (cell + label_h) + pad
    # 浅底：原版图标是**单色深色镂空**（#292234），压在深色底上几乎看不见。
    canvas = Image.new("RGBA", (W, H), (214, 210, 190, 255))
    draw = ImageDraw.Draw(canvas)
    for i, name in enumerate(names):
        img = images[name]
        big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        cx = (i % cols) * cell + pad // 2
        cy = (i // cols) * (cell + label_h) + pad // 2
        canvas.alpha_composite(big, (cx, cy))
        draw.text((cx, cy + big.height + 2), name, fill=(41, 34, 52, 255))
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(SHEET)
    print("sheet ->", SHEET, canvas.size)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    images = collect()
    if not images:
        print("no icons_* sprites found", file=sys.stderr)
        return 1
    for name in sorted(images):
        print("  %-28s %s" % (name, images[name].size))
    if a.list:
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for name, img in images.items():
        img.save(OUT / (safe(name) + ".png"))
    print("exported %d icons -> %s" % (len(images), OUT))
    sheet(images)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
