# docs/archive · 历史存档

这里放**已经被取代、或只剩史料价值**的文档。判断标准只有一条：**照它做会做错**。

| 文件 | 是什么 | 被谁取代 |
|---|---|---|
| `SPEC_price_refactor.md` | 2026-12-01 的价格重构草案（`22 + 2Q` 世界、三种解法） | K-105 / K-106 与 [A§5](../../APPENDIX_A_balance.md) |
| `SPEC_caffeine_pricing.md` | 同一轮的咖啡因计价草案（`k × 咖啡因 × f(Q)`，`k ≈ 70`） | 同上 |
| `CHANGELOG_localization.md` | [附录 C](../../APPENDIX_C_localization.md) 的逐轮文案改动记录 v2–v18（改前/改后对照） | C 现在的正文与 CSV |
| `scripts/`（91 个） | `scripts/` 里没人再引用的一次性脚本：裁图、放大对比、试配色、像素图标候选（2026-12-01 的 83 个 + 2026-12-02 的 8 个） | 长期管线在 [`scripts/`](../../scripts/)，见该目录的 README |
| `make_manual_icons_superseded.py` | 手册 chrome 四个按钮图标的初版生成脚本 | `scripts/draw_manual_chrome.py`（2026-12-01 起由它画 `cc_btn_*`） |

三条规矩：

1. **不进文档守卫。** `scripts/check_docs.py` 只检查登记过的文档，这里不登记——存档里的数字是当时的样子，按现值校验只会制造噪音。
2. **现值以权威文件为准。** 数值看 A，文案看 C 与 `mod/Localization/{zh,en}.csv`，决定看 K。
3. **只进不出。** 文件进来就不再改；要写新方案，在根目录新建，定案后再决定是落地还是也送进来。

和 [docs/implemented/](../implemented/) 的区别：

- `docs/implemented/` = **已经做完、现在仍然成立**的记录（三台机器的规格、计划书已实现章节、M3 开工前的盘点）。
- `docs/archive/` = **做完但与现状不符**，或者**根本没采用**的方案。
