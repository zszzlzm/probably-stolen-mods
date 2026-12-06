# HANDOFF — 热度归一化 / Heat in Nights

## 1. 一句话

赃物悬停提示从「[赃物（25% 热度）]」改成「[赃物（剩余 2 晚）]」，换算口径
`ceil(heat / 18)`；**只改显示**，存档里的 `STOLEN_VALUE_INT`（0–100）和所有
百分比语义（检测率、犯罪额、折扣档、声望倍率）一个字节都没动。

## 2. 为什么是显示层

`STOLEN_VALUE_INT` 在原版里同时是四种量：

| 用途 | 代码 | 25/50/75/100 的含义 |
|---|---|---|
| 检查时被查出的几率 | `StolenHelper.GetFoundChance` → `RNG.Roll`，柜台 / 展示柜 / 搜查共 6 处 | 25%–100% |
| 销赃、交付的犯罪额 | `SecData.cs:595`、`:638`，`value × heat / 100` | 价值的 25%–100% |
| 赃物买入折扣档 | `ApplyStolenDiscount` → −10/−15/−20/−25% | 档位 |
| 卖赃声望倍率 | `GetStolenItemTradingRepBonus` → 1.5/2/2.5/3× | 档位 |
| 每晚衰减 | `UpdateStolenItem`，`DEFAULT_HEAT_LOSS = 18` | 2/3/5/6 晚 |

如果直接把 tag 改成 2/3/5/6，检测率会从 25–100% 掉到 2–6%，犯罪额同比缩水，
折扣和声望也会全部落到最低档——那是一次平衡重做，不是「归一化」。所以本模组
只替换提示文字，数值层保持原版。以后若真要做数据层，上面五个消费者要逐个决定
映射，不能只改 `InitStolenItem`。

## 3. 口径

`UpdateStolenItem` 每晚扣 18，扣到 ≤0 时清 `STOLEN_TAG`，所以：

```
剩余晚数 = ceil(heat / 18)
```

| heat | 1 夜后 | 显示 |
|---|---|---|
| 25 | 7 | 2 晚 → 1 晚 → 消失 |
| 50 | 32 | 3 晚 |
| 75 | 57 | 5 晚 |
| 100 | 82 | 6 晚 |

`HeatMath.NightsLeft` 用 `StolenHelper.DEFAULT_HEAT_LOSS` 而不是硬编码 18，
但原版 `UpdateStolenItem` 的违禁品加速分支是死代码（见 §5），所以实际恒 18。

## 4. 挂点与文件

| 文件 | 作用 |
|---|---|
| `src/HeatNightsMod.cs` | `IMod` 入口；ID `harness.heat-nights` |
| `src/StolenTooltipPatch.cs` | `StolenHelper.CreateStolenItemTooltip` 的 Prefix |
| `src/HeatMath.cs` | `ceil(heat/18)` |
| `src/Text.cs` | `ModHelper.GetLocalized` 薄封装 |
| `mod/Localization/{zh,en}.csv` | `heat.tooltip.many` / `heat.tooltip.one`（英文单复数） |
| `mod/manifest.xml` | 名称、版本、双语说明 |
| `scripts/{build,package}.sh` | 部署 / 打包 |
| `scripts/make_cover.py` | 1280×720 封面（改前/改后提示卡片） |

Prefix 对非赃物返回 `true`（原版什么也不加），对赃物写一行 `LightRed` 文案后
返回 `false`。行位置、颜色、括号样式都与原版一致，只是把「25% 热度」换成
「剩余 2 晚」。

## 5. 原版的两个事实

1. **违禁品并不会更快冷却**：`ContrabandHelper.InitContrabandItem` 把等级写成
   `CONTRABAND_LEVEL` 的字符串值，`StolenHelper.UpdateStolenItem` 却用
   `item.IsTag("CONTRABAND_LEVEL_LOW")` 判断，这个 tag 从未被 enable，四个分支
   永远不命中。实际恒 −18。
2. **热度的百分比同时是概率**：`GetFoundChance` 直接返回 tag 值给 `RNG.Roll`，
   所以「25 热度」就是「25% 被查出」。提示改成晚数后，这个百分比不再显示，
   但检查时仍然按它掷骰——验收时可以用一件 100 热度赃物确认检测率没变。

## 6. 已知边界

- heat ≤ 0 但 `STOLEN_TAG` 还在（异常存档）：Prefix 返回 `true`，交回原版显示 0%。
- 老存档：不需要迁移，tag 还是 0–100。
- 卸载：只是提示恢复成百分比，物品数据不受影响。
- 其它语言：只有 zh/en 两份 CSV，ja/de/ru/fr/es/pl 会回落到英文。
- 与其它改 `CreateStolenItemTooltip` 的模组可能叠加：本模组 Prefix 返回 `false`，
  对方的 Postfix 仍会执行；若对方也加一行，会看到两行。

## 7. 实机验收

见 `packaging/UPLOAD.md` §5。最短路径：拿一件 25 热度赃物 → 悬停看「剩余 2 晚」
→ 睡一夜看「1 晚」→ 再睡一夜这行消失。
