"""把 a 版 48×48 机器图压成 36×36 网络解锁图标。

网络槽是 72×72 + preserveAspect；36×36 在槽里正好 2×，不会出现 48→72 的
1.5× 点采样。机器物品图仍用 48×48 的 af_filter。
"""
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "refs" / "icon" / "af_compose_a_48x48.png"
DST = ROOT / "mod" / "Textures" / "Items" / "af_card.png"


def main():
    im = Image.open(SRC).convert("RGBA")
    card = im.resize((36, 36), Image.NEAREST)
    card.save(DST)
    print(f"af_card: {card.size}, {DST.stat().st_size} bytes")


if __name__ == "__main__":
    main()
