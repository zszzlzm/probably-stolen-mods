<!-- doc: level=L2 code=M authority="手册美术需求：要哪几张、多大、什么风格、放哪、怎么验收" -->
# 手册美术需求单 · CoffeeCraft

> 这份是**给贴图管线看的**：要哪几张、多大、什么风格、放在哪、怎么验收。
> 尺寸/色值的权威在 [D§1.2](APPENDIX_D_art_audio.md)；这里只写"要什么"和"不能怎样"。

## 0. 一句话

> 现在是「白纸上打几段字」，要变成**一本手绘的咖啡馆手册**：纸有质感、线是墨线、每台机器配一张线稿插图。

## 1. 技术底账（先看这段，尺寸错了整页排版会崩）

| 项 | 值 | 说明 |
|---|---|---|
| 页面设计空间 | **314 × 402** | `notebook_manual` 的原始尺寸；引擎按 2 倍投到屏幕 |
| 贴图落盘 | `mod/Textures/Paper/` | 该目录下任意 png 以**文件名为键**注册 |
| 引用写法 | `harness.coffee-craft:cc_xxx` | 冒号前是 `manifest.xml` 的 `<ID>` |
| 像素密度 | 1 设计单位 = 1 px | 想更细腻就交 2 倍图（628×804），但**必须等比**，否则坐标全错 |
| 颜色模式 | RGBA，直通 alpha | 不要预乘色、不要带背景色 |
| 正文安全区 | x 30–284，y 74–344 | 这矩形内**不能有任何花纹**，字压上去会糊 |

## 2. 清单

| # | 文件 | 尺寸(px) | 优先级 | 用在哪 | 现在是什么 |
|---|---|---|---|---|---|
| A | `cc_manual_page.png` | 314×402 | **P0** | 整本书的纸底 | 原版 `notebook_manual`（纯色+螺旋，很像草稿本） |
| B | `cc_btn_close.png` | 28×30 | **P0** | 右上关闭 | 我画的几何 X |
| C | `cc_btn_zoom.png` | 28×30 | **P0** | 右上放大 | 我画的几何放大镜 |
| D | `cc_btn_left.png` | 32×32 | **P0** | 页脚上一页 | 我画的几何 ‹ |
| E | `cc_btn_right.png` | 28×30 | **P0** | 页脚下一页 | 我画的几何 › |
| F | `cc_manual_rule.png` | 508×8 | P1 | 标题下那道横线 | 引擎画的直杠（`line` 元素） |
| G | `cc_art_roaster.png` | 184×236 | P1 | 第 2 页页底插图 | 16 位像素风的小机器图标 |
| H | `cc_art_grinder.png` | 184×236 | P1 | 第 3 页页底插图 | 同上 |
| I | `cc_art_brewer.png` | 184×236 | P1 | 第 4 页页底插图 | 同上 |
| J | `cc_art_cup.png` | 184×236 | P2 | 第 1 页（封面）页底 | 同上（现在用书本图标） |
| K | `cc_manual_stamp.png` | 144×144 | P2 | 封面右上角红章 | 没有 |

尺寸都是**画布尺寸**：按钮 28×30 显示成 14×15（2 倍图），插图 184×236 显示成 92×118。

## 3. 逐张规格

### A. 纸底 `cc_manual_page.png` 314×402

- 左侧**保留螺旋装订**（和原版同一位置：环占 x 0–20，9 个环，间距约 44），这是"笔记本"的身份；
- 纸色贴着原版走：主体 `#C4C4B0`（实测原版 (196,196,176)），允许 ±4 的纸纤维噪点，**不要**偏黄偏红；
- 四角圆角 r≈6，外缘一圈 1 px 深色收边（原版有）；
- **正文区（x 30–284，y 74–344）必须是平的**：亮度标准差 < 4，不能有横线、污渍、折痕；
- 允许的装饰只有一处：右下角（x>250 且 y>300）一枚**淡淡的咖啡杯印**，不透明度 ≤ 8%，压不到字。
- 禁：投影、做旧撕边、胶带、便利贴。

### B–E. 按钮图标

- 画布 28×30（左翻 32×32），显示 14×15，**笔画 2.2 px**（= 1.1 设计单位）；四周留 2 px 透明边；
- 墨色 `#2B2521`，可用 2–3 档明度做轻重，不要纯黑；
- **手写感**：线条允许 0.5 px 的抖动、收笔略细；不要钢笔直尺那种绝对平直（现在这版就是太"矢量"）；
- 形状：X（40° 斜）、放大镜（圆 + 短柄，圆要略偏左上）、‹ 与 ›（夹角约 70°，尖要圆一点）；
- 禁：圆角矩形底板、阴影、发光。

### F. 标题线 `cc_manual_rule.png` 508×8

- 一条横贯的手绘墨线，显示宽度 254（高 4）；两端**收细**，中段略粗 1.2 单位，允许 1% 的起伏；
- 中间可断 1–2 处 2 px 的小口（笔尖离纸），别断太多。

### G–J. 插图（这张最关键，"简陋"主要靠它救）

- 画布 184×236，显示 92×118，**不要像素风**——这是纸上的铅笔/钢笔线稿；
- 单色墨线 + 排线（hatching）表现明暗，**最多再给一档浅灰**（纸色加深 12%）做阴影面；
- 线宽 2–3 px（= 1–1.5 设计单位），轮廓粗、内部细节细；
- 视角：45° 俯视（和游戏里物品图标同角度），机器朝向统一偏左；
- 主体占画布 70–85%，四周透明留白；
- 主题：
  - G 烘焙机：漏斗在上、滚筒居中、右下出料口，侧面有一圈温度刻度
  - H 研磨机：细高机身、顶部豆仓、中部透明磨盘窗、底部接粉抽屉
  - I 咖啡机：宽机身、顶部水箱、正面冲煮头 + 双杯托、右侧蒸汽杆
  - J 一杯咖啡：白瓷杯 + 碟，杯口有热气两缕（细线，不要云朵状）
- 禁：彩色、渐变、描边光晕、卡通表情、背景方块。

### K. 封面印章 `cc_manual_stamp.png` 144×144

- 圆形红章，直径约 64 设计单位（显示 64×64），朱红 `#9E2B1E`，**做旧**：缺墨、边缘不规则、局部半透明；
- 章面文字：外圈「咖啡工艺 · COFFEE CRAFT」，内圈一个「豆」字或简笔咖啡杯；字要糊一点，像真盖章；
- 透明度整体 55–70%，压在纸上要能看见纸纹。

## 4. 交付前自检

```bash
python scripts/check_manual_art.py          # 逐张查尺寸/透明边/颜色数/覆盖率
python scripts/check_manual_art.py --strict # 缺图也算失败
```

脚本会拦这几类错：尺寸不对、背景不透明、正文区被画脏、颜色数超限（插图 >96 色基本就是混进了照片）、
主体贴边（会被裁掉）。缺图默认只提示 MISSING，不影响其余张先过。

## 5. 直接喂管线的提示词

每张一句，英文，已按上面的约束写好；负向词统一用最后一行。

- A：`top-down view of a blank sage-grey notebook page, spiral binding on the left edge, rounded corners, very subtle paper fibre noise, one faint coffee-cup ring stain in the bottom-right corner, flat even lighting, no text, no lines, no shadows`
- B：`a small hand-inked X close icon, slightly wobbly 2px stroke, dark brown ink on transparent background, sketchbook style`
- C：`a small hand-inked magnifying glass icon, circle slightly off-centre with a short handle, 2px wobbly stroke, dark brown ink, transparent background`
- D/E：`a small hand-inked left/right chevron arrow, ~70 degree angle, rounded tip, 2px wobbly stroke, dark brown ink, transparent background`
- F：`a single hand-drawn horizontal ink line, tapered at both ends, slightly uneven, one or two tiny pen skips, dark brown ink, transparent background`
- G：`ink line drawing of a small industrial coffee roaster, 45-degree view facing left, hopper on top, drum in the middle, chute at lower right, a ring of temperature ticks on the side, fine hatching for shading, single ink colour on transparent background, technical sketchbook illustration`
- H：`ink line drawing of a tall narrow coffee grinder, 45-degree view facing left, bean hopper on top, round window showing the burrs, grounds drawer at the bottom, fine hatching, single ink on transparent, technical sketch`
- I：`ink line drawing of a compact espresso machine, 45-degree view facing left, water tank on top, group head and two cup rests on the front, steam wand on the right, fine hatching, single ink on transparent, technical sketch`
- J：`ink line drawing of a white ceramic coffee cup on a saucer, 45-degree view, two thin wisps of steam, fine hatching, single ink on transparent, technical sketch`
- K：`a distressed round red rubber stamp, coffee-themed, chipped ink and uneven edges, semi-transparent, transparent background, no paper`
- 负向：`no colour, no gradient, no drop shadow, no pixel art, no cartoon face, no text block, no background`

## 6. 到货之后我这边要做的

1. 换纸底：`cc_manual.json` 的 `background` 改成 `harness.coffee-craft:cc_manual_page`，坐标不动（尺寸一样）；
2. 换图标：`make_manual_icons.py` 退休，`layout_manual.py` 的 `CHROME` 只改 sprite 名；
3. 换插图：`ILLUSTRATIONS` 表改成 `cc_art_*`，尺寸 92×118，`fit: "fit"`；
4. 加线/章：标题线换成 `image` 元素，封面右上角加印章 `image`；
5. 全部跑 `check_manual_art.py` + `layout_manual.py` 的高度预估，确认没压到页码。
