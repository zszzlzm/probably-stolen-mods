# Pharmacy · docs/archive

放进来的都是**一次性脚本**：为 v1.0.3 换掉 `calm_agent`（澄心剂）那张 16×16 贴图时用的排查与对比工具。
它们不进任何管线，留着只为「当时怎么看出来这个结论的」。

> **跑之前看清楚路径**：路由是写死的绝对路径，多数只往 `refs/` 里写图，但
> `draw_calm_agent.py` 和 `recolor_dream_dust.py` 都直接写
> `mod/Textures/Items/calm_agent.png`——前者会覆盖掉现在定稿的那张（就是它被 B 案覆盖的原因）。
> 另外 `validate_sprite.py` 会去 `scripts/draw_calm_agent.py` 读 `ART`，那个文件搬到这里了，
> 直接跑会 `FileNotFoundError`；它本来也只对 A 案有意义。

当前状态：贴图已经是 [`mod/Textures/Items/calm_agent.png`](../../mod/Textures/Items/calm_agent.png)，
生成与验收两个脚本留在 [`scripts/`](../../scripts/)（`recolor_dream_dust.py` / `verify_recolor.py`），
切原版图的 `extract_atlas_sprites.py` 也留着了——它是那条链唯一的上游，见 [scripts/README](../../scripts/README.md)。

| 文件 | 是什么 | 结论 / 去向 |
|---|---|---|
| `inspect_atlas.py` | 打印 `refs/tex_items_medical.png` 的尺寸、不透明像素数、墨迹 bbox | 定下「512×512、16 格对齐、格内常有留白」 |
| `inspect_atlas2.py` | 同上 + 逐 16×16 格数占用，列最多的几格 | 确认原版瓶子经常跨格，不能按格切 |
| `extract_atlas_cells.py` | 按 16×16 网格逐格打印占用与格内 bbox（**只打印，不写文件**） | 被 `extract_atlas_sprites.py` 的连通块切法取代 |
| `bottle_sheet.py` | 从切好的图里按「高 ≥ 20 且 高 ≥ 1.25×宽」挑瓶子，拼表并复制进 `refs/vanilla_bottles/` | 挑参考瓶用 |
| `small_sheet.py` | 所有 16×16（单格）贴图排一张表 | 回答「有没有不跨格的瓶子」——有，`s066` 就是 |
| `zoom_refs.py` | 四张图 12 倍并排（我方 / `dream_dust` / 两种羟考酮参考） | 第一轮选型 |
| `zoom_small.py` | `s066` / `s085` / `s053` / `s013` 十四倍并排 | 单格瓶候选的四选一 |
| `dump_16.py` | 16×16 图转字符图（同色同字母）+ 调色板 | 逐像素读瓶形 |
| `dump_s066.py` | 同上，对象是 `s066` | 决定「照它改粉」而不是重画 |
| `match_dust.py` | 在整张图集里精确搜 `dream_dust`（1× 与 2×） | **证据**：`dream_dust` 就是图集里的 `s066`，无一字节之差 |
| `annotate_dream_dust.py` | 给 `dream_dust` 分带标注（盖 / 颈 / 肩 / 身 / 底） | 定位「哪几行算内容物」 |
| `split_dream_dust.py` | 拆成「瓶体」与「内容物」两张图 | 证明只有奶油 + 粉两色是粉，其余都不能动 |
| `dust_hist.py` | 逐行配色直方图 | 同上，给出每行色数 |
| `draw_calm_agent.py` | **A 案**：手写 16 行 `ART` 画一只空瓶（盖、颈、玻璃、高光） | **没采用**——输出被 B 案覆盖，现在只活在这个脚本的 `ART` 里 |
| `cmp_old_new.py` | v1.0.2 旧图 / 原版 `dream_dust` / 新图 三连对比 | 交付前给玩家看的那张 |
| `s066_vs_mine.py` | 原版 `s066` / 新图 / `dream_dust` 三连，并把 `s066` 复制进 `refs/vanilla_bottles/` | 交付前复核 |
| `validate_sprite.py` | 尺寸 / 色数 / 墨迹 bbox / alpha 取值 / `ART` 行宽自检 | 只对 A 案有用，B 案继承了原版尺寸 |
