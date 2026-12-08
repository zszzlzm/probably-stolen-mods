"""生成「买垃圾」封面用的关键图（640×360 手排像素场景，输出 1280×720）。

为什么不用本地 Qwen：这台机器上 DSH 的 35B 常驻占掉约 10.7 GB 显存，
Qwen-Image 在 16 GB 卡上会 `CUBLAS_STATUS_EXECUTION_FAILED`；与其让封面生成依赖
一个随时会失败的 GPU 服务，不如用游戏自己的废料贴图拼一张确定性的回收站场景。
参考图仍然全部来自 `ScavGame/refs/game/`，和游戏里看到的是同一套美术。

画面：右侧是回收站/货运舱——板条箱、压实的废料、吊灯和光柱；左侧留暗部给标题。
"""
import pathlib

from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
GEN = ROOT / "refs" / "gen"
GAME = ROOT.parent / "ScavGame" / "refs" / "game"
ICON = ROOT / "mod" / "Textures" / "Items" / "jo_scrap.png"
OUT = GEN / "keyart.png"

W, H = 640, 360
SCALE = 2

STEEL_DARK = (18, 21, 26)
STEEL = (34, 39, 46)
STEEL_LIGHT = (52, 58, 66)
RUST = (112, 55, 45)
RUST_LIGHT = (158, 78, 58)
AMBER = (232, 163, 61)
CYAN = (110, 210, 205)


def gradient():
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        px[0, y] = (int(12 + 10 * t), int(14 + 12 * t), int(18 + 12 * t))
    return img.resize((W, H), Image.BILINEAR).convert("RGBA")


def wall(d):
    # 后墙的大块钢板 + 接缝 + 铆钉
    d.rectangle([0, 0, W, 300], fill=STEEL_DARK)
    for x in range(-40, W + 40, 96):
        d.rectangle([x, 18, x + 88, 292], fill=(22 + (x // 96 % 2) * 3, 26, 32))
        d.line([(x + 88, 18), (x + 88, 292)], fill=(12, 14, 18), width=2)
        for y in range(26, 286, 40):
            d.point((x + 8, y), fill=(70, 76, 84))
            d.point((x + 8, y + 1), fill=(10, 12, 15))
    # 顶部横梁与管道
    d.rectangle([0, 0, W, 16], fill=(14, 16, 20))
    d.rectangle([0, 16, W, 22], fill=(26, 30, 36))
    d.line([(0, 300), (W, 300)], fill=(8, 9, 12), width=3)
    for x, y, w in ((40, 40, 6), (250, 38, 8), (330, 44, 5)):
        d.rectangle([x, y, x + w, 300], fill=(30, 35, 42))
        d.line([(x + w // 2, y), (x + w // 2, 300)], fill=(18, 21, 26))


def floor(d):
    d.rectangle([0, 300, W, H], fill=(16, 18, 22))
    for y in range(304, H, 8):
        d.line([(0, y), (W, y)], fill=(22, 25, 30), width=1)
    # 右半边地面反光
    for i in range(8):
        d.line([(320 + i * 28, 306), (300 + i * 36, H)], fill=(28, 31, 37), width=1)


def crate(d, x, y, w, h, color, top_color):
    """一个带斜顶的板条箱。"""
    top = 10
    d.polygon([(x, y), (x + top, y - top), (x + w + top, y - top), (x + w, y)], fill=top_color)
    d.rectangle([x, y, x + w, y + h], fill=color)
    d.line([(x, y), (x + w, y)], fill=(12, 14, 18), width=2)
    d.line([(x + w, y), (x + w, y + h)], fill=(10, 12, 15), width=2)
    d.line([(x, y + h), (x + w, y + h)], fill=(8, 9, 12), width=2)
    for i in range(1, 4):
        d.line([(x + i * w // 4, y), (x + i * w // 4, y + h)], fill=(0, 0, 0, 55), width=1)
    # 箱角铁皮
    for cx, cy in ((x + 3, y + 3), (x + w - 3, y + 3), (x + 3, y + h - 3)):
        d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=(86, 92, 98))
    # 一张褪色的封条
    d.rectangle([x + w // 2 - 12, y + 14, x + w // 2 + 12, y + 34], fill=(54, 48, 40))
    d.line([(x + w // 2 - 12, y + 24), (x + w // 2 + 12, y + 24)], fill=(94, 82, 66), width=1)


def lamp(d):
    # 吊灯
    d.line([(566, 0), (566, 34)], fill=(8, 9, 12), width=3)
    d.polygon([(548, 34), (584, 34), (576, 48), (556, 48)], fill=(48, 52, 58))
    d.rectangle([552, 48, 580, 54], fill=(90, 92, 96))
    d.rectangle([556, 54, 576, 60], fill=(255, 216, 150))
    d.rectangle([560, 60, 572, 64], fill=(255, 240, 190))


def glow(img):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([470, 30, 650, 230], fill=(230, 150, 70, 48))
    d.polygon([(548, 56), (584, 56), (640, 320), (380, 320)], fill=(230, 160, 80, 26))
    layer = layer.filter(ImageFilter.GaussianBlur(18))
    return Image.alpha_composite(img, layer)


def scatter(d):
    # 地上的小废料
    for x, y, w, h, c in (
        (300, 316, 26, 8, (70, 72, 74)), (342, 326, 18, 6, (96, 60, 48)),
        (386, 312, 12, 10, (60, 64, 70)), (410, 330, 30, 7, (78, 54, 46)),
        (600, 318, 22, 8, (62, 66, 70)), (570, 334, 14, 5, (110, 66, 50)),
    ):
        d.rectangle([x, y, x + w, y + h], fill=c)
        d.line([(x, y + h), (x + w, y + h)], fill=(0, 0, 0, 90), width=1)


def paste_sprite(img, path, scale, pos):
    sprite = Image.open(path).convert("RGBA")
    sprite = sprite.resize((sprite.width * scale, sprite.height * scale), Image.NEAREST)
    img.alpha_composite(sprite, pos)


def build():
    img = gradient()
    d = ImageDraw.Draw(img, "RGBA")
    wall(d)
    floor(d)

    # 箱子：后面的高箱 + 前面的矮箱
    crate(d, 392, 176, 128, 118, (46, 50, 56), (64, 68, 74))
    crate(d, 322, 236, 108, 64, (52, 48, 46), (78, 66, 58))

    # 吊灯和光
    lamp(d)
    img = glow(img)
    d = ImageDraw.Draw(img, "RGBA")

    # 游戏原版废料堆：先放后面的，再放前面的主角箱
    paste_sprite(img, GAME / "debris_pile3.png", 2, (350, 144))
    paste_sprite(img, GAME / "debris_pile1.png", 2, (300, 208))
    paste_sprite(img, ICON, 4, (416, 168))

    d = ImageDraw.Draw(img, "RGBA")
    scatter(d)

    # 画面左缘再压一道暗，保证 1280 封面上的标题区干净
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for x in range(300):
        a = int(150 * (1 - x / 300) ** 1.4)
        sd.line([(x, 0), (x, H)], fill=(8, 9, 12, a))
    img = Image.alpha_composite(img, shade)

    # 像素画放大到 1280×720
    img = img.resize((W * SCALE, H * SCALE), Image.NEAREST)
    return img


def main():
    GEN.mkdir(parents=True, exist_ok=True)
    img = build()
    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print("wrote", OUT, OUT.stat().st_size, "bytes", img.size)


if __name__ == "__main__":
    main()
