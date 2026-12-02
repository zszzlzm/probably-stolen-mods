# docs/archive/scripts · 一次性脚本存档

这里放 **`scripts/` 里没人再引用的脚本**：裁剪、放大、对比、裁图、量像素、试配色这一类做法。
按 [STRUCTURE.md](../../STRUCTURE.md) §3/§4 的规矩——「`scripts/` 只收文档点了名的长期脚本；要留就 `git mv` 进 `docs/archive/`」。

**两批清理，合计 91 个。**

- **2026-12-01：`scripts/` 120 → 37 个文件，83 个进这里。**
- **2026-12-02：图标那一轮把 `scripts/` 又加到 47 个，清掉 8 个，回落到 39 个脚本**（外加 `README_gen.md` 模板）——进来的是 `check_rings` `dump_ring` `dump_pulp_texts` `draw_scenario_icon` `dump_scenario_icons` `icon_compare` `icon_ingame_mock` `icon_sizes`。**生成成品图标的是 `scripts/make_scenario_icon.py`，它留下了**（`delivery/scenario_icons_v1/README.md` 点了名）。

判据是**可达性**：从任何非脚本文件（`*.md` / `*.cs` / `*.csproj` / 构建脚本）出发能引用到的算活；
被活脚本引用的也算活；其余算无引用。两批共 91 个，没有一个被文档、构建流程或留下来的脚本引用过。

## 这里面都是什么

| 类别 | 例子 | 当时的用途 |
|---|---|---|
| 裁图 / 量像素 | `crop_*.py`、`measure_*.py`、`grid_official04.py` | 从原版截图或资源里抠出某个零件、量它占多少像素 |
| 放大 / 对比 | `*_zoom.py`、`*_cmp.py`、`compare_*.py`、`cup_ab.py`、`stamp_plate_ab.py` | 几版贴图并排看，判断哪版像 |
| 试配色 / 试渐变 | `try_hue.py`、`try_ramps.py`、`sample_ramp.py`、`pixelize_*.py` | 调调色板、把平涂图转成像素风 |
| 印章专题 | `stamp_*.py`、`compose_stamp_plate.py`、`draw_stamp_emblem.py` | 封面红章那一轮做的一堆候选 |
| 生成机器视图 | `gen_roaster_*.py`、`blockout_roaster.py`、`audit_roaster.py`、`make_roaster_sprite.py` | 烘焙机比例和 45° 视角的试作 |
| 一次性改名 / 提取 | `rename_pulp.py`、`extract_vanilla_machines.py`、`check_vanilla_cells.py` | 「浆 → 糊」批量替换、抽原版机器贴图做参考 |

**实例的成品仍然在 `mod/` 里**（`Textures/`、`Sounds/`、`Books/`），存档的只是生成/挑选它们的工具。

## 要用的时候

- 这些脚本按当时的目录写路径，直接跑通常找不到文件；**要用就复制回 `scripts/` 再跑**，别在原地改。
- 它们之间没有互相依赖，也**没有** `import` 现在留在 `scripts/` 里的模块，所以复制回 `scripts/` 即可运行。
- 冻结：进来之后不再维护。真需要的功能，应当在 `scripts/` 里重写一个，而不是改这里的老脚本。
