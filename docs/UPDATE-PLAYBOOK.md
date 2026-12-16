# 游戏更新预案（0.46D → 0.47）

> 触发条件：2026-12-11 作者更新「废料客与新货登场」（appid 4348910）。
> 本文写于 2026-12-07，证据都标了来源；没验证的地方写「未验证」，不要当结论用。
>
> 关于版本号：`Application.version` 现在是 `0.46D`（日志 `[ModLoader] audit: game 0.46D` 可查），
> 但商店页的补丁号是 `1.0.0.12` —— 两套编号并行。文中的「0.47」只是占位，
> **实际版本以更新后 `Application.version` 打出来的那个字符串为准**，manifest 里照抄它。

## 0. 先回答「会不会全挂」

**不会。而且大部分坏法都会自己叫出来。** 这不是安慰，是三条源码事实：

| 结论 | 证据 | 等级 |
|---|---|---|
| 版本号不是开关，更新后模组照常加载 | `ModLoader.cs` 加载时只看 manifest 里列了哪些 DLL，不比对 `GameVersions`；`Application.version` 只在 `ModUIManager.cs:954` 用于在列表里加一条警告、把版本号标红 | 源码事实 |
| 补丁打不上不会静默 | `0Harmony` 的 `PatchClassProcessor.Patch()` 捕获异常 → `ReportException()` 重新抛 `HarmonyException` → `PatchAll` 抛出 → `ModLoader.cs:1615` 的 catch 接住、`UnpatchAll`、记 `LoadError`，模组在列表里显示为加载失败 | 源码事实 |
| 类型/成员改名会编译报错 | 21 个 `[HarmonyPatch]` 里 13 个用 `typeof(X)+nameof(X.Y)` 或显式写上参数类型，绑的是编译期符号 | 源码事实 |

所以更新后可能出现的坏法，按「有多响」排：

| 失败模式 | 触发条件 | 你会看到什么 | 有多响 |
|---|---|---|---|
| **编译断链** | 类型消失、成员改名、签名变了 | `dotnet build` 报 CS0246 / CS1061 / CS7036，指到模组源码行号 | 最响，跑一条命令就全暴露 |
| **补丁打不上** | 字符串目标（`HarmonyPatch(typeof(X), "方法名")`）在 0.47 里没了 | 那个模组加载失败，模组列表里一行红字 | 响，但要主动去看 |
| **语义漂移** | 方法还在、名字没变，但里面换了算法/数值/顺序 | 补丁照常生效，`Harmony: N` 一个不少，**功能悄悄不对** | **无声** ← 唯一必须人眼看的 |
| **资源 / id 改名** | 物品 id、图集路径、本地化 key 变了 | 问号图、英文界面、原样 key，日志里刷 `was not found` | 弱，靠读日志 |
| **存档不适配** | 存档结构或物品目录被重置 | 老档里 mod 物品变成未知物品 | 痛，但发生在玩家那边 |

**一句话：真正需要担心的只有第三行。** 前两行今天就能做成一张表，最后一行只能在玩家存档上试。

## 1. 更新前必须先做完的三件事（12-07 已完成）

| 产物 | 位置 | 为什么现在做 |
|---|---|---|
| 0.46D 程序集快照（161 个文件 + 哈希） | `backups/game-0.46D-2026-12-07/` | Steam 更新会覆盖 `Managed/`。没有旧 DLL 就没有基线：做不了新旧对比、编不了给旧版的包、也复现不了「更新前是好的」 |
| 补丁数基线（26 个模组） | `baselines/game-0.46D.json` | 语义漂移在日志里唯一的痕迹就是 `Harmony: N` 变了。没有基线，N 是多少都没有意义 |
| 体检脚本 | `tools/build_all.sh`、`tools/patch_baseline.py` | 把「要不要慌」变成两条命令、两张表；已在 0.46D 上验证 11/11 PASS |

> ⚠️ 基线是在 **2026-12-07 01:46 那局** 的日志上采的，当时 CoffeeCraft 还是 1.0.5。
> 更新前用当前构建**再进一次游戏**，重采一次：
> `PY="$(bash tools/find-python.sh 'import sys')" && "$PY" tools/patch_baseline.py collect -o baselines/game-0.46D.json`

## 2. 更新到达后：90 分钟流程

**每一步不过，就别进下一步。**

### 第 0 步 · 先别启动游戏
一启动就可能写存档、回写 mod 信任记录。先把存档目录整份拷走：

```
%USERPROFILE%\AppData\LocalLow\Questing Goose Studio\Probably Stolen
```

（`save_*.es3`、`SaveFile.es3`、`ModConfigs/`、`ModData/` 都要。）

### 第 1 步 · 编译体检（约 2 分钟）

```bash
bash tools/build_all.sh
```

- **全绿** → 结构层没问题，跳到第 3 步。
- **有 FAIL** → 看输出的 CS 错误段，按这张表改：

| 错误码 | 含义 | 改法 |
|---|---|---|
| CS0246 | 类型没了/改名 | 在 `probably_stolen_decomp` 里搜同义名，改引用；顺带查这个类型是不是被拆成了两个 |
| CS1061 | 成员没了/改名 | 同上；若是属性改成了方法，注意调用形式 |
| CS0117 | 静态成员没了 | 常见于常量被挪进配置表，改成读表 |
| CS7036 | 参数个数变了 | 补参数；**优先用带显式类型的 `HarmonyPatch` 重载**，别让它以后又静默匹配错 |

每改完一个模组就重跑一次 `build_all.sh`，不要攒着一起改。

### 第 2 步 · 反编译新 DLL，只看被改的那几处

```bash
"$HOME/.dotnet/tools/ilspycmd.cmd" -o probably_stolen_decomp-0.47 \
  "<游戏>/Probably Stolen_Data/Managed/Assembly-CSharp.dll"
```

只对第 4 节列出的触点做 diff，不要全库看——改动量大，全看会淹掉信号。

### 第 3 步 · 干净 profile 跑一次，采补丁数

本地 `Mods/` 里现在有 12 个本地模组，另订阅了 15 个工坊条目（共 30 个启用）。
**第三方模组失败会盖住我们自己的问题**，测试时先只留 11 个本地模组，工坊的先退订。

启动 → 退出 → 对比：

```bash
PY="$(bash tools/find-python.sh 'import sys')"
"$PY" tools/patch_baseline.py diff baselines/game-0.46D.json \
  "$USERPROFILE/AppData/LocalLow/Questing Goose Studio/Probably Stolen/Player.log"
```

判定读法：

- `OK` —— 补丁数没变。
- `CHANGED` —— **不等于坏了**。原版把两个重载合并成一个，N 也会变小。要去看那个方法本身。
- `MISSING` / `—` —— 模组根本没加载，去日志里找 `LoadError` 那几行。
- `WARN` —— 补丁数没变，但有 `was not found` 类警告，多半是贴图/本地化。

### 第 4 步 · 语义核对（唯一没有人替你做的部分）

不是所有模组都要查。**「有没有 Harmony 补丁」不等于「风险高低」**——Pharmacy 一个补丁都没有，
但它是这次的头号风险（往静态配方表里追加，见第 3 节）。按这张表查：

| 模组 | 触点 | 0.47 里要确认什么 |
|---|---|---|
| Pharmacy | `ChemFinisherRecipe.chemFinisherRecipes`（static List 追加，无补丁） | 原版要加火药配方，会不会把这套「打开就重新遍历」改成缓存/下标取；我们两条配方还在不在滚动列表里 |
| ChemResale | `GameItem.GetNegociatedValue`、`StoreClient.IsClientBuyingThisItem`、`WaterFeatureHelper.UpdateWaterFeature` | 计价分支还在不在；「沟渠水 −90%」兜底有没有被原版自己修掉（修了就和我们的补丁打架）；火药会不会走进试剂转售的路径 |
| CoffeeCraft | `GameItem.OnAddedToWeightedArea`、`HydroponicDirectory.CoffeeBean`、`Liquid.GetColorBase`、`WaterHelper.EmptyContainer/TransferLiquid` | 咖啡豆目录工厂、液体取色、搬液接口；**另外单独确认「咖啡师起始专精」和新开局情景 The Junker 是不是同一套注册** |
| GenerousBuyer | `StoreClient.IsItemInVarietyList` | 「种类多样」规则本身有没有被改；文本 key 还是不是 `ui_nego_no_variety`；新类别（弹药）会不会被这条规则扫到 |
| NutrifruitSlim | `HydroponicDirectory.Nutrifruit`、`PreBuiltItemHelper.CreateNutrifruitHuge` | 巨型营养果的 3×3 定义还在不在；新货有没有引入新的营养果变体 |
| HeatNights | `StolenHelper.CreateStolenItemTooltip` | 赃物 tooltip 的构造方式；「25% 热度」这句文案有没有改 |

其余五个（FilterPrinter 的机器主体、ReductionFern、PurifyingUncapped、ScavGame、LuxuryNomoreInjector）
先看编译结果就够，出问题再单独查。

### 第 5 步 · 实机跑一轮受影响的循环
用 `turbo_booster`（一次性涡轮增压器）拖到机器上 = 跑完一个周期。
优先验：化学精制机配方（Pharmacy）、滤芯打印（FilterPrinter，尤其 37 种截留物质表要不要补新物质）、烘焙/研磨/萃取。

### 第 6 步 · 打包上传
照各模组 `packaging/UPLOAD.md`。manifest 的 `<GameVersions>` **整组替换成最新版一条**
（`<Version>新版本号</Version>`，旧条目全删，不追加不保留）——2026-12-12 起的约定，
理由与证据见 §11。玩家可见的版本串（游戏内面板、工坊描述「游戏版本」行）也只留最新版。

## 3. 这次 0.47 的具体风险点

公告正文（`ISteamNews/GetNewsForApp`，2026-12-07 取）已明确的内容：

- 新开局情景 **The Junker（废料客）**
- 枪匠扩展：**弹药装填** —— 新弹药 12 号霰弹、新机器「弹药装填台」（**打烊后过夜加工**）、
  每发需要**弹壳 + 弹头 + 底火 + 火药**、口径规则（弹壳/弹头按口径分，底火/火药通用）、
  旧弹壳可清洗复用、**火药走一条新的化学配方**、其余装填材料可以 3D 打印
- 公告自己说明「这只是更新的一小部分」

对着这五条，把风险从高到低排：

| 排 | 我们会撞到的 | 直接受影响的模组 | 为什么 |
|---|---|---|---|
| 1 | **新的化学配方（火药）** | Pharmacy、ChemResale | 药房两条配方是往 `ChemFinisherRecipe.chemFinisherRecipes` 这个 `static List` 里追加的，靠「UI 每次打开都重新遍历」。原版自己加配方时最容易顺手改成缓存/按下标取——那我们的两条就不显示了（历史上被误判成「成型机配方保护」冲突，见 README） |
| 2 | **新开局情景 The Junker** | CoffeeCraft | 咖啡工艺带「咖啡师起始专精」和情景图标，走的正是开局情景/起始专精这套注册。新情景 = 这套系统被改的概率最高 |
| 3 | **打烊后过夜加工的新机器** | CoffeeCraft、FilterPrinter、ReductionFern | 三家的机器都长在原版机器基类/加工循环上。新增一条「关门后继续跑」的时钟路径，可能动基类的时间推进接口 |
| 4 | **新物品（弹药/弹壳/底火/火药）** | NutrifruitSlim、LuxuryNomoreInjector、GenerousBuyer | 新物品必然动目录工厂和类型表。小营养果改的是水培目录工厂，奢侈品改的是 `MedsItemDirectory`；「种类多样」规则也可能被新类别踩到 |
| 5 | **截留物质表** | FilterPrinter | 37 种滤芯照着 0.46D 的物质表生成。新增物质 = 表要补，否则玩家会觉得「漏了一种」（不崩） |
| 6 | **新 NPC / 新顾客类型** | ChemResale、GenerousBuyer | 两家都补了 `StoreClient` 的方法；新顾客类型常伴随这个类改动 |
| 7 | **物品 id 撞名** | 全部 | 我们用 `cc_*` / `fp_printer` / `restoring_fern_*` / `nf_huge` / `calm_agent` 这类前缀，撞的概率低。更新后扫一遍：<br>`grep -oE "cc_[a-z_]+|fp_printer|restoring_fern[a-z_]*|nf_huge|calm_agent|painkiller_pill" probably_stolen_decomp-0.47/*.cs` |

> 公告只透了一部分。**真正的全量清单 12-11 才出**，所以第 3 步的「编译 + 补丁数」两条体检
> 必须真的跑，不能靠这份表猜。往后还有两波更新，见第 4 节——那两波会改掉这份风险表的排序。

## 4. 往后看：三波更新，不只是「修一次」

官方 2026-11-13 的路线图公告（`Upcoming Free Updates: What to Expect?`，gid 1849192144184005）写明了三波：

| 时间 | 内容 | 撞到我们谁 |
|---|---|---|
| **12 月中**（12-11） | Junker 开局情景 + **专属起始天赋**；**Expeditions（雇佣、装备、派遣拾荒者外出）**；Fence（销赃商）小型扩展；大概率另有弹药/25mm 榴弹/三级手工 SMG/护甲 | ScavGame、CoffeeCraft、HeatNights、GenerousBuyer |
| **1 月底** | Organ Dealer 开局情景：器官、血液、特定肉类交易；**血液过滤与除病**；**血型价值修正**；黑市打手探险；多台新机器 | Pharmacy、ChemResale、FilterPrinter、LuxuryNomoreInjector |
| **4 月** | Street Food Vendor：顾客到店就餐、多国料理**含中餐**、**制作与供应饮品和甜点**；**水产与水培扩展** | CoffeeCraft、ReductionFern、NutrifruitSlim |

### 4.1 两次「功能被官方做了」，不是兼容问题

这两条和「补丁失效」性质不同，得单独想清楚：

**① ScavGame（拾荒手记）vs Expeditions —— 12 月就撞。**
我们做的是「玩家亲自玩 6×4 拾荒小游戏」，官方做的是「雇人、配装备、派出去」。**卖点不重叠，
可以共存**；但 ScavGame 的 6 个补丁全打在 `DumpingGroundLocation.BuildPanel/OnScavenge`、
`MapUIManager.Return/ReturnNow/ScavengeButtonClick`、`ItemSpawner.Spawn`——派遣系统必然改这几个类。
而且这 6 个全是**字符串目标**，编译期查不出来，只能靠补丁数对比发现。
判断：12-11 如果这 6 个还打得上去，就只做适配、不动设计；如果 `MapUIManager` 被大改，
**宁可先把它标成「待重构」下架一阵**，也不要在旧结构上加补丁——那种修法每更新一次就要还一次债。

**② CoffeeCraft vs Street Food Vendor —— 4 月才撞，但现在就该定方向。**
官方要加「制作与供应饮品和甜点」。咖啡就是饮品。这不是补丁会不会失效的问题，
是**核心卖点会被官方覆盖**。我的看法：不要因此砍掉，咖啡工艺的深度（烘焙度、研磨度、萃取、
九页手册、化学四级解锁）比「能卖一杯饮料」细得多，官方那套更可能停在「配方→成品」。
方向应该是把定位从「给你咖啡」挪到「给你一套比官方深的咖啡流程」，并且**现在就把物品 id 和
官方可能用的饮品 id 明确分开**（我们已经是 `cc_*` 前缀，保持住，别改成 `coffee`、`drink` 这种通用名）。

### 4.2 一个能提前省掉两波债的改法

Pharmacy 现在是「往 `ChemFinisherRecipe.chemFinisherRecipes` 静态表 `Add` 两条」。
1 月要加血型、除病、器官相关的一堆化学内容，这张表只会越挤越乱；`Add` 的写法对表的
结构变化很敏感（顺序、去重、是否被缓存）。

建议改成**幂等合并**：读表 → 按 id 找自己那两条 → 没有才加、有就更新字段。
代价是多二十行，收益是之后原版往里塞多少条都不影响我们，而且重复加载不会加出重复配方。

### 4.3 两条不能碰的红线（第一条已经生效了）

作者 11-08 宣布弃用四项「加载器无法静态审查」的能力，**在 `open_beta` 里已经从「弃用」变成「拒绝」**。
源码证据：`ModScanner.REFUSE_UNSCANNABLE_CAPABILITIES = true`（`ModScanner.cs:2163`），
而 `ModCapability.Retiring` 与 `IsRefused` 对这四个能力返回 true，且调用处写死 `allowCapability: false`
——**在 manifest 里声明也没用，直接不给加载**。

| 能力 | 触发写法 | 我们现在的状态 |
|---|---|---|
| `threads` | `new Thread`、`ThreadPool.*`、`System.Timers.Timer`、`System.Threading.Timer`、`Parallel.*`、`Task.Run` / `TaskFactory` | 11 个模组里 **0 处** |
| `native` | 任何 `DllImport` | 0 处 |
| `dynamic-code` | `Assembly.Load(...)` 之类运行时加载代码 | 0 处 |
| `reflection-external` | 反射的目标类型**静态解析不出来**（"on a computed type"），或反射进引擎/系统程序集 | 见下 |

**`reflection-external` 这条要特别说清楚，因为我们确实在用反射**：CoffeeCraft 和 ReductionFern 各有一层
`SeedPreviewCompat`，靠 `AppDomain.CurrentDomain.GetAssemblies()` + `GetType(字面量常量)` 去挂第三方预览模组。
它能通过，是因为**类型名是字面量常量**（`PreviewModEntryType`），扫描器能解析出来并判定目标是「另一个模组」
而不是引擎/系统代码。实测这两个模组都正常加载（`trust=Match`）。

所以边界是：**反射第三方模组 + 字面量类型名 = 现在允许；反射的 Type 是算出来的 = 直接拒载。**
以后写兼容层，别把类型名拼出来（`"A." + something`），也别 `GetAssemblies()` 里拿到 Type 再反射它的成员。

第二条红线是**声明式**的，还没生效但已经在代码里写好了：`ModUIManager.cs:943` 的文案

> Uses files or the internet and is not verified by the developers.
> From the next game update such Workshop mods only load once verified.

也就是说 `files` / `network` / `process` 这三种「能扫但高危」的能力，将来工坊 mod 用了就得官方验证。
11 个模组现在全是空的 `<Capabilities />`，这是资产，别为了图省事破坏它——
要读写自己的数据，继续走 `ModHelper.GetModDataFolder` 那一套。




## 5. 玩家侧

- **工坊条目不要隐藏**。隐藏对已经订阅的玩家无效（他们本地已经有一份），只会让新玩家找不到。
- 更新说明写清楚三件事：适配到哪个版本、哪些功能变了、没适配的怎么临时关掉。
- 最痛的是老档：如果 0.47 重置了物品目录，玩家存档里的 mod 物品会变未知物品。
  给玩家的建议是**更新前先把 mod 物品卖光/丢掉**，这比事后修档便宜得多。
- 我们自己在**副本存档**上试更新，不要在唯一在玩的存档上试（`save_14.es3` 是当前推进中的档）。

## 6. 回滚

- 我们这边随时能回：`backups/game-0.46D-2026-12-07/Managed` 是完整的 0.46D 程序集，
  `git log` 里有每个模组当时的源码，重编旧包不需要联网。
- 玩家那边没有官方回退入口，只能靠 Steam 的 depot 下载（`download_depot`），**不承诺**。

## 7. 下次能省一半时间的两件事

1. **每个补丁配一条 `Applied:` 日志**（`docs/RETROSPECTIVE.md` §9 第 9 条已经写了这条约定，
   但目前只有 `LuxuryNomoreInjector` 真做了）。有了它就不用数 N，直接看「命中没命中」。
2. 把 `tools/build_all.sh` + `patch_baseline.py` 串成一个 `tools/update_check.sh`，
   更新后一条命令出两张表。现在分成两条是有意的——编译错了应该先修，不该继续往下跑。

## 8. 测试版体检结果（2026-12-08，`open_beta` 分支）

分支 `open_beta`，buildid `27211094`（0.46D 是 `26525552`），安装于 2026-12-08 12:10。
`Assembly-CSharp.dll` 4,820,224 → 5,381,896 字节（+11.6%），sha256 `a9c1024e…`。

### 8.1 一句话结论

**11 个模组一个都不用改就能编译；19 个补丁目标里 15 个方法体一字未变；
补丁数、专精图标、试剂计价三项实机验证全部通过。这一版不需要发版。**

### 8.2 编译

`bash tools/build_all.sh` → **11/11 PASS**。类型、成员、签名、泛型约束没有任何一处断链。

### 8.3 补丁目标方法体比对

六个字符串目标全部存在、签名一致（含重载检查，均无重载歧义）：
`WaterHelper.HandleFilter(string,int,GameItem,GameItem)`、`HydroponicDirectory.CoffeeBean()`、
`HydroponicDirectory.Nutrifruit()`、`PreBuiltItemHelper.CreateNutrifruitHuge()`、
`StolenHelper.CreateStolenItemTooltip(...)`、`MedsItemDirectory.Injector(...)`，
以及 ScavGame 的六个：`MapUIManager.Return/ReturnNow/ScavengeButtonClick`、
`DumpingGroundLocation.BuildPanel/OnScavenge`、`ItemSpawner.Spawn(string)`。

方法体逐字对比（`tools/method_diff.py`，覆盖 19 个目标）：**15 个一字未变**。有改动的 4 个，
其中 3 个是重构或附加调用：

| 方法 | 改动 | 判定 |
|---|---|---|
| `WaterHelper.TransferLiquid` | `GetTagReadonly(x).GetInt()` → `ReadTagInt(x)`，四处 | 纯重构，语义相同 |
| `GameItem.OnAddedToWeightedArea` | 多一行 `ApplyRestrictedFeatureToChildren()` | 附加调用，CoffeeCraft 的 postfix 不受影响 |
| `MapUIManager.Return` | `EmporiumEntry.Instance.afterhourInventory.childItems.Count > 0` → `HiddenStashHelper.HasLooseItemsOnGround()` | ScavGame 只做「关窗」Prefix，不受影响 |

**唯一一处实质性改动是 `GameItem.GetNegociatedValue`（ChemResale 的补丁目标）**：

```csharp
// 0.46D
ComposeStagedValue(totalBaseValue, innateMult, marketMult, finalFactor, itemMiscValue,
                   WaterHelper.GetContainerPrice(this));
// beta
int num = (int)lateUnitValue;
ComposeItemValue(totalBaseValue, innateMult, marketMult, GetStampedEventMarketMod(), finalFactor, num)
  + (itemMiscValue - num);
```

多了一条「事件市价修正」分支。但 `ComposeItemValue` 内部仍然调 `WaterHelper.GetContainerSalePrice(this)`，
而那个函数遍历特性时**跳过 `isDisabled` 的**（`WaterHelper.cs:635-645`）——正是 ChemResale 的 Prefix
干的事（读价前把水质特性 `isDisabled = true`）。所以机制还在链路上，**应该仍然成立**，但要实机验一次。

### 8.4 版本系统变了，但仍然不拦加载

新增 `ModGameVersion`，`Current => "1.0.1.2"`。同时 `Application.version` 也从 `0.46D` 变成了
`1.0.1.2`——`[ModLoader] audit: game 1.0.1.2` 这行就是 `Application.version`，所以**作者整体换了编号方案**，
不是两套号并存（0.46D 时期的那句「两套编号并行」在这个 build 里已经不成立）。

`ModGameVersion` 只被三处用到：`ModHelper`（导出成模组可用的 API）、`ModSecurityDebug`（打印）、
`ModUIManager.cs:950`（列表警告）。**加载路径仍然完全不看版本**，第 0 节的结论没变。

三个要点：

1. 我们的 `<Version>0.46D</Version>` 会被判为 `Match.Legacy`（"pre-1.0 numbering, ignored"），
   **不报警**（`NeedsWarning` 对 Legacy 既不返回 false 也不置 true）。实测：11 个模组加载后
   模组列表没有版本相关的红字。
2. 新增给模组的 API：`ModHelper.GetGameVersion()`、`IsGameVersionAtLeast(str)`、`GameVersionMatches(str)`。
   这是官方给「一个 DLL 兼容多个版本」留的口子，以后不需要为新旧版各编一份。
3. 想在界面里显示成绿色（"covers 1.0.1.2"），就在 manifest 里**两条都写**：
   `<Version>1.0.1.2</Version>`（新版认）+ `<Version>0.46D</Version>`（旧版认）。
   新版 `NeedsWarning` 遇到第一个 `Yes` 直接返回 false，旧版 `VersionMatchesGame` 命中 0.46D 也不报警。
   > ⚠️ 已废弃（2026-12-12）：「两条都写」不再采用，现行约定是整组只留最新版一条，见 §11。

### 8.5 内容面的变化

| 项 | 变化 | 对我们的影响 |
|---|---|---|
| 类型 | +43（`MachineAmmoPress`、`ArmorDebug`、`GunModEditor`、`MachineRecycler`、`SpecialistHelper`、`HiddenStashHelper`…），4 组 `Expedition*` 被重构成 `ExpeditionRun/Outcome/Payment` | 无直接冲突；`DumpingGroundLocation` 120→122 行、`MapUIManager` 519→520 行，**ScavGame 的宿主类几乎没动** |
| 液体 | +5：`char`、`saltpeter`、`sulfur`、`black_powder`、`catalytic_culture` | 都是试剂，**不是**截留类别；污染物仍是原来的 9 种 → FilterPrinter 的 37 种滤芯不缺项 |
| 化学配方 | 7 → 8，新增 `gun_powder` | `ChemFinisherUIManager.OpenUI` 仍然每次遍历静态表（同一行代码）→ Pharmacy 的注入机制不变 |
| 专精 | 新增 `SpecialistHelper`（water/farmer/gunsmith/chemist/rancher/aquaculture/junker/winemaker…），`StartingPerkContent` +163 行 | CoffeeCraft 的「咖啡师」注册 API 签名没变（编译通过），但**新游戏界面里还出不出得来要实机看** |
| 物品 id | 用我们的 8 个前缀去扫，**0 处撞名** | — |
| 存档 | 两个版本都没有存档版本号字段；`lateUnitValue` 是从存档读的（旧档为 0） | 没有显式迁移机制，旧档应该是「读得进、数值略变」 |

### 8.5.1 新机器「重新包装机 / Repackager」对简单热度有没有影响（2026-12-08 查）

**不影响。** `RepackagerHelper`（255 行）是一台**降低**赃物热度的机器，不是加热度：

- 物品 id `repackager`，价值 300，耗电 4，占原版 `Items/items_tool2` 贴图；
- 过夜时对**四周相邻**的赃物按接触面数降低热度：`GetHeatReduction = 面数(1–4) × 每面(8 + 2×加热升级)`，
  基础 8/面（最多 32），满升级 16/面（最多 64）；
- 走的是新加的 `StolenHelper.ReduceHeat(item, amount)`，扣到 ≤0 就 `DisableTag("STOLEN_TAG")`；
- 它自己的 tooltip 是独立的 `RepackagerHelper.CreateTooltip`，**不经过**我们补丁的
  `StolenHelper.CreateStolenItemTooltip`。

三条对齐检查都过：

| 检查 | 结果 |
|---|---|
| `CreateStolenItemTooltip` 方法体 | 未变（第 8.3 节已验） |
| `StolenHelper.DEFAULT_HEAT_LOSS` | 两版都是 **18**，`UpdateStolenItem`（41 行）逐字未变 → 每晚衰减口径没变 |
| 任意热度值的换算 | `HeatMath.NightsLeft = ceil(heat / DEFAULT_HEAT_LOSS)`，本来就按任意整数算，不是查 25/50/75/100 四档表 |

所以「热度 92%」会正确显示成「剩余 6 晚」，repackager 把 100 降到 68 之后显示「剩余 4 晚」，都对。

**唯一的不一致在文案**：repackager 自己的 tooltip 还写着「每晚每面降低 8% 热度，单件最多 32%」
（`mech_repackager_tooltip_rate`），而玩家在别处看到的已经是「剩余 N 晚」。按 18 的衰减，
8 点热度约等于 0.44 晚，32 点约 1.8 晚——玩家没法把这两个数对上。
如果要补，就是在 `RepackagerHelper.CreateTooltip` 上再挂一个 Prefix，把那行改成「每晚每面减少约 0.4 晚，
单件最多约 1.8 晚」；不改也不影响功能，只是单位不统一。

### 8.6 实机三验证（2026-12-08 12:40 已完成）

| 验的什么 | 结果 |
|---|---|
| 补丁数 | **11 个模组与 0.46D 完全一致**：滤芯打印机 1、合法药品 0、净化无上限 1、拾荒手记 6、还原蕨 0、奢侈品 0、删除种类多样 2、试剂可售 3、咖啡工艺 5、小营养果 2、简单热度 1。`HarmonyException` / `Patching exception` 出现 **0 次** |
| 咖啡师专精 | 新游戏界面里在，图标正常（玩家实机确认） |
| 试剂计价 | 酸/碱装瓶后**没有**被打成「沟渠水 −90%」（玩家实机确认） |

补丁数基线存在 `baselines/game-open_beta-2026-12-08.json`，26 个模组里 `trust=Match`、`running=True`、`caps=none`。

顺带查清的两个「没加载」的第三方模组：`BackpackSlotMod` v1.8.1 和旧版 `ChemFinisherBatch` v1.3.0，
审计行都是 `running=False trust=NotChecked caps=declared none`。**不是被玩家关掉的，是被加载器拒载**——
`trust=NotChecked` 是因为它们根本没走到信任检查。原因是它们用到了 4.3 里那四种被拒的能力之一
（`threads` / `native` / `dynamic-code` / `reflection-external`），作者 11-08 宣布弃用、这个版本开始拒绝。

这条对我们很重要：**一个 78 个补丁的模组，因为踩了那四种能力之一就从玩家游戏里消失了**。
它不会弹窗、不会崩，只在「模组」列表里那一项变成「无法启用」，理由写的是
`ui_mods_enable_refused_capability`（"declares capabilities mods can no longer use… The mod author
needs to update it. Details are in the console (mod-scan)"）。日志里查不到具体的扫描明细，
那部分只在界面和控制台里。我们的 11 个目前 0 处踩线（见 4.3 的表），
但这条约束是「以后每写一行代码都要留意」的那种。

`Printer item registered: False` / `Seed registered: False` 这两行在 0.46D 的日志里**一模一样**，
是正常的「注册推迟到游戏加载后」，不是这次的回归。

### 8.7 结论：这次不用发版

11 个模组不用改一行代码。唯一建议的动作是把 manifest 的 `<GameVersions>` 补一条
`<Version>1.0.1.2</Version>`（保留 0.46D 那条），让新版界面显示成绿色而不是「pre-1.0, ignored」。
> ⚠️ 已废弃（2026-12-12）：这条建议的「保留旧条目」部分不再采用，现行约定见 §11。

这一步**可以等到下次有实质改动时一起做**——因为改 manifest 会变 `folderHash`，
玩家侧会弹一次「文件被改过，需要重新审核」，为了一行版本号让 11 个模组都弹一遍不值得。
如果要做，就 11 个一起改、一起传，一次弹完。


## 9. 附：这次更新里跟模组有关系的系统面

公告只讲了 Junker 和枪匠，实际改动比公告大。以下是**跟模组有交互**的部分（其余是纯内容，不影响我们）：

| 系统 | 新增/改动 | 跟谁有关 |
|---|---|---|
| 自定义难度 `CustomDifficulty` | 「House Rules」36 个滑块/开关（交易/租金/房产/声望/安检/辅助），可导出分享码（前缀 `PSD1`）；`DifficultyRules` 字段被大量读写 | 所有读价格/租金/声望的模组；`DifficultyRules` 是新的数值入口，以后改数值优先看它 |
| 物品类型 | 只新增 `SECURITY_SUPPLY` 一个类型串；`ARMOR`/`AMMUNITION`/`GUN_MOD` 在 0.46D 就存在 | GenerousBuyer 的「种类多样」规则、LuxuryNomoreInjector 的类型判定 |
| 新机器 | Ammo Reloading Press、Recycler（过夜拆成基础材料）、Deconstructor、Repackager、Gutterflow Press、Material Compactor 三件套、Hypertech Module Programmer | FilterPrinter / CoffeeCraft 的机器都长在 `MachineHelper` 上；`MachineProgressHelper` +129 行，节拍相关 |
| 废墟机器 `RuinedMachine*` | 小/中/大三档，布局从 `Resources/RuinedMachineLayouts/<尺寸>/<分区>/<id>.json` 读；拆解有「带电回路」 | ScavGame（都是拾荒题材，卖点不同但玩家会拿来比） |
| 结局 `GameEnding` | 可注册；`GameEnding.Register/RemoveMod` 是公开 API | 想做剧情类模组的可以用了 |
| 专精 `SpecialistHelper` | 11 个组（water/farmer/gunsmith/chemist/rancher/aquaculture/junker/marketplace/inspection/underground_exchange/winemaker），解锁 200%、鉴定加盟 300% | CoffeeCraft 的「咖啡师」起始专精走的是 `ModHelper.AddStartingScenario`，实测没受影响 |
| 模组 API | `ModHelper.GetGameVersion/IsGameVersionAtLeast/GameVersionMatches`、`ModWindowControl`（能拿窗口 client rect、判断是否被拖动）、`ModSoundSamples`、`ModMonitor` | 版本判断终于不用自己写；UI 模组可以做真窗口 |
| 化学 | `ChemicalHelper` +650 行；配方 7→8（`gun_powder`）；液体 +5 | Pharmacy / ChemResale 的化学面；1 月血型/除病会再改一次 |

**1 月的内容已经埋进来了**：`blood_bag`、`blue_blood_bag`、`ORGAN` 类型、`aug_id_guide`、
`StartingPerkContent` 里的 `card_brewer/card_chem/card_mining/card_pharma`。
也就是说 1 月那波不是从零开始，现在这批代码里已经有半成品——到时候改动会落在这些已经存在的类型上。

## 10. 1.0.1.4 本地端适配记录（2026-12-10）

**版况**：游戏从 1.0.1.2（open_beta）升到 **1.0.1.4**，`Assembly-CSharp.dll` 5,381,896 → 5,408,008 字节（**+26KB / +0.5%**），sha256 `852e61f3…`。这**不是** 12-11 的 Junker 大更新（那波会大得多），是 open_beta 之上的一个小补丁；§8 已逐字验过 1.0.1.2「11 个模组不用改一行代码」，所以 1.0.1.4 风险面很小。

**已做（本地端，未发工坊）**：
- 第 0 步：存档整份备份 → `backups/save-2026-12-10-pre-1014`（40MB，游戏已关）。
- 第 1 步：`tools/build_all.sh` 对 1.0.1.4 重编 → **14/14 PASS**，无任何 CS 断链。
- manifest：14 个模组的 `<GameVersions>` 各补一条 `<Version>1.0.1.4</Version>`，**旧条目（0.46D / 1.0.1.2）全保留**（§8.4 的前缀匹配，新旧都认）。
  > ⚠️ 已废弃（2026-12-12）：「旧条目全保留」不再采用，现行约定是整组只留最新版一条，见 §11。
- 部署：13 个走各自 `scripts/build.sh` + CoffeeCraft 走 `deploy-when-closed.sh --now`，全部 DLL/manifest/语言包/贴图进 `Mods/`；14 个目录逐个核对过 `1.0.1.4` 在 manifest、DLL 时间戳是新的。
- 信任：`tools/trust_local.py` 给 14 个模组重写 `SaveFile.es3` 的 ModTrust 记录（省掉游戏里逐个手动「审核并启用」）。**只在游戏关闭时跑过**。
- dist：13 个 `package.sh` 全 PASS；ScavGame 无 package.sh，手工刷新 `dist/ScavengerNotes/` 后用 `make_zip.sh` 重压 `ScavengerNotes-0.3.0.zip`。

**没做（留给 12-11 大更新一起）**：
- 第 2–5 步（反编译 diff、干净 profile 采补丁数、六个高风险模组语义核对、实机跑循环）——1.0.1.4 改动太小，且 §8 已在 1.0.1.2 上做过全量语义核对，这波不重复；**等 Junker 大更新到了按 §2 完整走一遍**。
- 工坊上传——manifest 变了会改 folderHash，玩家侧弹一次「需重新审核」；按 §8.7 **攒到大更新时 14 个一起传，一次弹完**，不为一个小补丁单独弹。

**待实机确认**：
- v0.1.6 已实机验证（12-10 17:20 场）：加载成功、拖拽装 6 元件逐个咔哒、面板开关四轮 off/on 都有日志、全程零异常。拖拽闸门（0.1.5 修的 postfix 参数名）确认生效。
- v0.1.7 已部署 + 信任记录已重写，**还没实机**：上料搬法从「只挑 `_mush` 液体」改成磨豆机 MoveTo 同款——按原料罐当前配比等比提取全部组份 250 ml（只挑前体 = 免费提纯，超模，用户 12-10 拍板）；触发条件不变（成品罐糊 < 250 ml 才补）。下次进游戏重点看：糊低于阈值时原料罐的**水/酒精也按比例跟着走**、成品罐液位/贴图正常。
- 已知小毛病（不紧急）：游戏内停用 AutoFilter 时 `StopAll threw:` 空消息异常（疑为 Unity 拆除时序，不影响功能），下次顺手把日志改成 `e.ToString()` 拿堆栈。

## 11. 版本清单约定：只留最新版（2026-12-12 起生效）

**决定**（用户拍板）：玩家看得见的地方只保留最新版本号；`<GameVersions>` 每次更新整组替换，旧条目不保留。

**为什么旧约定（追加旧条目保兼容）不成立**：
- 1.0.1.5 里 `GameVersions` **不参与加载拦截**：`ModLoader.cs:1186` 只解析入列，消费点仅
  `ModUIManager.cs:633 / 885-891`（模组详情面板把整串拼起来展示、按条目着色）和
  `ModSecurityDebug.cs:40`（控制台打印）。写旧条目并不「保旧版兼容」——加载路径根本不看这张清单（§0 的结论在 1.0.1.5 复核成立）。
- 旧条目唯一的实际效果是把游戏内面板那串撑长：`FormatGameVersions` 用双空格拼接全部条目并着色，
  版本越积越多，面板就排满红黄色的旧版本号；工坊描述的「游戏版本 …」行同理无上限增长，而描述有 8000 字节上限。
- 所以旧条目零功能价值、纯负视觉价值。

**约定（每次游戏更新照做）**：
1. 14 个 manifest 的 `<GameVersions>` 整组替换为单条 `<Version>新版本号</Version>`，旧条目全删。
2. `packaging/workshop_description.txt`（中英）与 `packaging/README.txt` 的「游戏版本」行只留最新版号。
3. 脚本里硬编码的版本校验同步改（当前仅 `JunkOrder/scripts/package.sh` 一处）。
4. 封面页脚版本号已改为运行时读 manifest 的 `<ModVersion>`（2026-12-12 改），不用手工同步。
5. 改完走完整流程：重部署 → 重写 trust 记录（只在游戏关闭时）→ 重打包 → 重传；manifest 变动会改 folderHash，
   玩家侧弹一次「需重新审核」，**14 个攒一起一次传完**（沿用 §8.7 的原则）。

**本次改动记录（2026-12-12）**：
- 14 个 manifest 收敛为单条 `<Version>1.0.1.5</Version>`；14 份描述 + 6 份打包 README 的版本行只留 1.0.1.5；
  JunkOrder package.sh:69 校验 1.0.1.2 → 1.0.1.5。
- 重部署 14/14（CoffeeCraft 走 deploy-when-closed）；trust 重写 14/14 + 独立复核 14/14 一致；
  重打包 14/14（13 个 package.sh + ScavGame 手工），zip 内层 manifest 逐个验过单版本；工坊重传 14/14 Success 零错误。
- 仓库提交 `e279eea`（走代理推送）。
- 与此约定冲突的旧说法（§2 第 6 步、§8.4 第 3 条、§8.7 建议动作、§10 manifest 条目）已就地标注废弃，历史正文不动。

**往后每波的代价**：新版本到了要改 14 个 manifest 的版本行 + 描述行——这正是用户要避免的
（文本无限增长）的反面：清单短了，代价只是每次更新多改一行版本号；「一个 DLL 兼容多版本」
的官方口子是 `ModHelper.GameVersionMatches`（§8.4 第 2 条），与 manifest 清单无关。
