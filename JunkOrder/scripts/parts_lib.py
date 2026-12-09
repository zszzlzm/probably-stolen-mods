"""jo_scrap 的小件库：垃圾由这些小素材一件件叠成。

每件都是独立的正方形/矩形小图，自带 1px #292234 描边（原版垃圾贴图就是这么分隔的）。
尺寸照原版实测：单个小件 7–14px 宽，进 36×36 的箱子（箱内 32×32）后能叠 6–8 件。

用法：python scripts/parts_lib.py  -> 在 tmp/parts/ 逐件输出 PNG 与一张拼版
"""

from __future__ import annotations

from PIL import Image, ImageDraw

EDGE = (0x29, 0x22, 0x34, 255)      # 描边，原版垃圾贴图的主色


def _rgba(hexstr: str) -> tuple[int, int, int, int]:
    s = hexstr.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def outline(im: Image.Image) -> Image.Image:
    """在所有非透明像素外侧补 1px 描边（向外长，不向内吃）。"""
    w, h = im.size
    px = im.load()
    add = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3]:
                    add.append((x, y))
                    break
    for x, y in add:
        px[x, y] = EDGE
    return im


# ---------------------------------------------------------------- 小件


def cloth(w=13, h=9):
    """帆布/防尘布：横着搭下来的布 —— 上沿是一条直折边，下面垂两条布尾。

    上一版做成对称的圆团，读成绿叶子。这次的关键是：上沿直（说明它搭在某条边上）、
    下摆裂成两条尾巴、纵向两道褶。
    """
    main, light, dark = _rgba("#4b5334"), _rgba("#606b43"), _rgba("#343b25")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 直上沿（搭住的那条边）
    d.line([(1, 1), (12, 1)], fill=light)
    d.line([(1, 2), (12, 2)], fill=main)
    # 布身
    for y in (3, 4, 5):
        d.line([(1, y), (12, y)], fill=main)
    d.line([(1, 6), (11, 6)], fill=main)
    # 下摆裂成两条尾巴
    d.line([(2, 7), (5, 7)], fill=main)
    d.line([(8, 7), (10, 7)], fill=main)
    d.line([(3, 8), (4, 8)], fill=main)
    d.line([(8, 8), (9, 8)], fill=main)
    # 纵向褶：暗棱 + 一侧亮
    d.line([(6, 3), (6, 6)], fill=dark)
    d.line([(7, 3), (7, 6)], fill=light)
    d.line([(10, 3), (10, 6)], fill=dark)
    d.line([(4, 4), (4, 7)], fill=dark)
    # 下摆暗边
    d.line([(2, 6), (5, 6)], fill=dark)
    d.line([(8, 6), (10, 6)], fill=dark)
    return outline(im)


def crate(w=15, h=12):
    """板条木箱：上下横档 + 4 根板条 + 左右立柱。原版中心那个木箱的缩版。"""
    main, light, dark = _rgba("#6a5744"), _rgba("#82705a"), _rgba("#45372b")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 立柱
    d.rectangle([1, 1, 2, 12], fill=dark)
    d.rectangle([14, 1, 15, 12], fill=dark)
    # 横档
    d.rectangle([1, 1, 15, 2], fill=light)
    d.rectangle([1, 12, 15, 13], fill=main)
    # 板条 4 根（板条之间留 1px 暗缝 = 箱内）
    for y in (4, 6, 8, 10):
        d.line([(3, y), (13, y)], fill=main)
        d.line([(3, y + 1), (13, y + 1)], fill=dark)
    # 板条上沿 1px 受光
    for y in (4, 6, 8, 10):
        d.line([(3, y), (13, y)], fill=main)
    d.line([(3, 4), (13, 4)], fill=light)
    d.line([(3, 6), (13, 6)], fill=light)
    # 箱内暗（板条之间的缝）
    for y in (3, 5, 7, 9, 11):
        d.line([(3, y), (13, y)], fill=dark)
    # 两颗钉
    d.point((1, 1), fill=light)
    d.point((15, 1), fill=light)
    return outline(im)


def barrel(w=9, h=11):
    """青绿圆桶：原版 debris/dumping 里反复出现的桶，顶面亮、两道箍。"""
    main, light, dark = _rgba("#2f756f"), _rgba("#4a9a92"), _rgba("#1f514c")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 顶面（椭圆近似）
    d.line([(3, 1), (6, 1)], fill=light)
    d.line([(2, 2), (7, 2)], fill=light)
    # 桶身
    for y in range(3, 11):
        x0, x1 = (2, 7) if y in (3, 10) else (1, 8)
        d.line([(x0, y), (x1, y)], fill=main)
    # 顶沿暗一圈
    d.line([(2, 3), (7, 3)], fill=dark)
    # 两道箍
    for y in (5, 8):
        d.line([(1, y), (8, y)], fill=dark)
        d.point((2, y), fill=light)
    # 左侧受光、右侧背光
    d.line([(2, 4), (2, 9)], fill=light)
    d.line([(8, 4), (8, 9)], fill=dark)
    return outline(im)


def can(w=9, h=11):
    """锈红铁罐：顶面一圈亮 + 暗环形口沿，罐身横向标签带。

    上一版的竖向高光读成了背包带。这次标签改成横向一条，顶口做成"亮面 + 暗环"，
    才会读成圆柱罐。
    """
    main, light, dark = _rgba("#853737"), _rgba("#a85845"), _rgba("#58292e")
    band, band_l = _rgba("#b9a08a"), _rgba("#cdb9a5")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 顶面：亮一档，然后包一圈暗环
    d.line([(3, 1), (6, 1)], fill=light)
    d.line([(2, 2), (7, 2)], fill=light)
    d.line([(2, 3), (7, 3)], fill=dark)
    # 罐身
    for y in range(4, 11):
        d.line([(2, y), (7, y)], fill=main)
    # 横向标签带（2px 米色 + 上沿 1px 亮）
    d.line([(2, 5), (7, 5)], fill=band_l)
    d.line([(2, 6), (7, 6)], fill=band)
    # 圆柱明暗：左 1px 亮、右 1px 暗
    d.line([(2, 4), (2, 10)], fill=light)
    d.line([(7, 4), (7, 10)], fill=dark)
    d.line([(2, 10), (7, 10)], fill=dark)
    return outline(im)


def sack(w=10, h=12):
    """灰紫布袋：细脖子占满 3 行 + 扎绳 + 突然外扩的肩 + 鼓腹。

    前两版失败的原因是脖子太短太宽，整件读成一个圆团。这版把脖子压到 2px 宽、
    拉长到 3 行 —— 脖子够细够长，"袋子"这个形才立得住。
    """
    main, light, dark = _rgba("#5b4657"), _rgba("#7d6475"), _rgba("#402f3e")
    rope = _rgba("#8d7a8c")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 细脖子（2px 宽，3 行）
    for y in (1, 2, 3):
        d.line([(4, y), (5, y)], fill=main)
    # 扎绳（横跨脖子，1px 亮 + 1px 暗）
    d.line([(3, 2), (6, 2)], fill=rope)
    d.line([(3, 3), (6, 3)], fill=dark)
    # 肩：从 2px 一下张到 6px
    d.line([(2, 4), (7, 4)], fill=main)
    d.line([(1, 5), (8, 5)], fill=main)
    # 腹：最鼓（左右各到画布边）
    for y in (6, 7, 8):
        d.line([(0, y), (9, y)], fill=main)
    # 收底
    d.line([(1, 9), (8, 9)], fill=main)
    d.line([(2, 10), (7, 10)], fill=main)
    d.line([(3, 11), (6, 11)], fill=main)
    # 受光：左上
    d.line([(3, 1), (3, 3)], fill=light)
    d.line([(2, 4), (2, 5)], fill=light)
    d.line([(1, 6), (1, 8)], fill=light)
    # 背光：右 + 底
    d.line([(8, 5), (8, 9)], fill=dark)
    d.line([(2, 10), (7, 10)], fill=dark)
    d.line([(3, 11), (6, 11)], fill=dark)
    # 腹部两道褶
    d.line([(4, 6), (3, 8)], fill=dark)
    d.point((6, 8), fill=dark)
    d.point((7, 6), fill=light)
    return outline(im)


def pipe(w=13, h=6):
    """弯管：横竖各一段，两个管口是暗圆。原版 debris_pile2 里那根斜杆的缩版。"""
    main, light, dark = _rgba("#5f6868"), _rgba("#8a949a"), _rgba("#3a4046")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 竖段 x1..3
    for y in range(1, 5):
        d.line([(1, y), (3, y)], fill=main)
    # 横段 y4..6, x1..13
    for y in range(4, 7):
        d.line([(1, y), (13, y)], fill=main)
    # 顶管口（暗圆）
    d.line([(2, 1), (3, 1)], fill=dark)
    d.point((2, 2), fill=dark)
    # 右管口
    d.line([(12, 5), (13, 5)], fill=dark)
    d.point((12, 6), fill=dark)
    # 受光：竖段左沿 + 横段上沿
    d.line([(1, 2), (1, 5)], fill=light)
    d.line([(2, 4), (11, 4)], fill=light)
    # 背光：横段下沿
    d.line([(2, 7), (13, 7)], fill=dark)
    # 外拐角暗（弯头背面）
    d.point((3, 4), fill=dark)
    return outline(im)


def plate(w=12, h=8):
    """压弯的铁片：两块四边形沿一条折棱接起来，上半受光、下半背光。

    上一版是一整块实心斜条，读成面包。这次用「折棱」把它明确切成两半：
    上半往右上抬、下半往左下压，两半明度差一档，折棱本身最亮。

    配色直接复用 metal_chip 那三档灰（不另开一套棕灰）——36 色的上限就是这么省出来的。
    """
    main, light, dark = _rgba("#5f6868"), _rgba("#8a949a"), _rgba("#3a4046")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 上半：从折棱向右上抬
    d.polygon([(1, 5), (7, 2), (12, 1), (12, 3), (7, 4), (2, 6)], fill=light)
    # 折棱（最亮的一条）
    d.line([(1, 5), (12, 3)], fill=light)
    # 下半：往左下压，暗一档
    d.polygon([(1, 6), (2, 7), (7, 5), (12, 4), (12, 6), (6, 7)], fill=main)
    d.line([(2, 7), (6, 7)], fill=dark)
    d.line([(12, 5), (12, 6)], fill=dark)
    # 折棱上一点折断
    d.point((8, 3), fill=main)
    # 折棱与下半之间压一道暗，两半才分得开
    d.line([(2, 5), (11, 4)], fill=dark)
    return outline(im)


def wheel(w=11, h=11):
    """废轮胎：环状 + 中心黑洞 + 左上高光 + 四向胎纹。

    sack 连试三版都读成圆团，按"同一件失败两次就换方案"的规矩换掉。轮胎在 11px 上
    是环状形体，最不容易读错，垃圾堆里也常见（原版 Dump 图集就带轮胎）。
    """
    ring, hole, light, tread = (_rgba("#3a4046"), _rgba("#1d2228"),
                                _rgba("#6a7378"), _rgba("#262c33"))
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([1, 1, 11, 11], fill=ring)          # 外胎
    d.ellipse([4, 4, 8, 8], fill=hole)            # 中心孔
    # 左上受光弧
    d.arc([1, 1, 11, 11], 150, 300, fill=light, width=1)
    # 四向胎纹（打断外圈，读成"胎面"）
    for (x, y) in [(6, 1), (6, 11), (1, 6), (11, 6)]:
        d.point((x, y), fill=tread)
    for (x, y) in [(2, 3), (3, 2), (9, 8), (8, 9)]:
        d.point((x, y), fill=tread)
    # 孔上缘暗一圈（孔有深度）
    d.point((5, 4), fill=ring)
    d.point((7, 8), fill=ring)
    return outline(im)


def wood_chip(w=9, h=5):
    """断木板：一头裂开的长条。用来压在大件的接缝上，打断"每件各占一格"的读法。"""
    main, light, dark = _rgba("#6a5744"), _rgba("#82705a"), _rgba("#45372b")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(1, 2), (8, 1)], fill=main)
    d.line([(1, 3), (6, 3)], fill=main)
    d.line([(8, 2), (6, 4)], fill=main)
    d.line([(1, 2), (7, 1)], fill=light)
    d.line([(1, 3), (5, 3)], fill=dark)
    d.point((8, 1), fill=dark)
    return outline(im)


def metal_chip(w=8, h=6):
    """翘起的铁皮：一条斜边 + 一个折角。"""
    main, light, dark = _rgba("#5f6868"), _rgba("#8a949a"), _rgba("#3a4046")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(1, 4), (5, 2), (8, 3), (7, 5), (2, 6)], fill=main)
    d.line([(1, 4), (5, 2)], fill=light)
    d.line([(7, 5), (2, 6)], fill=dark)
    d.point((6, 3), fill=dark)
    return outline(im)


def rag_ball(w=7, h=7):
    """一团脏东西（布团/泥团）：几圈同心暗环 + 一个毛边。

    原本想画"绕成团的线"，但 7px 上同心方框会糊成一个黑球，读不出线；
    照实改名为布团，它就是一团团状物，不冒充线。
    """
    wire, light = _rgba("#4a4450"), _rgba("#6f6675")
    im = Image.new("RGBA", (w + 2, h + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([1, 1, 6, 6], outline=wire, width=1)
    d.ellipse([2, 2, 5, 5], outline=wire, width=1)
    d.point((3, 3), fill=wire)
    d.arc([1, 1, 6, 6], 200, 320, fill=light, width=1)
    d.point((7, 5), fill=wire)      # 线头
    d.point((6, 6), fill=wire)
    return outline(im)


ITEMS = {
    "crate": crate,
    "cloth": cloth,
    "barrel": barrel,
    "can": can,
    "wheel": wheel,
    "pipe": pipe,
    "plate": plate,
    "wood_chip": wood_chip,
    "metal_chip": metal_chip,
    "rag_ball": rag_ball,
}


def build_all() -> dict[str, Image.Image]:
    return {name: fn() for name, fn in ITEMS.items()}


if __name__ == "__main__":
    import os

    out = os.path.join(os.path.dirname(__file__), "..", "..", "tmp", "parts")
    os.makedirs(out, exist_ok=True)
    for name, im in build_all().items():
        p = os.path.join(out, f"{name}.png")
        im.save(p)
        print(f"{name:8s} {im.size[0]}x{im.size[1]}  -> {p}")
