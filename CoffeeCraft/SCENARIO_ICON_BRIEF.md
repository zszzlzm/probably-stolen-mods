<!-- doc: level=L2 code=N authority="专精图标美术需求：要哪几张、多大、什么风格、参考谁、怎么验收" -->
# 专精图标需求单 · CoffeeCraft

> 这份是**给贴图管线看的**：要一张、多大、单色还是彩色、参考哪些原版图、怎么算合格。
> 尺寸与像素判格的权威在 [D§1.2](APPENDIX_D_art_audio.md)；这里只写"要什么"和"不能怎样"。

## 0. 一句话

> 新游戏「专精」图标栏里给咖啡工艺加一格：**19×19 单色镂空圆章，环里一只带碟的咖啡杯**，和原版 12 个专精图标同一套画法。

## 1. 技术底账（尺寸错一个像素就会糊）

| 项 | 值 | 依据 |
|---|---|---|
| 画布 | **19 × 19 px** | 原版 12 个专精图标全是 19×19（实测，见 §2） |
| 显示 | 2 倍 → 38×38，居中放进 64×64 的槽位 | `NewGameUIElements.FitPixelArt` 取 `round(38 / 19) = 2`；**不是**等比缩放，19 是唯一能刚好填满的边长 |
| 颜色 | **只有 1 色**：墨 `#292234`（41,34,52），alpha 255 | 原版每张都只有 2 个色值：该色 alpha 255 与该色 alpha 0 |
| 透明像素 | alpha=0，**RGB 仍写 #292234** | 原版就是这样；写黑或写字会让 2 倍放大后出现脏边 |
| 格式 | PNG，RGBA，不要 BOM/ICC/预乘 | 加载器直读 |
| 落盘 | `mod/Textures/Items/cc_icon_barista.png` | 该目录下任意 png 以文件名为键注册 |
| 引用 | `harness.coffee-craft:cc_icon_barista` | 冒号前是 `manifest.xml` 的 `<ID>` |
| 抗锯齿 | **禁止**，必须硬边 | 19 px 画布上一根半透明像素就是一个污点 |

## 2. 参考素材（已经在仓库里）

导出自游戏本体 `resources.assets`（图集 `meta_ui/new_game/icons.png`，图集本身模组取不到，见 K-95），
脚本 `scripts/extract_scenario_icons.py`，只读游戏、只写 `refs/`。

| 文件 | 说明 |
|---|---|
| `art/ref_scenario_icons_x8.png` | **一张看全**：12 个原版图标 8 倍接触表，带名字 |
| `art/ref_icons_pick_x16.png` | 枪匠 / 水培农场主 / 化学师 / 学徒 四个 16 倍 |
| `art/ref_icons_pick2_x16.png` | 街边小吃 / 水商 / 化学师 三个 16 倍（**用来避开重复**） |
| `refs/vanilla/scenarios/icons_*.png` | 12 张原图，19×19 原始像素 |

**要学的只有画法，不要抄形状**：

1. **一圈 1 px 的圆环**，直径 19，顶到画布四边；允许 ±1 px 的手摆误差（原版就不圆，`icons_apprentice` 左右各差一像素）；
2. **环内是实心剪影**，不是线稿、不是灰阶、没有第二档明暗——整张图只有"有墨 / 没墨"两种状态；
3. **物件占满内区**，通常离环只留 1 px，甚至**破环**（枪匠的枪管左右各顶出环外 2 px，街边小吃的杆子捅出右上）；
4. 环内其余地方**完全透明**，不许垫底块、不许圆角方框、不许阴影。

## 3. 我们要的那张

**场景**：新游戏 → 专精栏 → 「咖啡师」（`Barista`，进阶开局，橙色标签）。这一格现在借用的是
物品图标，48×64 顶不进 38 px 的槽，必须重画。

### N-1（P0）杯与碟

- 主体：**一只窄身咖啡杯 + 右侧把手 + 一圈碟**，正俯视偏侧一点（和原版物品图标同角度，不要纯顶视）；
- 杯口可以是实心的（不要画"液面+杯壁"两档，19 px 放不下），但杯身要**比碗窄**、把手要**明显**；
- 碟沿左右各**破环 1–2 px**（学枪匠的枪管），这是这套图标唯一的"出框"许可；
- 建议占位（可整体挪 ±1，但必须居中）：

| 部件 | 范围 | 备注 |
|---|---|---|
| 圆环 | 直径 19，线宽 1 | 顶到画布四边 |
| 杯身 | x 6–13，y 6–13 | 上宽下窄，底边比口沿窄 2 px |
| 把手 | x 14–15，y 8–11 | 1–2 px 宽，必须和杯身**留 1 px 缝**，否则读成一块 |
| 碟 | y 14–15，x 3–15 | 左右各破环 1–2 px |
| 内区留白 | 除上述外全透明 | — |

### N-2（P1，备选）杯与豆

同 N-1，但杯口上放**一颗豆**（照 `refs/vanilla/coffee_bean.png` 的轮廓，缩到 5×4），碟省略。
更"咖啡工艺"，但 19 px 里两个物件容易糊成一团——**交这张是为了让玩家实机比一眼**，不是替代 N-1。

### 明确不要

- 不要画烘焙机 / 研磨机 / 咖啡机：机器本体是 48×64 的细节图，缩到 13 px 内只会变成一团方点；
- 不要热气（1 px 的丝在 38 px 屏上读不出来，街边小吃那三道热气已经占了"冒烟"这个符号）；
- 不要文字、字母、"C" 字标；
- 不要碗（会和 `icons_street_food_vendor` 撞）、不要水滴（`icons_water_merchant`）、不要烧瓶（`icons_chemist`）；
- 不要多色、渐变、外发光、投影、做旧；
- **不要交 38×38 的 1 倍图**：尺寸上也能填满（`round(38/38)=1`），但像素密度会是旁边 12 个的两倍，
  摆在一起像另一个游戏的图标——19×19 才是这套图标的"分辨率单位"。

## 4. 交付清单

| # | 文件 | 尺寸 | 优先级 | 备注 |
|---|---|---|---|---|
| N-1 | `cc_icon_barista.png` | 19×19 | **P0** | 文件名固定，直接进 `mod/Textures/Items/` |
| N-2 | `cc_icon_barista_b.png` | 19×19 | P1 | 备选，只用于对比；玩家定了再改名替换 |

额外要一张 **8 倍预览**（`152×152`，NEAREST 放大，仅供人眼看不进包）。

## 5. 验收（我会跑这几条，不达标直接退回）

1. **尺寸** 严格 19×19，RGBA；
2. **色值**：全图只有两个 4 元组 —— `(41,34,52,255)` 与 `(41,34,52,0)`；出现第三个色值就是加了灰阶或抗锯齿；
3. **环闭合**：从上、下、左、右四个方向各打一条中线，必须都命中环上的墨；环在破框处允许断，其余位置不许缺口；
4. **剪影连通**：墨色像素连成一片（把手与杯身**不要求**相连——那是刻意的留缝）；
5. **留白**：四角至少各有 1 px 透明（环只顶到四边中点，不占角）；
6. **人眼**：打印一张 2 倍（38×38）贴在深色和浅色底上各看一眼，能一眼认出"杯"。

第 1–5 条我可以写成 `scripts/check_scenario_icon.py` 自动跑；第 6 条只能你在游戏里点进新游戏界面看——
**这条的否决权在你**。

## 6. 直接喂管线的提示词

写法沿用原版：**单色剪影 + 1 px 圆环 + 破框**。参考图请喂 `art/ref_scenario_icons_x8.png`
（风格）与 `art/ref_icons_pick_x16.png` 里的 `icons_gunsmith`（破框）、`icons_chemist`（居中占满），
**只学笔法，不要 img2img 直接改枪的形状**。

- N-1：`19x19 pixel art icon, single colour #292234 on transparent background, a thin 1px circular ring touching all four edges, inside it a solid silhouette of a narrow coffee cup with a clear handle on the right and a saucer whose left and right tips break through the ring, hard pixel edges, no anti-aliasing, no shading, no second tone, no outline, no text`
- N-2：`19x19 pixel art icon, single colour #292234 on transparent background, 1px circular ring, inside it a solid silhouette of a coffee cup with one coffee bean resting on the rim, handle on the right, hard pixel edges, no anti-aliasing, no shading, no second tone, no text`
- 负向：`no grey, no gradient, no anti-aliasing, no drop shadow, no glow, no background fill, no rounded square frame, no steam, no lettering, no colour`

## 7. 到货之后我这边要做的

1. 图放 `mod/Textures/Items/`，跑一遍 §5 的自检；
2. `src/Scenario.cs` 的 `IconKey` 已经是 `harness.coffee-craft:cc_icon_barista`，不用改代码；
3. 重编 + 部署 + 重签（`scripts/build.ps1`；
   `python tools/trust_local.py --folder ... --id harness.coffee-craft --dll CoffeeCraftMod.dll`）；
4. 你在新游戏界面点进专精栏，看它在 12 个原版图标里的分量——**太轻/太重都由你定**，
   改法是把主体放大或缩小 1 px，不是换画法。
