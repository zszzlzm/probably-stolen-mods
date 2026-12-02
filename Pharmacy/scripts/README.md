# Pharmacy · scripts

## 贴图管线的出处（`calm_agent`，v1.0.3）

`mod/Textures/Items/calm_agent.png` **不是从零画的**：它是原版 `dream_dust` 贴图的改色副本，
只换瓶身里粉末的两色，瓶体（描边、盖、颈、玻璃）一个像素不动。

链条只有一个方向，三个脚本各管一段：

```text
refs/tex_items_medical.png     原版医疗物品图集（512×512，本机抓的，*/refs/ 被 gitignore）
        │  extract_atlas_sprites.py   按连通块切 → refs/vanilla_sprites/s066_*.png
        ▼
refs/dream_dust.png            = 图集里的 s066 那一格，16×16
        │  recolor_dream_dust.py     只改 y8–12 行里的两个颜色，写出成品
        ▼
mod/Textures/Items/calm_agent.png   定稿
        │  verify_recolor.py         数一遍改了多少像素、改的是哪两色
        ▼
       15 px  奶油 #D5D2B8 → #87CBC2、粉 #C0A0A4 → #5A8082
```

| 脚本 | 作用 | 输入 | 输出 |
|---|---|---|---|
| `extract_atlas_sprites.py` | 把图集按连通块切成单张 PNG（**不是**按 16 格切——原版瓶子经常跨格） | `refs/tex_items_medical.png` | `refs/vanilla_sprites/s###_<x>_<y>_<w>x<h>.png` |
| `recolor_dream_dust.py` | 只重映射瓶身里的粉末两色，瓶体逐字节保留 | `refs/dream_dust.png` | `mod/Textures/Items/calm_agent.png` + `refs/calm_agent_cmp12.png` |
| `verify_recolor.py` | 改色像素数 / bbox / 新旧色集合 | 上面两份 | 只打印 |

**为什么 `extract_atlas_sprites.py` 留着**：`refs/` 不进 git，`refs/dream_dust.png` 一旦丢了，
没有它就说不清成品是从哪来的。它和 `recolor_dream_dust.py` 是一对，别只留后者。

`match_dust.py`（在图集里精确搜到这一格就是 `s066` 的那一步）已归档，
见 [`docs/archive/`](../docs/archive/README.md)——它的结论写死在这张表里，不需要重跑。

## 其它脚本

构建与发布是 `build.sh` / `package.sh` / `deploy-when-closed.sh`；生图与配色是 `gen_*.py` / `pixify.py` /
`palette_match.py` / `match_style.py` / `make_cover.py` / `extract_sprites.py` / `redact_steamcmd_log.py`。
一次性排查脚本在 [`docs/archive/scripts/`](../docs/archive/scripts/)。
