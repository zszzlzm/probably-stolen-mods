"""从 `cc_coffee.png` 生成四张按烘焙度换内框色的成品图。

只改内框那条深灰线 `#79746e`（42 个像素），其余像素逐字节不动；四档颜色直接
从 `src/Liquids.cs` 的四种熟浆定义里读，改平衡表时这里不会漂。

    python scripts/make_coffee_roasts.py

产物：`mod/Textures/Items/cc_coffee_{light,medium,dark,burnt}.png`（16×32 RGBA）。
进游戏的挂点见 `Coffee.SpriteForRoast`（K-125）。
"""
import pathlib
import re

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parents[1]
SRC = HERE / "mod" / "Textures" / "Items" / "cc_coffee.png"
LIQUIDS = HERE / "src" / "Liquids.cs"
FRAME = (0x79, 0x74, 0x6E, 255)   # 内框深灰
ORDER = [("light", "Light"), ("medium", "Medium"), ("dark", "Dark"), ("burnt", "Burnt")]


def mash_color(text, const):
    m = re.search(r'Add\(%s,\s*"[^"]+",\s*"([0-9a-fA-F]{6})"' % const, text)
    if not m:
        raise SystemExit("cannot read %s colour from Liquids.cs" % const)
    h = m.group(1)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def main():
    src = Image.open(SRC).convert("RGBA")
    if src.size != (16, 32) or src.mode != "RGBA":
        raise SystemExit("unexpected source: %s %s" % (src.size, src.mode))
    px = src.load()
    frame = [(x, y) for y in range(src.height) for x in range(src.width) if px[x, y] == FRAME]
    if len(frame) != 42:
        raise SystemExit("inner-frame pixel count changed: %d (expected 42)" % len(frame))

    text = LIQUIDS.read_text(encoding="utf-8")
    for name, const in ORDER:
        color = mash_color(text, const)
        im = src.copy()
        p = im.load()
        for x, y in frame:
            p[x, y] = color
        diff = [(x, y) for y in range(im.height) for x in range(im.width) if p[x, y] != px[x, y]]
        if sorted(diff) != sorted(frame):
            raise SystemExit("%s: changed pixels outside the frame" % name)
        out = SRC.with_name("cc_coffee_%s.png" % name)
        im.save(out)
        print("wrote %-20s %s  frame=%d  #%02x%02x%02x"
              % (out.name, im.size, len(frame), color[0], color[1], color[2]))
    print("ok")


if __name__ == "__main__":
    main()
