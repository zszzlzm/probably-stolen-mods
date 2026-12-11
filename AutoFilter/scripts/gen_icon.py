"""生成自动滤水机的贴图（a 版）。

产出：
  mod/Textures/Items/af_filter.png   48×48 机器物品图（3×3 格）
  mod/Textures/Items/af_card.png     36×36 网络解锁图标（槽位 72×72，正好 2×）
  refs/icon/af_compose_a_x8.png       8× 放大检查图

构图来自 src 切图拼装：A 罐（左，浊水）+ B 罐（右，清水）+ 前层滤芯仓。
a 版 = 两套独立框，右罐在 x24 相接；这是玩家选定的版本。

旧版手绘生成器保存在 `gen_icon_legacy.py`，不要再运行它：
它会覆盖 mod/Textures/Items/af_filter.png。
"""
import pathlib
import shutil

from compose_icon import compose
from make_card import main as make_card

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "mod" / "Textures" / "Items"


def main():
    compose(24, "a", box_dx=4)
    shutil.copyfile(ROOT / "refs" / "icon" / "af_compose_a_48x48.png", OUT / "af_filter.png")
    make_card()


if __name__ == "__main__":
    main()
