# 手册美术 · 交付包 v1

日期 2026-11-30。来源工程：CoffeeCraft。
验收：`python scripts/check_manual_art.py --strict` → pass=11 fail=0 missing=0。

## 文件

| 文件 | 画布 px | 显示 px | 用途 |
|---|---|---|---|
| cc_manual_page.png | 314×402 | 314×402 | 整本纸底（替代原版 notebook_manual） |
| cc_btn_close.png | 28×30 | 14×15 | 右上关闭 |
| cc_btn_zoom.png | 28×30 | 14×15 | 右上放大 |
| cc_btn_left.png | 32×32 | 16×16 | 页脚上一页 |
| cc_btn_right.png | 28×30 | 14×15 | 页脚下一页 |
| cc_manual_rule.png | 508×8 | 254×4 | 标题下横线 |
| cc_art_roaster.png | 184×236 | 92×118 | 第 2 页插图 |
| cc_art_grinder.png | 184×236 | 92×118 | 第 3 页插图 |
| cc_art_brewer.png | 184×236 | 92×118 | 第 4 页插图 |
| cc_art_cup.png | 184×236 | 92×118 | 封面插图 |
| cc_manual_stamp.png | 144×144 | 64×64 | 封面红章 |
| preview_pages.png | — | — | 两页拼图，仅预览用 |

全部 RGBA、直通 alpha、无背景色。纸底正文安全区 x30–284 / y74–344 是平的（194±1.4）。
图标与插图都是单色墨（#342E29）+ alpha 明暗；红章是单一朱红（#9E2B1E）+ 70% alpha。
红章是扩散原稿（s2502），2026-11-30 只重画了中间的咖啡盘：椭圆盘身、盘沿厚度、一圈凹槽线，杯脚坐在凹槽里；杯子、把手、豆子和环形文字全部保留原像素（alpha 只改了盘子范围内 601 px）。

## 怎么接

1. 纸底：cc_manual.json 的 background 改成 harness.coffee-craft:cc_manual_page，坐标不动。
2. 图标：CHROME 里只改 sprite 名（尺寸和原几何版一致，位置不用动）。
3. 插图：ILLUSTRATIONS 表改成 cc_art_*，显示尺寸 92×118，fit: "fit"。
4. 标题线与印章：line 元素换成 image 元素（rule 254×4、stamp 64×64 压在封面右上）。
5. 接完跑 check_manual_art.py + layout_manual.py 的高度预估，确认没压到页码。
