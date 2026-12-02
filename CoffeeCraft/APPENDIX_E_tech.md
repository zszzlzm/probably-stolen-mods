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
- **改原版液体的颜色不需要 Harmony**：`Liquid.color` 是 public 字符串，在 `OnGameLoadedEarly`
  里直接赋值即可（`Liquid` 的静态初始化早于模组加载，patch 静态构造来不及）。但**必须排在
  `LiquidDict` 重建之后**——`InitLiquidDict` 建的是同一批对象，顺序对了才不会被覆盖。
  当前改的是 `coffee_mush` 和 `caffeine`，见 `src/LiquidRecolor.cs` 与 D§3.1。
- 咖啡因的**瓶底档位**另需一个 Harmony postfix：`Liquid.GetColorBase` 只认 blue/red/dark，浅色会被判成
  dark 而发灰，所以 `CaffeineBasePatch` 在 postfix 里把「dark 且输入 = `bcc591`」改成 `blue`
  （原版对纯白酒精的 `ffffff → blue` 是同一招）。
- **幂等**：`Liquid.Liquids` 里已经有同 id 就跳过并打一行警告。重复注册会真的出事——
  `TransferLiquid` 是遍历 `Liquid.Liquids` 逐相搬运的，同一个液体出现两次就搬两遍。
- `isEvaporative` **保持 false**：`boilingPoint` 只当数值字段填，不调 `SetBoilingPoint`（那会顺手把
  `isEvaporative` 设成 true）。否则蒸发器会把咖啡浆当溶剂蒸走。
- `displayName` 是注册那一刻的快照（切语言要重进游戏，C§1.3 第五行）。
- 单位提醒：液体内部按 **0.001 ml** 存（`AddBaseWater(t, 750 * 1000)`），`SetChemContentML` 那套是浮点 ml——**只在一处转换**（`Liquids.Ml` / `Liquids.Ul`）。

---

## 3. 时间驱动

原版只有两个时间源：`onCycleEndSlotItemFunc`（一天一次）和 `onOneSecondItemFunc`（一秒一次），**没有每帧回调**。
所以三台机器都靠 mod 自建的 `MonoBehaviour` 时钟推进 `t`。完整论证与两种源的实际派发点见 **R§3.5**；G§3.5 / B§3.7 是同一套做法的复述。

落地在 `src/Tick.cs`，四条约定：

| 约定 | 为什么 |
|---|---|
| `new GameObject` + `DontDestroyOnLoad`，`Add<Tick.Driver>()` | 加载器重载场景时对象会被销毁，所以每次 `Add` 都问一遍「还活着吗」，不活就重建 |
| 只跑**注册进来的委托**，不遍历全场物品 | 同时最多几台机器在跑，全场扫一遍既慢又容易碰到别人的物品 |
| 回调逐个 `try`，抛异常的**当场摘掉** | 一台机器写坏了不该连坐另一台；反复抛的委托留在表里就是每帧刷日志 |
| 反向遍历 | 委托在自己的回调里 `Remove` 自己是常态（跑完就退订） |

---

## 4. 存档

- 只写物品标签，不新增自定义存档结构；烘焙中途退出 = 本次作废，浆留在原料瓶。
- 标签的存读档路径：`SaveItemNode.OnBeforeSerialize` / `OnAfterDeserialize`（详见 G§5.5 的核实结论）。
- **成品 `cc_coffee` 必须登记进物品目录**（2026-12-02 实机：读档后成品贴图整块空白）：
  `SaveManager.DecodeNodesInternal` 只用 `SetSprite(spriteAtlasPath, spritePath)` 还原贴图，**不还原 `useSpriteFromMod`**；
  没登记的 id 走 `DirectoryMaster.Item` 的兜底 `CreateEmptyItem("Items/itematlas", "unknown")`，那个 item 的
  `useSpriteFromMod = false`，于是按原版图集去 `harness.coffee-craft` 里找图 → null。
  修法：`directory.Add(Coffee.ItemId, Coffee.CreateBase)`，读档先跑工厂把 mod 贴图设好，再由 `SetSprite` 覆盖路径；
  `item.onLoaded` 里再 `SetSpriteAndShapeFromMod` + 补拥有标记（三台机器也是同一招，见 `Roaster.cs` / `Grinder.cs` / `Brewer.cs` 的 `onLoaded`）。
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
| 物品标签 | `ModifyTag` / `GetTagReadonly`（`CC_GRIND`/`CC_QUALITY`/`CC_ROAST`） | 通用 |
| 新增液体 | 见 §2 | `Liquid`、ChemX `3836660755` 的 `LiquidRegistry` |
| 顾客/定价 | `StoreClient.buyPriceModifier`、`OnItemSold`，派系 `FACTION_UPPER_LEVEL`/`FACTION_LOWER_LEVEL` | `StoreClient` |
| 生豆改色 | Harmony postfix `HydroponicDirectory.CoffeeBean` → `SetSpriteAndShapeFromMod` | 本仓库既有做法 |
| 化学模块仓 | `MachineBlender.SetupChemModuleGrid(bay, machine)`（**public static，直接调**） | `MachineBlender.SetupChemModuleGrid`、`MachineHeatingPlate.HeatingPlate` |

---

## 8. 化学模块仓（2026-11-29 定）

三台机器各挂一个 4×4 的化学模块仓，门槛与效果在 **A§2.3**。技术上只有四件事要记住：

| 事 | 怎么做 | 踩过的坑 |
|---|---|---|
| 建仓 | `GameGridInventory bay = new GameGridInventory(4, 4)`，放进 `MachineHelper.Panel(label, bay, "module")` | 一个化学模块是 2×2 格（32×32 px），4×4 正好 4 个 |
| 收什么 | `MachineBlender.SetupChemModuleGrid(bay, machine)` —— 原版加热板调的同一个方法，别自己抄一遍 | 它顺手做了三件事：只收 `MODULE_TYPE_CHEM`、`slotPriority = 3`、插进去 `SetModuleStuck`（拔不出来，要用模块抽取器·高级），还会维护 `CHEMICAL_MACHINE_UPGRADE_COUNT` 标签 |
| 数模块 | **自己数仓里的子物品**：`GetBodyStorage(machine, 1)` 里 `IsTag("MODULE_TAG")` 的个数，**并且封顶在 `ModuleSlots`**（`Modules.Count` 已封顶，`Modules.RawCount` 是原样） | **不能用 `MachineBlender.GetUpgradeCount`**：它读的是 `GetBodyStorage(item, 0)`，而我们的 0 号是电池槽，永远返回 0。**第二个坑**：绕过格子碰撞强塞（自检的 `UncheckedAccept`、或别的 mod）能让仓里多于 4 个，原样喂给 `2 + 2×n` 会算出 16 档；超员时只记一行 `module bay overflow` 日志，不删玩家东西 |
| 刷新面板 | 在同一个仓上 `onSlotAddItemEndFunc += ...` / `onSlotRemoveItemEndFunc += ...`（原版那套是 `=`，我们 `+=` 追加，不覆盖） | 模块进出后滑条上限、按钮可用性都要重算 |

### 8.1 面板控件的四个坑（M1 实测）

| 坑 | 表现 | 怎么办 |
|---|---|---|
| 控件默认**自动大写** | `MachineryText` 构造默认 `uppercase = true`，读数渲染成「40.0 S」「250.0 ML」，和附录 C 写的单位不符 | 建完立刻 `SetUppercase(false)`（`Roaster` 里的 `Lower(...)`） |
| 面板**要有标题** | 原版蒸发器的三个槽都带标头（「模组 / 容器 / 馏出液」），我们一开始图省事写成 `Panel(null, …)`，面板上就只剩一个空槽，玩家看不出哪格是原料哪格是成品 | 给每个容器槽一个短标头：烘焙机「浆瓶」、研磨机「原料瓶 / 成品瓶」（`cc.panel.*`）。`Panel(null, …)` 只是**不会崩**（`CraftingHelper` 就这么写），不是推荐写法 |
| `MachineryText.Status(label, value)` 自己拼冒号 | 传「剩余」得到「剩余: 0.00 s」 | 只能传标签，别自己加冒号 |
| 面板**没有独立状态行** | `cc.status.roaster.*` 四个键得有地方显示 | 阶段文字那一行兼作状态行：烘焙中显示阶段，其余时候显示结果 / 卡点（`RoastRun.SetLine`） |

### 8.2 颜色：文字有、按钮没有（M2 查证）

| 控件 | 颜色 | 出处 |
|---|---|---|
| `MachineryText` | **有** `SetColor(Color)`，直接写 `textNode.text.color` | `MachineryText.SetColor` |
| `CustomUIElement`（拾荒手记用的那套） | **有** `SetTextColor` / `SetImageColor` | 自绘窗口，不受面板风格约束 |
| `MachineryButton` | **没有**：`ApplyState(Sprite, Color tint, Color textColor)` 是私有方法，状态切换时把文字色写死成 `MachineryStyle.BUTTON_TEXT`；`plate` / `textNode` 是私有 `readonly` 字段；`MachineryStyle.BUTTON_TEXT` 是 `public static readonly Color`（结构体，连赋值都不行） | `MachineryButton.ApplyState` |

想做彩色按钮只有三条路，代价递增：

1. **给状态行染色**（现在用的）：卡点用原版警示色 `MachineryStyle.PROGRESS_FILL_WARNING`，结果用 `BODY_TEXT`。零风险、不碰原版。
2. **`SetFaceSprites`** 换自定义底板：能换按钮**底板**颜色，文字色还是深灰。
3. **Harmony postfix `MachineryButton.ApplyState`**：postfix 里写 `___textNode.text.color`（私有字段按名字取），查一张「按钮 → 颜色」的静态表，查不到就不动。留给 M5 统一做面板配色（K-77）。

**颜色一律复用 `MachineryStyle` 里的既有常量**，别自己写十六进制——那套色值已经和原版面板对齐了。

**一个控件建了必须放进容器**（`MachineryStack` / 面板），否则它不排版也不显示——M0 的「化学模块 n / 4」就是这么消失过一次。

**槽位序号是按面板顺序数出来的**（`MachineryPanelRow.GetStorage`），所以三台的排布都固定成：
`0 电池` → `1 模块仓` → 后面的槽。电池必须在 0 号，`MachineHelper.GetBatterySlot` 硬编码读 0 号。

**为什么模块一插就锁死**：这是原版对化学模块的规矩（`ModuleHelper.SetModuleStuck` → 模块自己带
`MODULE_STUCK_TAG`，`mayInventoryRemoveItemFunc` 直接返回 false）。好处是「这台机器就这么配了」是个真决定；
代价是配错了只能靠抽取器。我们没有额外加限制，也没移除它。

### 8.3 物品悬停：模组能往提示框里加行吗（M2 实测）

**能**，加载器留了两个公开事件：

```csharp
ModHook.OnCreateTooltipEarly;   // Action<RichTextBuilder, GameItem>
ModHook.OnCreateTooltipLate;
```

它们由 `ModInternal.CreateTooltipEarly/Late` 触发，而 `GameItemElement` 在拼提示框时会把一长串
`XxxHelper.CreateTooltip(builder, this)` 逐个调完——那条链模组接不上，但 Early 的位置正好在
**「售价 / 性价比」之后、风味文字之前**，也就是原版加热板那行「最高温度：99°C，加热速度：慢」待的地方
（`MachineHeatingPlate.CreateTooltip`，`builder.AddLine(..., RenderHandler.ColorPalette.LightRed)`）。

写法见 `src/MachineTooltips.cs`：

- `OnEnable` 里 `ModHook.OnCreateTooltipEarly += AddLines`，`OnDisable` 里减掉；
- 按 `item.identifier` 认机器（和原版一样），认不出就立刻返回；
- `builder.AddLine(text, true, ColorPalette.LightRed)` 加一行红字，`{0}` 用 `Text.Get` 填；
- 提示框每帧重建，异常只记一次日志，别刷屏；
- `Modules.Count(item)` 对**没放在地上的物品**也能读（`GetBodyStorage` 返回 0），所以摊位里那台也能正确显示。

### 8.4 「改好了」怎么才算数（2026-12-01 定）

视觉与手感类的改动，**不许靠读源码或看截图推断「应该没问题」**——要走到游戏里那一页、点那一下，看见才算数。
这条不是保守，是有账的：手册 chrome 连着估错三次（K-93 把蓝方块当坐标问题、K-94 字号基准取错、K-95 翻页 UI 用了双倍坐标），
三次都是「按代码看是对的」，三次都是玩家截图打回来。

落成三条：

- **能复跑的先写成自检**：读数、槽位行为、搬运量进 `scripts/test-m0.ps1` 那套（F§3），比人眼稳，也免得每次都麻烦玩家；
- **只能人眼看的**（版式、颜色、字距、悬停排版）在提案里就写明「进游戏看哪一页 / 点哪一下」，验完再下结论；
- **结论分两句写**：「代码上改了什么」是源码事实，「看起来对了」是待验——别合成一句，别用前一句给后一句背书。

### 8.5 别碰 `System.IO`：会被记成未声明权限（M5 实测）

模组里只要出现一次 `File.Exists` 这类调用，加载器就记成 **「读取或写入此电脑上任意位置的文件」**这个权限；
我们的 `<Capabilities />` 是空的，于是判定 `Changed` → **整个模组不加载**：

```
[咖啡工艺 / Coffee Craft] Changed: undeclared files
[咖啡工艺 / Coffee Craft] Not loaded: Changed (新版本使用了未声明的权限：读取或写入此电脑上任意位置的文件).
```

2026-12-01 想让探针「本机放个文件才打开」，读的是 `File.Exists(Path.Combine(ModHelper.GetModDataFolder(...), "probe.on"))`，
一进游戏就被拦。**重签救不回来**——判定依据是权限声明，不是哈希。

所以：

- **写**：只用 `ModHelper.WriteModDataFileText`（自检报告就是这么写的），它不走这条判定；
- **读**：不要读。需要「本机才有」的开关就做成**编译开关**（K-99 的 `COFFEE_PROBE`），别放文件探针；
- 真要读写任意文件，得在 `<Capabilities />` 里声明，玩家审核页上会看到这条权限——为一个咖啡模组不值得。

---

## 9. Harmony 清单

| 目标 | 时机 | 干什么 | 在哪定义 |
|---|---|---|---|
| `HydroponicDirectory.CoffeeBean` | postfix | 把豆的贴图换成 `cc_bean_green` | §7 最后一行 |
| `WaterHelper.TransferLiquid` | postfix | 倒进另一个瓶子 → 两端清 `CC_GRIND`/`CC_ROAST` 与自定义名称 | G§5.5 |
| `WaterHelper.EmptyContainer` | postfix | 倒空 → 清同一批标签 | G§5.5 |
| `Liquid.GetColorBase` | postfix | 咖啡因的浅色瓶底从 `dark` 改判成 `blue` | §2 |
| `GameItem.OnAddedToWeightedArea` | postfix | 咖啡进**称重区**时按顾客阵营写 Market 段 `ItemFeature`（±30 / −50） | B§4.4 |

> 都不改原版逻辑，只挂回调；其余功能走官方 API，不改原版类。
>
> **加价必须挂 `OnAddedToWeightedArea`，不能挂 `OnAddedToClientArea`**：原版的零售加价 / 小费
> 都加在称重区那个方法里，玩家把物品拖去议价走的就是它；挂到「顾客区」的方法上，直接拖秤时根本不触发
> （2026-11-30 实测踩过：卖价 250 正好是 192 × 1.30，全是原版那 15 %+15 %）。
>
> 后两处的 `postfix` 在 `src/PourTags.cs`：只在标签**确实开着**时才写（平时倒水什么都不做），
> `ModifyTag` 一律 `skipValidate: true`——原版正处在搬运循环里，这时候再触发一次形状/状态校验会重入库存逻辑，
> 原版自己搬液体时也是这么传的。每个补丁在一局里前三次无条件打一行日志，用来确认它真的挂上了（F§3）。
