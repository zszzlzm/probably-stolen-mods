<!-- doc: level=L1 code=P authority="三台机器是什么、玩家链路、里程碑、明确不做" -->
# 咖啡工艺 Coffee Craft · 计划书 v2（全线走液体）

> **L1 · 「是什么」** — 三台机器是什么、玩家链路、里程碑、明确不做
> 数值见 [A](APPENDIX_A_balance.md)，素材见 [D](APPENDIX_D_art_audio.md)，单机做法见 [R](SPEC_roaster.md) / [G](SPEC_grinder.md) / [B](SPEC_brewer.md)。

> **v4 改动（2026-11-28）**：咖啡机照「化学制剂成型机」做**反向的水配给**——瓶里是液体，产出一件**标好价格的固体成品**。
> **v3 改动**：烘焙度**做成真正的液体**（自建咖啡液体），不再靠瓶子标签假装；
> 三台机器全部是「左边瓶子槽、右边瓶子槽」（照蒸发器）。研磨度与用量仍记在瓶子上（它们是过程参数，不是液体种类）。
> 参考模组：Space Coffee（`3834667583`）、Coffee Delight（`3842518133`）、可能是实时的（`3842333957`）、
> **ChemX（`3836660755`）——它证明了模组可以往 `Liquid` 里加新液体**。

---

## 0. 一句话

用**原版搅拌机**把咖啡豆打成浆，然后三台机器把「一瓶浆」一步步做成一件**能卖能喝的咖啡成品**：
烘焙机按 40 秒时间轴定烘焙度 → 研磨机定研磨度与用量 → 咖啡机配水萃取、**直接压成成品**（价格刻在物品上），
最后按**顾客所在区**给价。

---

## 1. 为什么改成液体（关键事实）

| 事实 | 出处 | 含义 |
|---|---|---|
| 原版咖啡豆带 `BLENDABLE_TAG`（`InitChemItem(item, isBlendable: true)`） | `HydroponicDirectory.CoffeeBean`、`ChemicalHelper.InitChemItem` | **搅拌机就能把豆变成液体**，不需要我们做「生豆液」 |
| 一颗豆 80 g，其中 `coffee_mush` 16.15 / 50 g | `ChemicalCompositionHelper.SetCoffeeBeanComposition` | 一颗豆 ≈ **25.8 ml 咖啡浆**，做一杯（18.5 ml）刚好一颗多一点 |
| 官方 `ModHelper` 里确实**没有**加液体的方法，但 `Liquid` 的字段全是 public，`Liquid.Liquids` / `LiquidDict` / `IngestableLiquids` 都是 `public static` | `Liquid`、`ModHelper.cs` | **模组可以自己造液体**：`new Liquid{...}` → `Liquid.Liquids.Add` → 重建 `LiquidDict`。ChemX（`3836660755`）就是这么加进去 30 种液体的 |
| 蒸发器就是「左瓶子槽进、右瓶子槽出」的双容器结构 | `MachineEvaporator.Evaporator` | 三台机器照它抄结构即可 |
| `Liquid` 有 `color`（瓶子着色）、`particleSize`、`euphoria`（上头）、`lethality`、`metabolismRatePerDay`（可饮）、`boilingPoint` | `Liquid` | 烘焙度做成液体后，**瓶子颜色自己就会变深**；咖啡因/上头感走原版代谢，不用自己写 |

**结论**：不要熟豆和咖啡粉这两个中间物品；烘焙度直接做成**液体种类**（浅/中/深/焦各一种液体），
研磨度与用量作为过程参数记在瓶子上。这样只有 4 张机器图 + 1 张杯 + 1 张手册，没有中间物，也没有克重记账。

---

## 2. 玩家完整链路

```text
原版咖啡豆（贴图改绿 = 生豆）
   ↓ 原版搅拌机 + 水                     ← 原版就有，不用我们做
咖啡浆一瓶（含 coffee_mush ≈26 ml/颗）
   ↓ 烘焙机：左槽放浆瓶、右槽放空瓶，40 秒时间轴，掐点结束
浅烘 / 中烘 / 深烘 / 焦 的咖啡浆（cc_light / cc_medium / cc_dark / cc_burnt 四种液体，瓶子颜色不同）
   ↓ 研磨机：左槽熟浆瓶、右槽空瓶，研磨度 1–10 × 时间 0.00–11.00 s
同一档液体 + 瓶上记 CC_GRIND / CC_DOSE
   ↓ 咖啡机：左槽浆瓶 + 水槽 + 输出槽
咖啡成品 cc_coffee（固体，价格与品质已刻在物品上，可卖可喝）
```

---

## 3. 物品表（只剩 3 件新物品）

| ID | 名称 | 格数 / 像素 | 类型 | 价值 | 说明 |
|---|---|---|---|---|---|
| （原版）`coffee_bean` | 咖啡豆 → **生豆** | 16×16 | 不变 | 28 | **只改贴图**：褐色 → 青绿；仍能种、能卖、能搅 |
| `cc_coffee` | 咖啡成品 | **1×2 / 16×32** | FOOD / 可喝 | **按品质算** | 咖啡机产出：`unitValue = round(22 + 2×Q)`；`CC_QUALITY` 记在物品上；能卖、能喝。贴图以原版 `water_ration_small`（`Items/items_food`，16×32）为底改色 |
| `cc_book` | 咖啡工艺手册 | **2×3 / 32×48** | DOCUMENT | 50 | 双击打开：时间轴表 + 评分说明 + 「先搅后烘」的链路提示（**唯一周边**）。贴图以原版 `book2`（`Items/items_misc`，也就是 `chemistry_guide` 的图，32×48）为底改色；打开走 Paper 系统，正文用 JSON 写，纸张底图复用原版 `notebook_manual`（314×402） |
| `cc_roaster` | 烘焙机 | 3×4 / 48×64 | MACHINE | 900 | 见 §4.1 |
| `cc_grinder` | 研磨机 | 2×3 / 32×48 | MACHINE | 700 | 见 §4.2 |
| `cc_brewer` | 咖啡机 | 3×4 / 48×64 | MACHINE | 1200 | 见 §4.3 |

> 没有熟豆、没有咖啡粉、没有焦豆物品：烘焙度就是**液体本身**，焦了就是 `cc_burnt`（深黑，能卖但便宜）。
>
> **为什么叫「反向水配给」**：原版 `water_ration`（水配给 750 ml，小号 375 ml）是一件**固体物品**，
> 拖到瓶子/杯子上就变成液体（`mayThisTargetItemFunc` / `onItemTargetItemFunc` → `WaterHelper.AddBaseWater(t, ml*1000)`，
> 然后物品自毁；`FoodItemDirectory.WaterRation–SetupWaterRationPour`）。净水片走的是另一条：`SOLUBLE_TAG` 溶进容器（`AmenitiesItemDirectory.WaterPurificationTablet`）。
> 咖啡机走**相反方向**：瓶里的液体 → 在输出格压成一件**固体成品**，`unitValue` 直接刻在物品上，
> 卖的时候不依赖「容器里装了多少」怎么算——成型机（`ChemFinisherRecipe` + `TransferLiquidToChem`）就是这个套路。
>
> **单位提醒**（实测口径）：液体内部按 **0.001 ml** 存的（`AddBaseWater(t, 750 * 1000)`），
> 所以我们的「18.5 ml」在代码里是 **18500**；`SetChemContentML` 那套是浮点 ml，别混用。

### 3.1 新增液体（4 种）

| ID | 名称 | 颜色（瓶子） | particleSize | euphoria | 说明 |
|---|---|---|---|---|---|
| `cc_light` | 浅烘咖啡浆 | `#8a5a3b` 琥珀 | 200 | 1.0 | 一爆期结束得到，最贵 |
| `cc_medium` | 中烘咖啡浆 | `#4a2f38` 褐色 | 200 | 0.9 | 一爆后段结束，与原版 `coffee_mush` 同色系 |
| `cc_dark` | 深烘咖啡浆 | `#2a1a16` 深褐 | 200 | 0.8 | 二爆期结束 |
| `cc_burnt` | 焦咖啡浆 | `#14100e` 近黑 | 200 | 0.3 | 超时失败品，价值极低 |

> 咖啡机不再产出液体：它消耗浆、产出固体成品 `cc_coffee`（品质决定价值），所以不需要 `cc_brew`。

注册要做的三件事（照原版 `InitLiquid` 的写法，`Liquid.InitLiquid`）：

```csharp
var l = new Liquid();
l.identifier   = "cc_light";                              // 注意 SetIdentifier 是 private
l.part         = "PART_CC_LIGHT";                         // 必须自己按大写拼
l.currentPart  = "CURRENT_PART_CC_LIGHT";
l.displayName  = 本地化后的名字;                            // Mechanic 表里没有就注入（见 §7.1）
l.color        = "8a5a3b";
l.particleSize = 200;
l.euphoria     = 1.0;
Liquid.Liquids.Add(l);
Liquid.LiquidDict = Liquid.InitLiquidDict();              // public static，重建字典
// metabolismRatePerDay > 0 的还要进 IngestableLiquids（public static List）
```

---

## 4. 三台机器

三台都照蒸发器的结构：`MachineHelper.CreateMachineryWindow` + 容器槽（`SetupWaterSlot` 同款，只收带
`LIQUID_CONTAINER_TAG` 的瓶子/杯）+ 电池槽；都写入 `MODULE_UPGRADE_STAGE_INT = 2`，防扩建套件误判可升级。

### 4.1 烘焙机 `cc_roaster`（3×4 格 / 48×64）

**只有一个容器槽（2026-11-29）：原地换相，把瓶里的 `coffee_mush` 换成等体积的 `cc_*`，其余液体一个不动。**

| 槽位 | 收什么 |
|---|---|
| 浆瓶 | 1 格容器槽，收含 `coffee_mush` 或 `cc_*` 的瓶子 |
| 电池 | 1 格 |

**时间轴（固定火力）**

| 阶段 | 时间 | 指示灯 | 音效 | 瓶里的液体 |
|---|---|---|---|---|
| 脱水 | 0–10 s | 绿 | 无 | 仍是 `coffee_mush`（等于没烘，可重来） |
| 一爆·密集 | 10–20 s | 黄 | 10 s 起零星（≈1.2 s），线性收紧到 0.25 s | `cc_light` |
| 一爆·转稀 | 20–30 s | 橙 | 0.25 s → 1.0 s 渐稀 | `cc_medium` |
| 二爆 | 30–40 s | 红 | 更闷的零星，40 s 前收紧到 0.3 s | `cc_dark` |
| 超时 | ≥40 s | 红闪 | 停 | `cc_burnt`（焦，自动结束） |

- 开始条件：浆瓶里有浆（`coffee_mush` + `cc_*` 的合计 > 0）、电池够电。
- 结束时把瓶里的 `coffee_mush` 与已有 `cc_*` **原地合并换成同一档位的 `cc_*`**（等体积，水/脂肪/蛋白/咖啡因/杂质一个不动）；`< 10 s` 结束则什么都不改，所以烘不回去。已烘过的浆可以回炉再烘深。
- 计时：mod 自建每帧时钟（原版只有「一天一步」和「一秒一步」，见 §7.2 风险 1）；「结束」= 按当前秒数直接判定档位。
- 烘焙中锁住容器槽和电池槽（单槽机器只有这两个），结束后解锁。
- 面板：`ProgressBar`（40 s）+ 4 色灯 + 阶段/剩余秒数 + 「开始」「结束」两个按钮；灯用原生 `IndicatorElement`。
- 音效：爆音三通道轮转；运转底噪单独循环源，多台同时只播最近开始的那台。
- 中途存档/退出 → 本次作废（浆原样留在那个瓶里，不换相）。
- 细节见 [SPEC_roaster.md](SPEC_roaster.md)。

### 4.2 研磨机 `cc_grinder`（2×3 格 / 32×48）

| 槽位 | 收什么 |
|---|---|
| 左·原料 | 1 格容器槽，收 `cc_light` / `cc_medium` / `cc_dark` / `cc_burnt` 的浆瓶 |
| 右·成品 | 1 格容器槽，收空瓶 |
| 电池 | 1 格 |

| 参数 | 范围 | 步长 | 作用 |
|---|---|---|---|
| 研磨度 | 1–10（1 最粗、10 最细） | 1 | 写进成品瓶的 `CC_GRIND`，进评分 |
| 运行时间 | 0.00–11.00 s（连续模式不限时） | 0.01 s | 每 0.01 s 搬 0.05 ml **上游内容物**（5 ml/秒，预设模式上限 55 ml）；`CC_DOSE` 记其中**浆**的量 = 内容物 × 浓度 |

- 研磨=把浆过一遍磨盘：产出仍是浆，只是细度标签变了（这个游戏里「粉」没有单独形态，豆浆/咖啡浆都走液体）。
- 成品瓶记 `CC_GRIND`、`CC_DOSE`（本次转移的 ml）；烘焙档由液体本身带来（不用再打标签）。
- 原料瓶不够时就按剩余量转移并提示；原料瓶空了报「需要先烘焙」。
- 面板：研磨度滑条、剂量按钮组、浓度/余浆读数、「研磨」按钮（运行时变「停止」）和「连续研磨」开关。

### 4.3 咖啡机 `cc_brewer`（3×4 格 / 48×64）

| 槽位 | 收什么 |
|---|---|
| 左·浆瓶 | 1 格容器槽，收**任意 `cc_*` 浆瓶**；没有 `CC_GRIND` 就按 0 分 |
| 水槽 | 1 格容器槽，收水瓶（**与水培机同款**） |
| 输出 | 4×4 输出格，放成品 `cc_coffee`（照成型机的输出格） |
| 电池 | 1 格 |

**评分（0–100）**

```text
研磨分 = clamp(1 - |CC_GRIND - 最佳| / 6, 0, 1)      最佳：浅 3 / 中 5 / 深 8
浆量分 = clamp(1 - |d - 最佳ml| / 4, 0, 1)           最佳：浅 18.5 / 中 18 / 深 17.5
水质分 = 纯度 ≥ 96 ? (纯度−96)/4 : (纯度−96)/16      96 % 得 0、100 % 得 +1、80 % 得 −1；< 80 % 不开工
Q = 45×研磨分 + 25×浆量分 + 30×水质分（再 × 浓度系数，见 B§4.3.1）

d = 剂量滑条：下限 = min(该档标准剂量, 瓶内浆量)，上限 = min(瓶内浆量, 55 ml)；一杯至少一份，拆份不合法
没有 CC_GRIND → 研磨分 0、浆量分 0（照样出杯，Q ≤ 30）
```

- **浆量分按实际取出来的 `d` 算，不按标签算**——堵住「标签写 18.5、瓶里只剩 3 ml 也拿满分」，也覆盖瓶子被角色喝一口的情况。
- 未研磨的浆**不拒收**：能出杯、能卖、能喝，只是掉到 22–82 一件（没磨 = 只有水质分，自来水下 58；焦浆再打对折 29）。
- 每次一件：从浆瓶扣 `d ÷ 浓度` 的悬浮液（`d` 是浆量）+ 从水槽扣 **W** ml 水（滑条 20–90，默认 30），**在输出格生成一件 `cc_coffee`**：
  `unitValue = round(22 + 2 × Q)`、`CC_QUALITY = Q`、`CC_ROAST = 档位`；**成分全继承**（浆 + 豆自带的脂肪/蛋白/咖啡因 + 30 ml 水），不按 Q 合成。
- 输出格放不下就不开工、不扣料（照成型机 `CanOutput` 的做法）。
- 焦浆：研磨分与浆量分记 0，只吃水质（Q ≤ 30）——和未研磨同档，能卖，卖不上价。
- 面板：剂量滑条（预设「一份 / 整瓶」）、水量滑条、水纯度、浆的档位/细度/用量、萃出量、浓度、预估品质与售价、按钮「萃取」+「连续萃取」（无截止，B§3.8）。

---

## 5. 定价：按顾客算

| 顾客所在区 | 浅烘 | 中烘 | 深烘 | 焦 |
|---|---|---|---|---|
| 上层区（`FACTION_UPPER_LEVEL`） | **+30%** | 0 | −30% | −50% |
| 下层区（`FACTION_LOWER_LEVEL`） | −30% | 0 | **+30%** | −50% |
| 其他/游客 | 0 | 0 | 0 | −50% |

- 通道：**自己造一个 `ValueStage.Market` 的 `ItemFeature`，`valueModifier` = ±30**，它会被加进 `marketMult`（`GameItem.AccumulateFeatureStages`）；
  不要用 `ItemFeatureList.Discount()`——它只设 `preExposeValueModifier`，被顾客「识破」后 `GetCurrentValueMod()` 返回 0（`ItemFeature.GetCurrentValueMod`）。
- 成交价 = `ComposeStagedValue`：`unitValue × (1 + marketMult/100)`（`GameItem.ComposeStagedValue`）；`StoreClient.OnItemSold` 只是 `Action<GameItem,int>` 回调，不带价（`StoreClient.OnItemSold`）。
- 咖啡成品的基础价值 = round(22 + 2 × Q) → 22–222，再叠上面的区域修正（成品是固体，卖多少钱一眼可见）。

---

## 6. 平衡数值（首版）

| 项 | 数值 | 备注 |
|---|---|---|
| 一颗豆 | 80 g → ≈25.8 ml 咖啡浆 | 原版搅拌机出 |
| 一件用量 | 浆 17.5–18.5 ml + 水 30 ml | 浆量偏差 4 ml 内线性扣分；代码里 ×1000（单位 0.001 ml） |
| 研磨效率 | 5 ml 内容物/秒，单次上限 55 ml | 18.5 ml 浆 ≈ 41 ml 内容物 ≈ 8.20 s |
| 一件价值 | 22–222 × 区域修正（0.5–1.3） | 完美浅烘卖给上层：自来水 ≈ 257、纯水 ≈ 287 |
| 电力 | 烘焙 12/批、研磨 8/次、萃取 10/杯 | 对齐 Coffee Delight 量级 |
| 喝一件 | 咖啡因 + 少量精力 | 沿用原版消耗品口径 |

---

## 7. 技术方案

### 7.1 依赖的官方 API（已核实）

| 用途 | 接口 | 出处 |
|---|---|---|
| 机器注册 | `ModHelper.AddNetworkUpgrade(...)`（可设前置链） | `ModHelper.cs` |
| 双容器槽结构 | `SetupWaterSlot(slot)` + `mayInventoryAddItemFunc = IsTag("LIQUID_CONTAINER_TAG")` | `MachineEvaporator.Evaporator`、`MachineChemFinisher.SetupWaterSlot` |
| 液体转移/扣减 | `ChemicalHelper.TransferLiquidToChem`、`RemoveAllLiquid`、`WaterHelper.GetWaterPurity` | `MachineChemFinisher.ChemFinisher`、`WaterHelper.GetWaterPurity` |
| 每秒 tick | `GameItem.onOneSecondItemFunc`（全场每秒回调，只做环境刷新） | 实际派发 `EmporiumEntry.Update`；夜间快进连跑 360 次 `ChemicalHelper.RunNightlyChemicalSimulation` |
| 机器窗口/面板 | `MachineHelper.CreateMachineryWindow / Panel / PowerPanel / SetupBatterySlot / GetBodyStorage` | `MachineHelper.SetupBatterySlot–GetBatterySlot` |
| 面板控件 | 机器原生控件：`MachineHelper.Panel` + `MachineryStack` / `MachineryText` / `MachinerySlider` / `MachineryProgressBar` / `MachineryButton` / `IndicatorElement` | `MachineHelper.Panel`、`MachineryStack.Vertical`、`MachinerySlider`、`MachineryProgressBar`、`IndicatorElement.IndicatorColor` |
| 音效 | `Sounds/*.wav` → `ModHelper.PlaySound(modId, key)` | `ModLoader.LoadSoundsCoroutine`、`ModHelper.PlaySound` |
| 物品标签 | `ModifyTag / GetTagReadonly`（`CC_GRIND`/`CC_DOSE`/`CC_QUALITY`） | 通用 |
| **新增液体** | `new Liquid{...}`（字段全 public）→ `Liquid.Liquids.Add` → `Liquid.LiquidDict = Liquid.InitLiquidDict()`；可饮的再加进 `IngestableLiquids`；`part`/`currentPart` 要按 `PART_*`/`CURRENT_PART_*` 大写自拼（`SetIdentifier` 是 private） | `Liquid`、ChemX `3836660755` 的 `LiquidRegistry` |
| 顾客/定价 | `StoreClient.buyPriceModifier`、`OnItemSold`，派系 `FACTION_UPPER_LEVEL`/`FACTION_LOWER_LEVEL` | `StoreClient` |
| 生豆改色 | Harmony postfix `HydroponicDirectory.CoffeeBean` → `SetSpriteAndShapeFromMod` | 本仓库既有做法 |

### 7.2 风险与已有解法

1. **实时驱动**：原版机器的工序是**一天一步**（`onCycleEndSlotItemFunc`，`PlayerStore.EndNight`）；`onOneSecondItemFunc`
   （`EmporiumEntry.Update`）只做环境刷新。两者都给不了「40 s 连续」，所以 **mod 自建每帧时钟**（自己的 `MonoBehaviour` + `DontDestroyOnLoad`，不 patch 原版）。详见 R§3.5。
2. **面板实时刷新**：`3842333957`（RealtimeFurnace 0.6.9）已证明可行——它用 Harmony 把 10 台原版机器改成实时，
   并靠 `CustomUIManager/CustomUIElement/PixelWindow` + `TextMeshProUGUI` + `MaterialProgressText` 实时读表。
   我们只驱动自己三台机器，不动原版类；面板用机器原生控件（`MachineryStack/ProgressBar/Slider/Button` + `IndicatorElement`，见 G§7.1），不用 CustomUI。**风险解除**。
3. **定价符号**：`Discount` 正负号待实测，M0 一并验证。
4. **液体标签会不会丢**：烘焙度/研磨度记在**瓶子上**（物品标签），随物品走。
   **已核实**：存读档不丢（`SaveItemNode.OnBeforeSerialize–OnAfterDeserialize`）；换槽/换机器不丢；
   **倒浆就清**（`WaterHelper.TransferLiquid` + `EmptyContainer` 两处 postfix，两端都清），
   所以「磨好的浆倒进别的瓶」= 记录作废、等同未研磨。`Remove`/`RemoveMl`（机器扣料）不清。

### 7.3 存档

- 只写物品标签，不新增自定义存档结构；烘焙中途退出 = 本次作废，浆留在原料瓶；
- 卸载模组：瓶子退化成未知瓶/未知液体（与原版模组行为一致），手册里提醒先把咖啡喝掉。

### 7.4 兼容性

| 项 | 做法 |
|---|---|
| ID | 全 `cc_` 前缀；不占用 `coffee_roaster` / `coffee_maker` / `cp_*` |
| 液体 | 新增 4 种 `cc_*` 液体（不与原版/ChemX 撞 id）；注册时机放在 `OnGameLoadedEarly`，注册后重建 `LiquidDict`；与 ChemX 共存（它也是往同一个列表加，id 不撞就行） |
| 原版豆 | 只改贴图，不改数值/类型/组成 |
| 争豆 | 三方（我们 / Space Coffee / Coffee Delight）都吃 `coffee_bean`，这是有意的取舍 |
| 与实时模组共存 | 它只 patch 原版机器类，我们的机器是模组物品，不受影响 |

---

## 8. 贴图与音效清单

**贴图**（16 px/格）——比 v1 少了 8 张中间物

| 文件 | 尺寸 | 内容 |
|---|---|---|
| `cc_bean_green.png` | 16×16 | 生豆（替换原版豆外观，青绿） |
| `cc_coffee.png` | 16×32 | 咖啡成品（已落盘：10 色、判格 1×2；原版 `water_ration_small` 去掉水滴、把原版豆的一颗豆（`coffee_bean` 裁 (3,1)-(9,8)）贴进标签窗、水滴下面的青条改成 `cc_light`；脚本 `scripts/make_coffee_item.py`） |
| `cc_roaster.png` | 48×64 | 烘焙机（已落盘：16 色、alpha 3/255、游戏判格 12/12；脚本 `scripts/draw_roaster.py`，自检 `scripts/check_roaster.py`） |
| `cc_grinder.png` | 32×48 | 研磨机（已落盘：16 色、alpha 3/255、游戏判格 6/6；按实物照片画，竹木盖 + 黑胶风箱 + 刻度环 + 拉丝铝机身 + 出粉口 + 叮叮杯（杯里压粉锤）+ 木桩 + 银底盘；脚本 `scripts/draw_grinder.py`，自检 `scripts/check_grinder.py`） |
| `cc_brewer.png` | 48×64 | 咖啡机（已落盘：14 色、alpha 3/255、游戏判格 12/12；按实物照片画，玻璃水箱 + 5 个按键 + 镀铬冲煮头 + 压力表/旋钮 + 接水盘格栅 + 底盘；手柄与蒸汽/热水两根竖杆不画——游戏里没用途，实物上也是分开的两件；脚本 `scripts/draw_brewer.py`，自检 `scripts/check_brewer.py`） |
| `cc_book.png` | 32×48 | 手册封面（已落盘：10 色、判格 2×3；原版 `book2` 只改 3 个封面色 → `cc_medium` / `cc_light` / 中间色，标签与描边保持原版；脚本 `scripts/make_book_item.py`） |
| ~~`Textures/Paper/cc_book_page.png`~~ | 314×402 | **不用画**：直接拿原版 `notebook_manual` 当纸张底图 |

**已落盘（2026-11-29 复核）**：6 张全部通过技术校验——`Textures/Items/` 下自动走 Point 过滤（`ModLoader.LoadTextures/1746`），文件名即 sprite key（`ModLoader.LoadTexturesFromFolder`），判格依次 1×1 / 1×2 / 3×4 / 2×3 / 3×4 / 2×3（`GameItem.SetSpriteAndShapeFromMod`，`gridSize=16`），每张各有自检脚本；背景 alpha 用 3（咖啡成品那张沿用原版的 1 —— 判格只看 alpha>0，两者等效），全部判成整块矩形，正是设计想要的。

**美术上已定的取舍**
- 不做调色板收敛：原版 `turbo_booster_hypertech` 本身就白，咖啡机保持现在的亮度；
- 烘焙机控制盒里那两颗红灯保持画死当装饰，**指示灯只做在面板窗口里**，不再往机身上叠灯；
- 接水盘上不加杯子，保留现在的格栅。

**音效**（`Sounds/`，15 个文件；除 `roast_done` 是合成的以外，全部剪自你的录音）

| 机组 | 文件 | 来源 |
|---|---|---|
| 烘焙 | `roaster_run` 2.00 s 循环、`crack1_a/b/c`、`crack2_a/b`、`roast_done` 0.75 | 底噪与爆点剪自你自录的烘焙视频（53 Hz 电机线）；`roast_done` 是合成的 G5→B5→E6 三连音 |
| 研磨 | `grinder_start` 0.40、`grinder_run` 0.50 循环、`grinder_done` 0.55、`grinder_puff` 0.28、`grinder_empty` 1.50 | 全部剪自你 11-29 的 6 条研磨录音，逐条台账见 G§6.4；脚本 `scripts/make_grinder_sounds.py` |
| 萃取 | `brewer_start` 0.30、`brewer_run` 0.50 循环、`brewer_empty` 2.50 | 全部剪自你 11-29 的 3 条咖啡机录音（B§6.3 台账），脚本 `scripts/make_brewer_sounds.py`；出杯音复用 `grinder_done` |

---

## 9. 里程碑

| 阶段 | 内容 | 验收点 | 预计 |
|---|---|---|---|
| **M0 技术验证** | 工程骨架；双容器槽机器能不能建；液体转移；**面板实时刷新**；**区域加价走哪条通道**（`Discount` 是假折扣，见 B§4.4）；**倒浆清标签的 postfix 是否真的触发** | 一台空壳机器能灌瓶出瓶 | 1 天 |
| **M1 烘焙机** | 时间轴、灯、爆音、4 档标签、作废逻辑 | 40 s 走完，四档正确 | 2 天 |
| **M2 研磨机** | 双参数、按 ml 转移、细度/用量标签 | 8.20 s 转出 18.5 ml 浆，标签正确 | 1.5 天 |
| **M3 咖啡机** | 水槽、评分、装杯、可喝 | Q 公式与售价对得上 | 1.5 天 |
| **M4 定价 + 手册** | 顾客溢价/折价、手册纸页 | 上层顾客买浅烘多付 30% | 1 天 |
| **M5 美术 + 打包发布** | 6 张图（手册纸复用原版 `notebook_manual`）、15 个音效、平衡、README/工坊 | 工坊条目上线 | 1.5 天 |

合计约 **8.5 个工作日**（v1 是 9 天，且 v2 少了 8 张贴图和整套克重记账）。

---

## 10. 游戏内验收清单

1. 原版咖啡豆显示为青绿色，仍能种、仍能卖 28。
2. 豆 + 水进原版搅拌机 → 得到一瓶**含约 26 ml 咖啡浆**的混合液（另有脂肪/蛋白/咖啡因/杂质）。
3. 烘焙机：唯一的容器槽里放浆瓶 → 按「烘焙」→ 开始 → 绿灯无声；10 s 起黄灯 + 零星爆音。
4. 10–20 s 结束 → 液体换成 `cc_light`；20–30 s → `cc_medium`；30–40 s → `cc_dark`；40 s 不动 → 换 `cc_burnt` 并提示失败。
5. 0–10 s 结束 → **什么都不换**，瓶里还是 `coffee_mush`（等于没烘，仍可喝/可卖）。
6. 烘焙中存档退出 → 浆还在槽里、相没换、无残留状态。
7. 研磨机：研磨度 3 + 8.20 s → 搬 41 ml 内容物、其中浆 18.5 ml，瓶上 `CC_GRIND=3`、`CC_DOSE=18.5`。
8. 原料只剩 10 ml 内容物时设 11.00 s → 只搬 10 ml 并提示不足；连续模式磨到读数 18.50 ml 按「停止」→ 出 18.50 ml 浆并写标签。
9. 咖啡机：18.5 ml 浅烘浆 + 研磨度 3 + 纯水 → 一件 Q≈100 的咖啡成品，物品价值约 222；换脏水 Q 与价值明显下降。
10. 卖给上层顾客时浅烘 +30%、深烘 −30%；下层顾客相反；中烘都不变。
11. 咖啡成品能喝，喝后有效果（咖啡因/少量精力）。
12. 手册双击能读，写的时间轴/评分与实际一致。
13. 咖啡机收未研磨的浆 → 照样出杯，Q = 18，卖 58（上层 75 / 下层 41）。
14. 磨好的浆倒进另一个瓶子 → 两端 `CC_GRIND`/`CC_DOSE` 都清空，再萃取掉到 58。
15. 研磨机空载（左槽没瓶 / 空瓶 / 不是浆）按启动 → 只播空转音、1.50 s 后自动复位，不扣电、不出浆。

---

## 11. 我替你做的假设（可逐条否掉）

| # | 假设 | 备选 |
|---|---|---|
| A1 | 生豆→浆**用原版搅拌机**（豆本来就是 `BLENDABLE`），我们不做这一步 | 我们额外做一台「浸泡桶」（多一台机器，+2 天） |
| A2 | 烘焙机**整瓶转移**（一瓶浆进、一瓶浆出），不分次 | 按 ml 分次处理（更适合大批量，但逻辑复杂） |
| A3 | 研磨度与用量记在**瓶子上**；**倒浆就清标签**（倒进别的瓶或倒空，两端都清），未研磨的浆按 0 分收 | 记在机器上（瓶子一换就丢） |
| A4 | 成品是**固体物品** `cc_coffee`（反向水配给），价值刻在物品上 | 输出装咖啡的杯（容器物品 + 液体，价格要按内容物算） |
| A5 | 中烘两区都 +0；焦浆两区都 −50% | 焦浆两区都 −100% |
| A6 | 研磨度用原生滑条 `MachinerySlider`（**带读数**），运行时间用 ±0.10 s 按钮 | 两行都用手打数字的 `Input` 框 |
| A7 | 三台机器走网络升级链 900 → 700 → 1200（前置：水处理） | 手册里直接领 |

---

## 12. 明确不做

- 不做名片 / 电话订购 / 深夜商店 / 收纳柜（**周边只做一本手册**）
- 不做顾客磨粉订单（但**浆本身可以单独卖**）
- 不做实时火力滑条
- 成品**不可倒**进容器（照你说的：直接喝掉）
- 不做拿铁/摩卡等配方树（Space Coffee 的地盘）
- 不改原版豆数值、不改原版液体（`coffee_mush` 保持原样，我们只是把它换成 `cc_*`）
- 不做豆子保鲜度/氧化（留给 v2 之后）

---

## 13. 附录（详细内容单独成篇）

| 附录 | 内容 | 状态 |
|---|---|---|
| [A · 数值与公式](APPENDIX_A_balance.md) | 液体常量、机器参数、时间轴、研磨对照表、品质算例、经济闭环、可调旋钮、单位口径 | ✅ 已写 |
| B · 交互与面板规格 | 三台机器的槽位/控件清单、按钮状态机、错误提示条件、刷新频率 | 待写 |
| C · 文案与本地化 | 4 种液体 + 3 台机器 + 2 物品 + 手册正文 + 全部状态提示（中/英） | 待写 |
| [D · 美术与音效](APPENDIX_D_art_audio.md) | 每张贴图的格数/像素/调色板、面板指示灯规格、15 个音效的剪辑参数 | ✅ 已写 |
| E · 技术实现 | 液体注册骨架、tick 设计、标签与存档、面板刷新、定价钩子、Harmony 清单 | 待写 |
| F · 测试与验收 | 分阶段测试用例（含边界：倒空、混液、满瓶、读档、卸载、多机并发）、调试手段 | 待写 |
| G · 兼容矩阵 | 与 Space Coffee / Coffee Delight / ChemX / RealtimeFurnace / 原版机器 的逐条共存说明 | 待写 |

---

## 附：与三份参考模组的关系

- **Space Coffee**：证明了杯子 + 水质定等级 + 顾客只认某类货是可行的；我们不吃它的配方树。
- **Coffee Delight**：证明了官方 API 能做三台机器、顾客分层、标签注入；我们借它的「顾客分层 + 小费」思路，但评分换成过程参数。
- **可能是实时的**：证明了「机器实时运行 + 面板实时读表」在 0.46D 上做得到（Harmony + CustomUI），我们只驱动自己的机器。

---
