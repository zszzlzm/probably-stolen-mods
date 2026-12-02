# 专精图标 · 交付包 v1

2026-12-01。需求见 `SCENARIO_ICON_BRIEF.md`。来源工程：CoffeeCraft。

| 文件 | 尺寸 | 说明 |
|---|---|---|
| cc_icon_barista.png | 19×19 | 「咖啡师」专精图标：杯 + 碟 |
| cc_icon_barista_x8.png | 152×152 | 八倍预览（NEAREST） |
| icon_ingame_mock.png | 250×58 | 2 倍实机尺寸，和化学师 / 枪匠 / 街边小吃排一排 |

画法：

- 圆环沿用 12 个原版专精图标共用的那一圈（实测 12 张里 11 张环完全同像素，枪匠只是被枪管顶掉 2 px），
  摆进原版里不会"环不圆"；
- 环内照手册红章那只杯子：上宽下窄的杯身、右侧环形把手（与杯身相连，中间 2×2 镂空）、
  下面一片宽而浅的碟，碟沿左右各顶到环上 1 px（第 12 行）；
- 杯口用 1 px 镂空行表示，不加第二档灰，不要热气；
- 全图只有两个 4 元组：`(41,34,52,255)` 与 `(41,34,52,0)`，透明像素 RGB 也写这个色。

自检：`python scripts/check_scenario_icon.py mod/Textures/Items/cc_icon_barista.png` → PASS
（19×19、只两色、四边中点被环命中、四角透明、连通块 1 个、墨量 128 px，原版 106–129 px）。

重新生成：`python scripts/make_scenario_icon.py` —— 写 `mod/Textures/Items/cc_icon_barista.png` 与
`art/cc_icon_barista_x8.png`，并把 19×19 的点阵按 `#` / `.` 打到 stdout。**这是这张图唯一的生成口**
（`icon_ingame_mock.png` 是拿它缩到 2 倍排进原版图标里看的，生成脚本已归档进 `docs/archive/scripts/`）。
