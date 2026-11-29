<!-- doc: level=L3 code=E authority="技术实现：事实、注入点、API、存档、兼容" -->
# 附录 E · 技术实现

> **L3 ·「多少 / 为什么」** — 这一份写「为什么这套设计在 0.46D 上做得到、要碰哪些接口」。
> 数值看 [A](APPENDIX_A_balance.md)，单机流程看 R / G / B，素材看 [D](APPENDIX_D_art_audio.md)。

---

## 1. 关键事实（设计成立的依据）

| 事实 | 出处 | 含义 |
|---|---|---|
| 原版咖啡豆带 `BLENDABLE_TAG`（`InitChemItem(item, isBlendable: true)`） | `HydroponicDirectory.CoffeeBean`、`ChemicalHelper.InitChemItem` | **搅拌机就能把豆变成液体**，不需要我们做「生豆液」 |
| 一颗豆 80 g，其中 `coffee_mush` 16.15 / 50 g | `ChemicalCompositionHelper.SetCoffeeBeanComposition` | 一颗豆的浆量见 A§6，刚好做一杯多一点 |
| 官方 `ModHelper` 里没有加液体的方法，但 `Liquid` 字段全 public，`Liquid.Liquids` / `LiquidDict` / `IngestableLiquids` 都是 `public static` | `Liquid`、`ModHelper` | **模组可以自己造液体**；ChemX（`3836660755`）就是这么加进去三十多种的 |
| 蒸发器就是「左瓶子槽进、右瓶子槽出」的双容器结构 | `MachineEvaporator.Evaporator` | 三台机器照它抄结构即可 |
| `Liquid` 有 `color`（瓶子着色）、`particleSize`、`euphoria`、`lethality`、`metabolismRatePerDay`、`boilingPoint` | `Liquid` | 烘焙度做成液体后**瓶子颜色自己就会变深**；上头感走原版代谢 |

**结论**：不要熟豆和咖啡粉这两个中间物品；烘焙度就是**液体种类**，研磨度与用量是瓶子上的过程参数。
于是只剩 3 张机器图 + 2 件物品图 + 1 张手册封面，没有克重记账。

---

## 2. 液体注册（骨架）

注册要做的三件事（照 `Liquid.InitLiquid` 的写法）：

```csharp
var l = new Liquid();
l.identifier   = "cc_light";                 // 注意 SetIdentifier 是 private
l.part         = "PART_CC_LIGHT";            // 必须自己按大写拼
l.currentPart  = "CURRENT_PART_CC_LIGHT";
l.displayName  = 本地化后的名字;               // Mechanic 表里没有就注入
l.color        = "8a5a3b";
l.particleSize = 200;
l.euphoria     = 1.0;
Liquid.Liquids.Add(l);
Liquid.LiquidDict = Liquid.InitLiquidDict();  // public static，重建字典
// metabolismRatePerDay > 0 的还要进 IngestableLiquids（public static List）
```

- 字段取值全部在 **A§1**（唯一权威）。
- 注册时机：`OnGameLoadedEarly`，注册后重建 `LiquidDict`；与 ChemX 共存只要 id 不撞。
- 单位提醒：液体内部按 **0.001 ml** 存（`AddBaseWater(t, 750 * 1000)`），`SetChemContentML` 那套是浮点 ml——**只在一处转换**。

---

## 3. 时间驱动

原版只有两个时间源：`onCycleEndSlotItemFunc`（一天一次）和 `onOneSecondItemFunc`（一秒一次），**没有每帧回调**。
所以三台机器都靠 mod 自建的 `MonoBehaviour` 时钟推进 `t`。完整论证与两种源的实际派发点见 **R§3.5**；G§3.5 / B§3.7 是同一套做法的复述。

---

## 4. 存档

- 只写物品标签，不新增自定义存档结构；烘焙中途退出 = 本次作废，浆留在原料瓶。
- 标签的存读档路径：`SaveItemNode.OnBeforeSerialize` / `OnAfterDeserialize`（详见 G§5.5 的核实结论）。
- 卸载模组：瓶子退化成未知瓶/未知液体（与原版模组行为一致），手册里提醒先把咖啡喝掉。

---

## 5. 兼容性

| 项 | 做法 |
|---|---|
| ID | 全 `cc_` 前缀；不占用 `coffee_roaster` / `coffee_maker` / `cp_*` |
| 液体 | 新增 4 种 `cc_*` 液体（不与原版 / ChemX 撞 id） |
| 原版豆 | 只改贴图，不改数值 / 类型 / 组成 |
| 争豆 | 三方（我们 / Space Coffee / Coffee Delight）都吃 `coffee_bean`，这是有意的取舍 |
| 与实时模组共存 | 它只 patch 原版机器类，我们的机器是模组物品，不受影响 |

---

## 6. 风险与已有解法

| # | 风险 | 结论 |
|---|---|---|
| 1 | 实时驱动 | 自建每帧时钟，不 patch 原版（R§3.5） |
| 2 | 面板实时刷新 | RealtimeFurnace 已证明可行；我们只用机器原生控件，不动原版类。**风险解除** |
| 3 | 加价符号 | 自己造 `ValueStage.Market` 的 `ItemFeature`；`Discount` 是假折扣（B§4.4） |
| 4 | 液体标签会不会丢 | 存读档不丢、换槽不丢；**倒浆就清**（两端 postfix），`Remove`/`RemoveMl` 不清 |

---

## 7. 官方 API 清单（已核实）

| 用途 | 接口 | 出处 |
|---|---|---|
| 机器注册 | `ModHelper.AddNetworkUpgrade(...)`（可设前置链） | `ModHelper` |
| 双容器槽结构 | `SetupWaterSlot(slot)` + `mayInventoryAddItemFunc = IsTag("LIQUID_CONTAINER_TAG")` | `MachineEvaporator.Evaporator`、`MachineChemFinisher.SetupWaterSlot` |
| 液体转移/扣减 | `ChemicalHelper.TransferLiquidToChem`、`RemoveAllLiquid`、`WaterHelper.GetWaterPurity` | `MachineChemFinisher.ChemFinisher`、`WaterHelper.GetWaterPurity` |
| 每秒 tick | `GameItem.onOneSecondItemFunc`（只做环境刷新） | 派发点 `EmporiumEntry.Update`；夜间快进连跑 `ChemicalHelper.RunNightlyChemicalSimulation` |
| 机器窗口/面板 | `MachineHelper.CreateMachineryWindow / Panel / PowerPanel / SetupBatterySlot / GetBodyStorage` | `MachineHelper.SetupBatterySlot`–`GetBatterySlot` |
| 面板控件 | `MachineryStack` / `MachineryText` / `MachinerySlider` / `MachineryProgressBar` / `MachineryButton` / `IndicatorElement` | 同名类 |
| 音效 | `Sounds/*.wav` → `ModHelper.PlaySound(modId, key)` | `ModLoader.LoadSoundsCoroutine`、`ModHelper.PlaySound` |
| 物品标签 | `ModifyTag` / `GetTagReadonly`（`CC_GRIND`/`CC_DOSE`/`CC_QUALITY`/`CC_ROAST`） | 通用 |
| 新增液体 | 见 §2 | `Liquid`、ChemX `3836660755` 的 `LiquidRegistry` |
| 顾客/定价 | `StoreClient.buyPriceModifier`、`OnItemSold`，派系 `FACTION_UPPER_LEVEL`/`FACTION_LOWER_LEVEL` | `StoreClient` |
| 生豆改色 | Harmony postfix `HydroponicDirectory.CoffeeBean` → `SetSpriteAndShapeFromMod` | 本仓库既有做法 |

---

## 8. Harmony 清单

| 目标 | 时机 | 干什么 | 在哪定义 |
|---|---|---|---|
| `HydroponicDirectory.CoffeeBean` | postfix | 把豆的贴图换成 `cc_bean_green` | §7 最后一行 |
| `WaterHelper.TransferLiquid` | postfix | 倒进另一个瓶子 → 两端清 `CC_GRIND`/`CC_DOSE`/`CC_ROAST` | G§5.5 |
| `WaterHelper.EmptyContainer` | postfix | 倒空 → 清同一批标签 | G§5.5 |

> 三处都不改原版逻辑，只挂回调；其余功能走官方 API，不改原版类。
