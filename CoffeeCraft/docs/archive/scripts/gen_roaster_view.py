# -*- coding: utf-8 -*-
"""按标注后的官网图，生成 Santoker R1.5 Pro 的微俯视正面渲染图（只作像素参考）。

修正（2026-11-28）：
  * 参考图完整补边，不裁切；
  * resolution 用 resolution_for(768,1024)=896，画布应为 768x1024；
  * 跑完核对输出尺寸——不等于画布就说明参考图没进编码器（会退化成纯文生图），直接报错；
  * 提示词增强器保持默认（edit 路线官方通路）。
"""
import pathlib
import sys

HERE = pathlib.Path(r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\CoffeeCraft")
sys.path.insert(0, str(HERE.parent / "tools"))
import qwen_gen  # noqa: E402
import qwen_edit  # noqa: E402
from PIL import Image  # noqa: E402

REF = HERE / "refs" / "roaster" / "ref_r15_full_768x1024.png"
GEN = HERE / "refs" / "gen"
GEN.mkdir(parents=True, exist_ok=True)

CANVAS = (768, 1024)
RES = qwen_edit.resolution_for(*CANVAS)

PROMPT = (
    "把参考图的相机摆到机器正前方，只抬高、不左右偏：鼓面的圆心落在画面中央，"
    "镜头高度在机器中部以上，俯角约 20 度，能看见滚筒顶面和冷却盘盘口（都是窄窄一条）。"
    "机身左右两端对称，不要露出滚筒任一端面，不要四分之三侧视，不要侧面。"
    "正面的部件全部保留：右上的料斗、黑色落料槽、中央的鼓面和取样勺、右前的冷却盘、左前的控制面板和压力表。"
    "整机完整入画，四周留白一成，纯白背景，柔和均匀的摄影棚光，无文字、无标签、无地面投影。"
)

NEG = "纯正面平视，正视图，侧视，四分之三侧视，俯视图，没有顶面，多个机器，文字，标签，箭头，水印，人物，地面，投影，背景道具，鱼眼"

seed = 1103
out = GEN / ("r15_view_s%d.png" % seed)
res = qwen_gen.generate(
    PROMPT,
    out=out,
    route="edit",
    steps=25,
    seed=seed,
    negative=NEG,
    refs=[REF],
    resolution=RES,
    manifest=GEN / "manifest.json",
    note="R1.5 Pro 微俯视正面渲染，只作像素参考，不进发布物",
)
print(res.get("ok"), out, res.get("error", ""))
if res.get("ok"):
    real = Image.open(out).size
    print("canvas expected", CANVAS, "actual", real)
    if real != CANVAS:
        raise SystemExit("输出尺寸 %s != 画布 %s：参考图没进编码器，这次结果作废" % (real, CANVAS))