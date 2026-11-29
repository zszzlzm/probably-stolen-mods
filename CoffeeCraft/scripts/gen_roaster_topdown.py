# -*- coding: utf-8 -*-
"""t2i 生成"俯视够用"的样品烘焙机。

为什么不继续走 edit：edit 的采样起点是参考图的 latent，机位被参考图钉死，
1201/1202 两版（连 9B 增强器都把"30 度俯角"写进指令了）出来的仍然接近平视。
要换机位只能从空 latent 起画，参考图只用来定"是什么机器"。
"""
import pathlib
import sys

HERE = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft")
sys.path.insert(0, str(HERE.parent / "tools"))
import qwen_gen  # noqa: E402
from PIL import Image  # noqa: E402

GEN = HERE / "refs" / "gen"
CANVAS = (768, 1024)

PROMPT = (
    "产品摄影：一台样品咖啡烘焙机，镜头摆在机器正面的中轴线上，只把镜头抬高，俯角约 25 度。"
    "机器左右完全对称，看不到滚筒的左端面和右端面，只有正立面和一点顶面。"
    "顶面部分要看得清：滚筒上表面是一条横贯画面的窄带，料斗口是一个正面看过去的扁椭圆，"
    "冷却盘口也是扁椭圆、能看到一点盘底。"
    "正面：铜色锤纹滚筒和一个圆形金属门、右上不锈钢料斗和黑色落料槽、右前冷却盘、左前黑色控制面板（红按钮和数字表）。"
    "整台机器完整入画，四周留白一成，纯白背景，柔和均匀的摄影棚光，无文字、无标签、无地面投影。"
)

NEG = (
    "平视，正视图，没有顶面，顶面只有一条线，侧视，四分之三侧视，斜视，左侧面，右侧面，滚筒端面，垂视，"
    "鱼眼，夸张透视，多个机器，文字，标签，箭头，水印，人物，地面，投影，背景道具"
)

for seed in (1305, 1306):
    out = GEN / ("r15_top_t2i_s%d.png" % seed)
    res = qwen_gen.generate(
        PROMPT, out=out, route="t2i", size=CANVAS, steps=25, seed=seed,
        negative=NEG, manifest=GEN / "manifest.json",
        note="t2i 俯视版，换机位用，只作像素参考",
    )
    print(seed, res.get("ok"), out.name, res.get("error", ""))