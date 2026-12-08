# HANDOFF — 简单热度 / Heat in Nights

> **当前状态（2026-12-08）**：本地 **1.0.2** 只支持 **open_beta（1.0.1.2）**，已实测通过；
> 工坊仍是 **1.0.1（0.46D）**。1.0.2 直接引用 `RepackagerHelper`，0.46D 没有这个类型，
> **不要现在发布**。等 open_beta 转正式版后按 §8 重编、验收、发布。

## 1. 一句话

赃物悬停提示从「[赃物（25% 热度）]」改成「[赃物（剩余 2 晚）]」，换算口径
`ceil(heat / 18)`；**只改显示**，存档里的 `STOLEN_VALUE_INT`（0–100）和所有
百分比语义（检测率、犯罪额、折扣档、声望倍率）一个字节都没动。

1.0.2 起，如果赃物旁边有会运行的 Repackager，18 换成「18 + 相邻打包机降热」；
0.46D 没有这台机器，所以旧版分支和 1.0.1 完全一样。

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

``
剩余晚数 = ceil(heat / 18)
``

| heat | 1 夜后 | 显示 |
|---|---|---|
| 25 | 7 | 2 晚 → 1 晚 → 消失 |
| 50 | 32 | 3 晚 |
| 75 | 57 | 5 晚 |
| 100 | 82 | 6 晚 |

`HeatMath.NightsLeft` 用 `StolenHelper.DEFAULT_HEAT_LOSS` 而不是硬编码 18，
但原版 `UpdateStolenItem` 的违禁品加速分支是死代码（见 §5），所以实际恒 18。

open_beta 里 Repackager 的降热和原版 −18 在同一夜叠加（`EndNight` 里两者都会跑，
顺序不影响减法结果），所以有打包机时：

``
剩余晚数 = ceil(heat / (18 + Σ 相邻已通电打包机 GetHeatReduction))
``

## 4. 挂点与文件

| 文件 | 作用 |
|---|---|
| `src/HeatNightsMod.cs` | `IMod` 入口；ID `harness.heat-nights` |
| `src/StolenTooltipPatch.cs` | `StolenHelper.CreateStolenItemTooltip` 的 Prefix；1 秒缓存、boost 文案 |
| `src/RepackagerCompat.cs` | 直接调 `RepackagerHelper`，找相邻、查电池/电力、合计降热 |
| `src/RepackagerTooltipPatch.cs` | `LocHelper.GetLocalizedMechanicOrDefault` 的 Postfix，只改打包机速率行 |
| `src/HeatMath.cs` | `ceil(heat/每晚实际扣减)`，自然衰减读 `DEFAULT_HEAT_LOSS` |
| `src/Text.cs` | `ModHelper.GetLocalized` 薄封装 |
| `mod/Localization/{zh,en}.csv` | `heat.tooltip.{many,one}` + `.boost`，`repackager.rate` |
| `mod/manifest.xml` | 名称、版本、双语说明；1.0.2 的 `GameVersions` 是 `1.0.1.2` |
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
- **1.0.2 只支持 open_beta**：直接引用 `RepackagerHelper`，0.46D 没有这个类型，
  加载会失败；发布前必须等正式版包含该类。
- 打包机没电池、没电、或不在同一物品栏内时不算加成；多台相邻按各自接触面数累加。
- 相邻加成结果缓存 1 秒，移动物品后提示最多晚 1 秒更新。

## 7. 实机验收

见 `packaging/UPLOAD.md` §5。最短路径：拿一件 25 热度赃物 → 悬停看「剩余 2 晚」
→ 睡一夜看「1 晚」→ 再睡一夜这行消失。

## 8. 1.0.2：open_beta 的 Repackager（未发布）

### 为什么改成直接引用

2026-11-08 起，模组加载器拒绝引擎/系统代码反射、原生代码、运行时加载代码和后台线程。
1.0.2 最初用 `AccessTools` / `System.Reflection` 读 beta 的 `RepackagerHelper`，
被扫描器判成 `reflection-external`，拒绝加载（本地实测，2026-12-08）。

因此 1.0.2 改成**编译期直接引用** beta 的 `RepackagerHelper`；代价是不再兼容 0.46D。
现在的 DLL 里没有任何 `System.Reflection` / `AccessTools` 调用，只有对游戏类型的直接调用。

### 计算

- 自然衰减：`StolenHelper.DEFAULT_HEAT_LOSS`（18）。
- 相邻打包机：`GameItem.GetAdjacentGameItemsWithTouchingSides()` 找同物品栏、形状接触的物品；
  要求双方 `GeneralHelper.IsItemOwned`、`RepackagerHelper.IsRepackager`、有电池且
  `PowerHelper.CanDrawPowerSource` 通过；每台按 `RepackagerHelper.GetHeatReduction(tool, sides)` 累加。
- 合计：`loss = 18 + Σ`；`nights = ceil(heat / loss)`。
- 每件赃物结果缓存 1 秒（`Stopwatch`），避免每帧扫邻格。
- 有加成时提示：`[赃物（剩余 N 晚 · 含打包机）]`；没有加成仍是原来的文案。

### 打包机说明

- `RepackagerTooltipPatch` 挂 `LocHelper.GetLocalizedMechanicOrDefault` 的 Postfix，
  只替换 `mech_repackager_tooltip_rate` 这一行，不重写整个 `CreateTooltip`。
- 从游戏传入的参数取 `{0}=每面降热`，用 `{1}/{0}` 反推面数；按 18/晚换算：
  - 基础 8/面 → 0.4 晚/格，4 格 1.8 晚
  - 升级 10/12/14/16 → 0.6/2.2、0.7/2.7、0.8/3.1、0.9/3.6
- 中文用「四格」，英文用数字 `4 cells`；两套 CSV 各取所需。

### 已验证

- 2026-12-08：用户实测功能正常；扫描器放行（直接引用，无反射）。
- 本机部署 combined `9ec97baf…`；manifest 1.0.2，`GameVersions` 1.0.1.2。
- 工坊仍是 1.0.1（0.46D），1.0.2 **没有上传**。

### 转正式版发布清单

1. 确认正式版 `Assembly-CSharp` 里有 `RepackagerHelper`，记下正式版号。
2. 用正式版 `Managed` 重编；`manifest.xml` 的 `GameVersions` 从 `1.0.1.2` 改成正式版号；
   `packaging/README.txt`、`workshop_description.txt`、`UPLOAD.md` 里「需要 0.46D」同步改。
3. 进游戏验收：普通赃物 N 晚；相邻打包机显示「含打包机」且数字变小；打包机说明 0.4/1.8
   （升级后变）；拔电池不加速；扫描器不拦。
4. 打包上传，回查 `file_size` 并重新下载比对。