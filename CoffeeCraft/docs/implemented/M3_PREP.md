<!-- doc: level=L2 code=M3 authority="M3 咖啡机实现前的就绪项、缺口、步骤、风险、验收映射" -->
# M3 咖啡机 · 实现准备清单

> **状态：已归档（M3 已落地）。** 本文是 M3 开工前的**盘点记录**——哪些就绪、缺什么、按什么顺序做。
> 当时的「缺」现在都已做完，现值看 [B](SPEC_brewer.md)、[A](../../APPENDIX_A_balance.md) §5 / §7.3、[IMPLEMENTED](../../IMPLEMENTED.md)。
> 2026-11-30 核对 `src/`、`mod/` 资源、本地化 CSV、手册 JSON 后整理；2026-12-01 归入 `docs/implemented/`。

## 0. 一句话结论

规格、数值、贴图、音效、文案都已就绪；真正缺的是**一组 Balance 常量、三个标签、两个注册、Brewer 实现本身**，以及**输出格和区域加价这两个在现有代码里没有先例的 API**。

## 1. 已就绪（不用再做）

| 项 | 证据 |
|---|---|
| 规格 | `SPEC_brewer.md` 十节完整：槽位、流程、评分、面板、状态机、连续萃取 |
| 公式与常量表 | A§5 公式 + 七种算例；A§7.3 整组旋钮；A§6 经济闭环 |
| 四种咖啡浆 | `Liquids.cs` 已注册 `cc_light/medium/dark/burnt`，有 `PulpAmount`、`RoastLevelOf`、`RoastLevelMax` |
| 模块仓 | `Modules.cs` 已有 `CreateBay/Setup/Count`，封顶 4 个 |
| 贴图 | `mod/Textures/Items/cc_brewer.png`（48×64）、`cc_coffee.png`、`cc_book.png` 全部落盘 |
| 音效 | `mod/Sounds/brewer_start.wav / brewer_run.wav / brewer_empty.wav`，出杯复用 `grinder_done.wav` |
| 文案 | CSV 已有 `cc.machine.cc_brewer.*`、`cc.item.cc_coffee.*`、`cc.upgrade.cc_brewer.*`、`cc.panel.brewer.*`（17 条）、`cc.status.brewer.*`（11 条） |
| 手册 | `mod/Books/cc_manual.json` 已有 4 页 18 条（但**没有咖啡机页**，见 §2） |
| 实现模板 | `Grinder.cs` 的 `Create()` 结构可直接照抄：槽位 → 控件 → 窗口 → 标签 → Run 对象 → 模块/槽回调 → 读档 Reset |
| 通用工具 | `Text.Get/Decimal1/Decimal2`、`Tags` 读写、`Tick` 自建时钟、`MachineTooltips` 都已可用 |

## 2. 缺口（M3 必须补）

| 项 | 现状 | 要做什么 |
|---|---|---|
| **Balance 常量** | 只有 `BrewWaterModules`、`BrewContinuousModules` | 按 A§7.3 补整组：`BrewSeconds`、`BrewMinPulpMl`、`BrewMaxPulpMl`、`DoseStepMl`、`BrewGapSeconds`、`BrewMaxCups`、`WaterMinMl/MaxMl/StepMl/DefaultMl`、`WaterPerPulp`、`WaterPurityFloor/Zero`、`TargetConcentration`、`ConcentrationFloor`、`PowerBrew`、`OptimalGrind/OptimalDoseMl`、`GrindTolerance/DoseToleranceMl`、`QualityWeights`、`PriceBase/PricePerQuality`、`RegionBonus`、`BrewCalories` |
| **标签** | 只有 `CC_GRIND/CC_ROAST/CC_QUALITY`（`CC_DOSE` 已删） | 加 `CC_PULP_SETTING`（float ml）、`CC_WATER_SETTING`（int ml）、`CC_CONTINUOUS_BREW`（bool）；成品写 `CC_QUALITY` + `CC_ROAST` |
| **成品物品** | 未注册 | 新增 `cc_coffee` 工厂：`InitChemItem` + `FoodItemHelper.InitFoodItem` + `SetChemContentML`（照 `MedsItemDirectory` 咖啡因药片），价值运行时写 |
| **机器** | 未注册 | `CoffeeCraftMod.OnItemDirectoryInit` 加 `Brewer.ItemId`；`OnModAssetsLoaded` 加「生成咖啡机」「自检：咖啡机」调试入口 |
| **实现文件** | 无 | `src/Brewer.cs`、`BrewSelfTest.cs`、`BrewAudio.cs`（或复用 `GrindAudio` 的播放模式） |
| **输出格** | 现有机器都没用过 `outputGrid` | 第一次接 `GraphUtils.TryAcceptAll` / `HasFreeCell`，4×4 窗口（照 `MachineChemFinisher` 缩到 4×4） |
| **区域加价** | 无先例，M0 标了要验但没验 | 自造 `ValueStage.Market` 的 `ItemFeature`，`valueModifier = ±30 / −50`；**不要用 `Discount`**（假折扣） |
| **手册页** | `cc_manual.json` 没有咖啡机页 | 决定是 M3 补，还是和 M4 的评分/定价一起补 |
| **网络升级链** | 全项目 `AddNetworkUpgrade` 为 0 处，三台机器目前只靠调试菜单生成 | 咖啡机的 1200 解锁链（前置研磨机）要和另两台一起补；属于上架/ M4 范围，M3 至少要知道 |

## 3. 建议实现顺序（每步都能单独验证）

1. **常量与标签**：补 `Balance`、`Tags`，编译过，不改任何行为。
2. **成品物品**：`cc_coffee` 工厂能在调试菜单生成，带质量/烘焙标签、能吃、价值字段正确。
3. **机器骨架**：`cc_brewer` 五槽（电池 0 / 模块 1 / 浆瓶 2 / 水箱 3 / 输出 4）、3×4 占格、能生成、能开窗。
4. **面板与状态机**：两个滑条、预估行、状态行、空转（料不对按了真响 `BrewSeconds`，不扣料不扣电）。
5. **结算主干**：固定 `d`/`W` 下扣料、扣水、扣电、计时、出杯（先不算分，Q 写 0）。
6. **评分与价格**：`Q = (45·s1 + 25·s2 + 30·s3) · 浓度系数`，价格 `round(12 × 萃出量 × Q / 100)`（K-105 后的现行式），再挂区域 `ItemFeature`。
7. **连续萃取**：开关、杯间 0.60 s、停止只停杯间、每杯独立结算。
8. **音效与悬停**：起转/循环/叮/干泵；机器悬停显示耗电与当前能力。
9. **自检与验收**：`BrewSelfTest` 覆盖可自动断言的部分；对照 F§1。
10. **手册页**：补咖啡机页（如果 M3 做）。

## 4. 风险与未决

| 风险 | 说明 | 先怎么验 |
|---|---|---|
| **输出格 API 无先例** | `HasFreeCell` 只快检，`cc_coffee` 是 1×2，可能「有空格但放不下」；真放失败要退料 | 先做一件固定物品的放入/退料最小用例 |
| **区域加价无先例** | `ItemFeature` 的 `ValueStage.Market` 构造方式、`GetCurrentValueMod` 的累加口径没实测 | 用调试物品先验 `marketMult` 是否在柜台实收里生效 |
| 成型机液体转移 | `ChemicalHelper.TransferLiquidToChem` 的实际签名与「反向水配给」用法 | 对照 `MachineChemFinisher.ChemFinisher` 反编译代码 |
| 剂量滑条动态范围 | 换瓶/扣料后 `dMax` 变，`SetRange` 是否自动把旧值钳进新区间 | 最小面板用例 |
| 水纯度口径 | `GetWaterPurity` 返回 per-10000，不是 0–100 | 用已知纯度的水打日志 |
| 退化路径 | 半份浆、未研磨、焦浆、混了两种 `cc_*`、瓶子被喝过一口 | 每条各一个自检用例 |
| 中途存档 | 本次作废、料不退；连续状态不持久化 | 读档后看槽位与标签 |
| 手册归属 | 现有 4 页 18 条不含咖啡机 | 先确认 M3 是否要补，避免和 M4 重复 |

## 5. 验收映射（F§1）

| 条目 | 内容 | M3 自检能否断言 |
|---|---|---|
| 第 9 条 | 18.5 ml 浅烘 + 研磨 3 + 纯水 → Q≈100、价值≈222 | 能（Q/价格/标签） |
| 第 11 条 | 成品能喝、有效果 | 只能人喝 |
| 第 13 条 | 未研磨 → Q=18、卖 58 | 能 |
| 第 14 条 | 倒瓶清标签 → 掉到 58 | 能 |
| 第 18 条 | 0/1/2 个模块 → 水量/连续解锁 | 能（按钮状态 + 滑条范围） |
| 连续萃取 | 8 杯上限、停止只停杯间、每杯独立 Q | 能（逐杯对答案） |

## 6. 这一轮明确不做

- 不写 `Brewer.cs`、不改 `Balance` / `Tags` / CSV / 手册。
- 不注册 `cc_brewer` / `cc_coffee`。
- 不动网络升级链（等 M4 或单独一轮）。
