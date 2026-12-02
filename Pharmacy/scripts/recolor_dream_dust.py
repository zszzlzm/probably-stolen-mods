"""calm_agent = vanilla dream_dust with the powder recoloured.

Only the two 'contents' colours are remapped; the vial (outline, lid, neck,
glass tints) stays byte-identical to the vanilla sprite.

出处（K 之外的说明见 scripts/README.md）：输出来自 `refs/dream_dust.png`，
它等于原版图集 `refs/tex_items_medical.png` 里 `s066` 那一格（16×16），
用 `extract_atlas_sprites.py` 切出来。本脚本写出的是 v1.0.3 的发布贴图
`mod/Textures/Items/calm_agent.png`，验收用 `verify_recolor.py`（15 px：
奶油 -> 青、粉 -> 深青）。**别把它当"重画"用**——手写空瓶那一版（ARCHIVED
的 `draw_calm_agent.py`）没被采用。
"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

base = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace") / "Pharmacy"
SRC = base / "refs" / "dream_dust.png"
OUT = base / "mod" / "Textures" / "Items" / "calm_agent.png"
CMP = base / "refs" / "calm_agent_cmp12.png"

# vanilla contents -> calm agent powder
# colours taken verbatim from the old calm_agent sprite
MAP = {
    (213, 210, 184): (135, 203, 194),   # cream  -> old sprinkle teal
    (192, 160, 164): (90, 128, 130),    # pink   -> old dark teal
}
BODY_ROWS = range(7, 14)               # the lid uses the same cream; never touch it


def convert(a):
    out = a.copy()
    h, w = a.shape[:2]
    for y in BODY_ROWS:
        for x in range(w):
            key = tuple(int(v) for v in out[y, x, :3])
            if out[y, x, 3] == 0:
                continue
            if key in MAP:
                out[y, x, 0], out[y, x, 1], out[y, x, 2] = MAP[key]
    return out


def big(arr, s=14, label="", font=None, bg=(210, 205, 185, 255)):
    im = Image.fromarray(arr, "RGBA")
    c = Image.new("RGBA", (im.width * s, im.height * s + 20), bg)
    c.alpha_composite(im.resize((im.width * s, im.height * s), Image.NEAREST), (0, 20))
    ImageDraw.Draw(c).text((2, 3), label, fill=(0, 0, 0), font=font)
    return c


def row(tiles, gap=10):
    w = sum(t.width for t in tiles) + gap * (len(tiles) - 1)
    s = Image.new("RGBA", (w, max(t.height for t in tiles)), (255, 255, 255, 255))
    x = 0
    for t in tiles:
        s.alpha_composite(t, (x, 0)); x += t.width + gap
    return s


if __name__ == "__main__":
    dust = np.array(Image.open(SRC).convert("RGBA"))
    new = convert(dust)
    Image.fromarray(new, "RGBA").save(OUT)

    font = None
    for p in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc"):
        try:
            font = ImageFont.truetype(p, 13); break
        except Exception:
            pass
    rows = [
        row([big(dust, 14, "dream_dust 原版", font), big(new, 14, "calm_agent 换粉", font)]),
        row([big(dust, 4, "x4", font), big(new, 4, "x4", font),
             big(dust, 2, "x2", font), big(new, 2, "x2", font)]),
    ]
    W = max(r.width for r in rows)
    H = sum(r.height for r in rows) + 8
    sheet = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y)); y += r.height + 8
    sheet.convert("RGB").save(CMP)
    changed = int((np.any(new != dust, axis=2)).sum())
    print("wrote", OUT, "changed px", changed)