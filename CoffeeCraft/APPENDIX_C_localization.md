<!-- doc: level=L3 code=C authority="全部玩家可见文案：中英对照、键名、机制与约束" -->
# 附录 C · 文案与本地化

> **L3 ·「多少 / 为什么」** — 这一份是**所有玩家可见文字**的唯一权威：键名、中英对照、长度上限、术语表。
> 数值看 [A](APPENDIX_A_balance.md)，界面控件看 [R](docs/implemented/SPEC_roaster.md) / [G](docs/implemented/SPEC_grinder.md) / [B](docs/implemented/SPEC_brewer.md) §7，素材看 [D](APPENDIX_D_art_audio.md)。

**状态：v7 · 已落盘（2026-11-29）**。`mod/Localization/{zh,en}.csv` 已生成（各 161 条），
由 `scripts/make_localization.py` 从本文件 §3 生成；**从此刻起 CSV 是权威**，本文件退化为
「为什么这么写 + 术语表 + 生成脚本的输入」。改文案改 CSV，改完跑 `scripts/check_strings.py`
（它会同时核对 CSV 与本文档、占位符、长度）。

---

## 0. 范围

| 覆盖 | 不覆盖 |
|---|---|
| 4 种液体、3 台机器、2 件物品的名字与描述 | 原版豆的名字（`coffee_bean` 不改名，只换贴图） |
| 三台机器的面板字段、按钮、状态与错误提示、**按钮悬停说明**、**确认弹窗** | 控制台日志（一律英文，玩家看不到） |
| 手册 9 页正文 | 音效、贴图、价格数字（价格由 A 算，不写死在文案里） |
| 机器上架（网络升级）的标题/副标题/描述 | 成就、Steam 页面文案（不在游戏里） |

---

## 1. 机制：文字是怎么进游戏的

### 1.1 两种文件

`mod/Localization/en.csv`、`mod/Localization/zh.csv`。加载器是 `ModLoader.LoadLocalization`：
按文件名当 locale 码（`Path.GetFileNameWithoutExtension`），逐行 `key,value`，`#` 开头是注释，
值可以用双引号包住（内部 `""` 转义），`\n` 转成换行（`ModLoader.ParseCsvValue`）。

### 1.2 读取

`ModHelper.GetLocalized(modId, key, args)`：当前 locale → 找不到退 `en` → 再找不到**返回键本身**（并在控制台警告一次）。
带 `args` 时走 `string.Format`。所以文案里可以用 `{0}` / `{0:0.00}`。

> 本模组 modId = `harness.coffee-craft`。建议照 Pharmacy 的做法包一层 `Text.cs`（`src/` 里加），
> 避免每个调用点都写长 modId。

### 1.3 五条落地路径（**谁能在切语言时立刻变**）

| 文字 | 取文字的时机 | 切语言后 |
|---|---|---|
| 面板字段 / 按钮 / 状态 / 错误提示 | 每次刷新时取 | **立刻变** |
| 机器上架标题/副标题/描述 | `ModHelper.AddNetworkUpgrade` 收的是 `Func<string>` 闭包 | **立刻变** |
| 手册（paper）正文 | 绘制时按 `element.loc` 解析（`PaperUI.ResolveText` → `ModHelper.GetLocalized`） | **立刻变** |
| 物品 `name` / `flavorText` / `shortDescription` | 造物品时取一次 | 要重进存档 |
| 液体 `displayName` | 注册液体时取一次 | 要重进游戏 |

**为什么后两条不能实时**：原版的 `Item` / `Mechanic` 表是烘焙进包的，模组加不进去
（`LocHelper.GetLocalizedItem` / `GetLocalizedMechanic` 只查游戏自己的表）。所以我们只能自己取快照，
写法照原版：`gameItem.name = Text.Get("item.cc_coffee.name")`。**这不是缺陷，是原版同款**。

---

## 2. 键名规范

- 前缀 `cc.`，全小写，点分，段与段之间不用空格/下划线。
- **最后一段固定**：`name` / `desc` / `flavor` / `label` / `value` / `hint`。
- 游戏内 id 直接进键：`cc_light` → `cc.liquid.cc_light.name`。
- 面板字段按机器分组：`cc.panel.roaster.<field>`；状态/错误按机器：`cc.status.roaster.<state>`。
- 手册：`cc.manual.<page>.<n>`（`page` = `roast` / `score` / `chain` / `about`）。

| 组 | 键形如 | 数量（本版） |
|---|---|---|
| 液体 | `cc.liquid.cc_light.name` | 四 |
| 机器 | `cc.machine.cc_roaster.name` / `.subtitle` / `.short` / `.desc` / `.flavor` | 三 × 五 |
| 物品 | `cc.item.cc_coffee.name` / `.desc` / `.flavor` | 二 × 三 |
| 面板字段 | `cc.panel.brewer.dose` … | 四十五 |
| 状态与错误 | `cc.status.brewer.no_bottle` … | 二十七 |
| 手册 | `cc.manual.process.1` … | 四十一 |
| 按钮说明 | `cc.tooltip.grinder.zero_dose` … | 九 |
| 弹窗 | `cc.dialog.dirty_water.body` / `.ok` | 二 |
| 上架（套装） | `cc.upgrade.kit.title` / `.subtitle` / `.desc` / `cc.upgrade.bought` | 三 + 一 |
| 调试机 | `cc.probe.name` … `cc.roaster.selftest` | 十九 |

---

## 3. 全量文案（v1 草稿）

> 中英都先给一版；**语气：统一书面语——陈述条件与结果，不用第二人称祈使句、不用口语词**（「掐点」「搞定」「别」）。面板求短，错误提示只陈述缺什么。
> 带 `{0}` 的是格式化位，数字格式见 §4.2。

### 3.1 液体（4）

| 键 | zh | en |
|---|---|---|
| `cc.liquid.cc_light.name` | 浅烘咖啡糊 | Light Roast Coffee Mush |
| `cc.liquid.cc_medium.name` | 中烘咖啡糊 | Medium Roast Coffee Mush |
| `cc.liquid.cc_dark.name` | 深烘咖啡糊 | Dark Roast Coffee Mush |
| `cc.liquid.cc_burnt.name` | 焦咖啡糊 | Burnt Coffee Mush |

- 瓶子提示里会拼成「浅烘咖啡糊 · 18.50 ml」，所以**名字本身不要带括号或单位**。
- **英文用 `Mush`，与原版 `liquid_coffee_bean_mush` = `Coffee Bean Mush` 同族**（`Dream Cap Mush` / `Nightmare Cap Mush` 同理）：
  同一种物质分成 `Mash` / `Mush` 两个词，玩家会以为是两样东西；而 `mash` 在英文里是啤酒/威士忌的糖化醪，
  咖啡行业不用这个词（咖啡说 `grounds` 或 `slurry`）。四个名字都带 `Coffee`，因为化学扫描仪那张全液体表里
  它们会和 `Coffee Bean Mush`、`Dream Cap Mush` 排在一起，省掉 `Coffee` 就分不清是咖啡还是蘑菇。
- 全称（手册/首次出现）可以用 `cc.liquid.*.full`：浅烘咖啡糊（一爆末）／Light roast coffee mush (end of first crack)——**暂不启用**，留给手册那一页。

### 3.2 机器（3）

| 键 | zh | en |
|---|---|---|
| `cc.machine.cc_roaster.name` | 咖啡烘焙机 | Coffee Roaster |
| `cc.machine.cc_roaster.subtitle` | 咖啡工艺 · 第一台 | Coffee Craft · I |
| `cc.machine.cc_roaster.short` | 按时间轴烘焙咖啡糊，成品档位由结束时刻决定。 | Roasts coffee mush on a timeline; the roast level follows the moment you stop. |
| `cc.machine.cc_roaster.desc` | 按时间轴将咖啡糊烘焙至目标档位；依据指示灯与爆裂声判断结束时刻。 | Roasts coffee mush to the selected roast level. The indicator lights and the cracks show when to stop. |
| `cc.machine.cc_roaster.flavor` | 一台大幅度增加了功率的电热半热风咖啡烘焙机，面板上装着四盏指示灯。 | An electric semi-hot-air coffee roaster with its power substantially raised. Four indicator lights on the panel. |
| `cc.machine.cc_grinder.name` | 咖啡研磨机 | Coffee Grinder |
| `cc.machine.cc_grinder.subtitle` | 咖啡工艺 · 第二台 | Coffee Craft · II |
| `cc.machine.cc_grinder.short` | 按研磨度与剂量搬运糊料，并把参数写入标签。 | Moves coffee mush at the selected grind and dose, and tags the bottle. |
| `cc.machine.cc_grinder.desc` | 设定研磨度与剂量；两项参数共同决定成品的品质与售价。 | Sets the grind and the dose. Together they decide the cup's quality and price. |
| `cc.machine.cc_grinder.flavor` | 一台改装过的单次研磨磨豆机，刀盘被换成了高碳中铬型冷作模具钢 Cr8Mo2SiV，电渣重熔工艺。 | A modified single-dose grinder. The burrs were swapped for Cr8Mo2SiV — a high-carbon, medium-chromium cold-work die steel made by electroslag remelting. |
| `cc.machine.cc_brewer.name` | 咖啡机 | Espresso Machine |
| `cc.machine.cc_brewer.subtitle` | 咖啡工艺 · 第三台 | Coffee Craft · III |
| `cc.machine.cc_brewer.short` | 按剂量取料、按水量萃取，压出一件成品。 | Draws coffee by dose, brews with water, presses out one cup. |
| `cc.machine.cc_brewer.desc` | 配水萃取，压制为可出售或饮用的咖啡成品。 | Brews with water and presses the coffee into a cup that can be sold or drunk. |
| `cc.machine.cc_brewer.flavor` | 崭新出厂的半自动意式咖啡机。水路采用全锅炉设计，适应无重力以及低气压环境，广受各地用户好评。 | A brand-new semi-automatic espresso machine. Its full-boiler water circuit is built for zero-gravity and low-pressure environments, and it is well regarded wherever it ships. |

- `en` 里机器名首字母大写、**不写「Machine」**——唯一例外是第三台 `Espresso Machine`：
  `semi-automatic espresso machine` 是意式机的固定叫法，省掉 `Machine` 只剩 `Espresso`（那是饮品）；
  而叫 `Coffee Brewer` 又和 `flavor` 自相矛盾（`brewer` 指美式滴滤/批量机）。`subtitle` 是上架列表里那行小字。
- **第三台曾经叫 `Coffee Brewer`，已改 `Espresso Machine`**（K-88）：英文里 `brewer` 指美式滴滤/批量机，
  而 `flavor` 写的是 `semi-automatic espresso machine`，名与文互相打脸。改名连带
  `cc.machine.cc_brewer.name` / `cc.manual.process.8` / `cc.manual.about.3` / `cc.upgrade.kit.desc` 四处。
  中文不动（「咖啡机」）。
- 机器物品的工具提示会依次显示 **名字 → `short`（白字一行）→ `flavor`（灰斜体）**（`GameItemElement` 的渲染顺序）；
  `desc` 只在上架面板里出现，两者不要写成同一句。
- 三台的 `desc` 都要能在**两行内**读完（上架面板宽度见 §4.1）。

### 3.3 物品（2 + 原版豆）

| 键 | zh | en |
|---|---|---|
| `cc.item.cc_coffee.name` | 咖啡 | Brewed Coffee |
| `cc.item.cc_coffee.desc` | 一杯已完成的咖啡。品质与售价记录在物品上。 | A finished cup of coffee. Its quality and price are recorded on the item. |
| `cc.item.cc_coffee.flavor` | 太空环境标准液体包装的一份咖啡。在任何环境下都可以轻松饮用。 | One serving of coffee in standard space-grade liquid packaging. Easy to drink in any environment. |
| `cc.item.cc_book.name` | 咖啡工艺手册 | Coffee Craft Manual |
| `cc.item.cc_book.desc` | 一本实用手册，收录了咖啡制作的基础知识。双击阅读。 | A practical manual covering the basics of coffee making. Double-click to read. |

- 原版豆 `coffee_bean`：**名字、描述一律不改**（只换贴图）。
- 成品的 `name` 不带品质；品质见标签与估价。名字越短，列表越整齐。
- **手册物品由 `mod/Books/cc_manual.json` 的 `item` 块创建**（`PaperBookRegistry.CreateItem`）：
  它只读 `nameLoc` / `descriptionLoc`（→ `name` 与 `shortDescription`），**没有 flavorText 通道**
  （`PaperItemData` 只有 `name` / `description`，原版 `ChemistryGuide()` 同样只设这两个）。
  所以原本分开写的 flavor 已并入 desc（2026-11-30），不再保留单独的风味键。

### 3.4 面板字段（45）

**烘焙机（12）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.roaster.bottle` | 原料瓶 | Input |
| `cc.panel.roaster.heat` | 火力 | Heat |
| `cc.panel.roaster.heat_value` | {0} 档 · {1} | Level {0} · {1} |
| `cc.panel.roaster.heat_cap` | 上限 {0} 档 | Max {0} levels |
| `cc.panel.roaster.progress` | 进度 | Progress |
| `cc.name.pulp` | {0} · 研磨 {1} | {0} · Grind {1} |
| `cc.panel.progress_label` | {0} / {1} s | {0} / {1} s |
| `cc.panel.roaster.remain` | 剩余 | Left |
| `cc.panel.roaster.phase_dehydrate` | 脱水 | Drying |
| `cc.panel.roaster.phase_crack1` | 一爆 | First crack |
| `cc.panel.roaster.phase_crack1_late` | 一爆尾声 | First crack, tailing |
| `cc.panel.roaster.phase_crack2` | 二爆 | Second crack |
| `cc.panel.roaster.phase_burnt` | 烘焦 | Burnt |
| `cc.panel.roaster.start` | 开始 | Start |
| `cc.panel.roaster.stop` | 结束 | Stop |

**研磨机（12）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.grinder.source` | 原料瓶 | Input |
| `cc.panel.grinder.target` | 成品瓶 | Output |
| `cc.panel.grinder.grind` | 研磨度 | Grind |
| `cc.panel.grinder.grind_value` | {0} · {1} | {0} · {1} |
| `cc.panel.grinder.grind_1` … `_10` | 粉末级 / 面粉级 / 极细 / 很细 / 细 / 中细 / 中 / 中粗 / 粗 / 极粗 | Powder / Superfine / Extra fine / Very fine / Fine / Medium fine / Medium / Medium coarse / Coarse / Extra coarse |
| `cc.panel.grinder.dose` | 剂量 | Dose |
| `cc.panel.grinder.dose_value` | {0} s → {1} ml（含料 {2} ml） | {0} s → {1} ml ({2} ml coffee) |
| `cc.panel.grinder.conc` | 料占比 | Coffee share |
| `cc.panel.grinder.conc_value` | {0} % | {0}% |
| `cc.panel.grinder.left` | 余量 | Left |
| `cc.panel.grinder.room` | 可装 | Room |
| `cc.panel.grinder.progress` | 进度 | Progress |
| `cc.panel.grinder.grind_btn` | 研磨 | Grind |
| `cc.panel.grinder.stop_btn` | 停止 | Stop |
| `cc.panel.grinder.continuous` | 连续研磨 | Continuous |

**咖啡机（18）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.brewer.pulp` | 料 | Mush |
| `cc.panel.brewer.pulp_value` | {0} · {1} | {0} · {1} |
| `cc.panel.brewer.left` | 余量 | Left |
| `cc.panel.brewer.share` | 料占比 | Coffee share |
| `cc.panel.brewer.draw` | 取料 | Draw |
| `cc.panel.brewer.dose` | 剂量 | Dose |
| `cc.panel.brewer.dose_value` | {0} ml · {1} | {0} ml · {1} |
| `cc.panel.brewer.one` | 一份 | One dose |
| `cc.panel.brewer.all` | 整瓶 | Whole bottle |
| `cc.panel.brewer.cup` | 成品 | Cup |
| `cc.panel.brewer.water` | 水质 | Water purity |
| `cc.panel.brewer.water_amount` | 水量 | Water amount |
| `cc.panel.brewer.extract` | 萃出 | Extracted |
| `cc.panel.brewer.conc` | 浓度 | Strength |
| `cc.panel.brewer.estimate` | 预估 | Estimate |
| `cc.panel.brewer.batch` | 批次 | Batch |
| `cc.panel.brewer.continuous` | 连续萃取 | Continuous |
| `cc.panel.brewer.brew` | 萃取 | Brew |

**模块（三台共用，2）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.module` | 化学模块 | Chem Module |
| `cc.panel.modules` | 化学模块 {0} / {1} | Chem Modules {0} / {1} |

- 化学模块仓那块面板的标题用 `cc.panel.module`（和原版机器一样，标签是「化学模块」而不是「模块」——这台机器只收这一种）。
- 计数行 `cc.panel.modules` 三台共用，`{1}` 恒为 `ModuleSlots`（A§7.4），所以换仓位不用改文案。

### 3.5 状态与错误（27）

**烘焙机（6）**

| 键 | zh | en |
|---|---|---|
| `cc.status.roaster.no_pulp` | 原料瓶内无可用料 | No usable coffee in the bottle |
| `cc.status.roaster.no_power` | 电量不足（需要 {0}） | Not enough power (needs {0}) |
| `cc.status.roaster.running` | 烘焙中 | Roasting |
| `cc.status.roaster.done` | 完成：{0} | Done: {0} |
| `cc.status.roaster.done_same` | 没有变化：还是{0} | Unchanged: still {0} |
| `cc.status.roaster.already_burnt` | 已焦，再烘也不会变 | Already burnt; roasting will not change it |

**研磨机（11）**

| 键 | zh | en |
|---|---|---|
| `cc.status.grinder.no_slot` | 槽内没有可研磨的料 | Nothing to grind |
| `cc.status.grinder.empty_bottle` | 瓶内无液体 | The bottle is empty |
| `cc.status.grinder.not_pulp` | 瓶内无咖啡糊 | That is not coffee |
| `cc.status.grinder.mixed` | 瓶内混了两种烘焙度 | Two roast levels in one bottle |
| `cc.status.grinder.full` | 右槽的瓶子已经装满了 | The right bottle is full |
| `cc.status.grinder.no_power` | 电量不足（需要 {0}） | Not enough power (needs {0}) |
| `cc.status.grinder.zero_dose` | 剂量为 0 | Dose is zero |
| `cc.status.grinder.short` | 仅可搬出 {0} ml | Only {0} ml can be moved |
| `cc.status.grinder.remain` | 剩余 {0} s | {0} s left |
| `cc.status.grinder.moved` | 已搬 {0} ml · 含料 {1} ml | Moved {0} ml · {1} ml coffee |
| `cc.status.grinder.done` | 已出 {0} ml · 研磨度 {1} | {0} ml out · grind {1} |

**咖啡机（12）**

| 键 | zh | en |
|---|---|---|
| `cc.status.brewer.no_bottle` | 原料瓶为空 | No input bottle |
| `cc.status.brewer.not_pulp` | 瓶内不是咖啡糊 | That is not coffee |
| `cc.status.brewer.too_little` | 料不足一杯（至少 {0} ml） | Not enough coffee for a cup (needs {0} ml) |
| `cc.status.brewer.half` | 仅 {0} ml，本杯为半份 | Only {0} ml — half a dose |
| `cc.status.brewer.no_water` | 水箱为空 | No water |
| `cc.status.brewer.not_water` | 水箱内须为水 | The water slot needs water |
| `cc.status.brewer.water_short` | 水仅余 {0} ml，本杯需 {1} ml | Only {0} ml of water left; this cup needs {1} ml |
| `cc.status.brewer.water_thin` | 水量仅够萃出 {0} | Water only extracts {0} |
| `cc.status.brewer.dirty` | 水质过低（{0} %） | Water purity too low ({0}%) |
| `cc.status.brewer.batch` | 第 {0} 杯 / 共 {1} 杯 · 余 {2} 杯 | Cup {0} of {1} · {2} more |
| `cc.status.brewer.done` | 完成：{0} 分 · 价值 {1} | Done: {0} points · worth {1} |

> 干烧不另设文案：沿用上面的「缺什么」提示（B§3.4），机器照常运转并报告一条原因。

### 3.6 手册（四页，十八条）

<!-- example-of: A§3 -->

> 手册里的时间与分数是 A 的照抄示例；改数值只改 A，这里跟着改。

**第 1 页 · 封面**

| 键 | zh | en |
|---|---|---|
| `cc.manual.about.1` | 咖啡工艺 | Coffee Craft |
| `cc.manual.about.2` | 从一粒生豆到一杯咖啡，要经过烘焙、研磨、萃取三道工序。 | Roasting, grinding and brewing: three processes between a bean and a cup. |
| `cc.manual.about.3` | 先将咖啡豆用搅拌机打成糊，再依次经过三台机器处理，最后由咖啡机萃取入杯。 | Beans are blended into coffee mush; the three machines run in order, and the espresso machine extracts a cup. |

**第 2 页 · 操作流程：烘焙**

| 键 | zh | en |
|---|---|---|
| `cc.manual.process.1` | 烘焙机 · 决定咖啡的烘焙度 | Roaster · sets the roast level |
| `cc.manual.process.2` | 装能量电池，把装有咖啡豆糊的瓶子放进原料瓶槽。 | Energy cell in, load the bottle of coffee mush. |
| `cc.manual.process.3` | 调整火力后按「开始」按钮；火力档位越高，烘焙全程越短。 | Set the heat, press Start; a higher level shortens the roast. |
| `cc.manual.process.4` | 灯按阶段变色；要哪种烘焙度，就在哪一段按「结束」按钮。 | The lights mark each stage; press Stop at the roast you want. |

**第 3 页 · 操作流程：研磨**

| 键 | zh | en |
|---|---|---|
| `cc.manual.process.5` | 研磨机 · 决定咖啡的研磨度 | Grinder · sets the grind size |
| `cc.manual.process.6` | 装能量电池，原料槽放装有烘焙过的咖啡豆的瓶子、成品槽放空瓶。 | Energy cell in; roasted coffee in the input slot, an empty bottle at the output. |
| `cc.manual.process.7` | 调整研磨度和剂量到你想要的之后按「研磨」按钮；成品瓶会由机器写明烘焙度与研磨度。 | Set grind and dose, press Grind; the machine labels the bottle with both. |

**第 4 页 · 操作流程：萃取**

| 键 | zh | en |
|---|---|---|
| `cc.manual.process.8` | 咖啡机 · 决定咖啡的杯量 | Espresso machine · sets the cup size |
| `cc.manual.process.9a` | 装能量电池，原料槽放装有烘焙过并且研磨过的咖啡豆的瓶子、水箱放入装着不低于 80 % 纯度水的瓶子，水的纯度低于 80 % 咖啡机无法工作。 | Energy cell in; ground coffee in the input slot, water of at least 80% purity in the tank. Below 80% the machine will not run. |
| `cc.manual.process.9b` | 1 个化学模块解锁水量调整功能，2 个解锁连续萃取功能。 | 1 chem module unlocks the water setting, 2 unlock continuous brewing. |
| `cc.manual.process.10` | 调整剂量与水量到你想要的之后按「萃取」按钮，成品进入输出槽位。 | Set dose and water, press Brew; the cup drops into the output slot. |

**第 5 页 · 烘焙时间轴**

| 键 | zh | en |
|---|---|---|
| `cc.manual.roast.1` | 烘焙时间轴（1 档火力） | Roast timeline (heat level 1) |
| `cc.manual.roast.2` | 脱水：0–10 s，绿灯；此段结束不改变烘焙度。 | Drying: 0–10 s, green light. Ending here leaves the roast unchanged. |
| `cc.manual.roast.3` | 一爆：10–20 s，黄灯，爆裂声越来越密；此时结束为浅烘焙咖啡豆。 | First crack: 10–20 s, yellow light, cracks quicken. Ending here gives a light roast. |
| `cc.manual.roast.4` | 一爆末：20–30 s，橙灯；此时结束为中烘焙咖啡豆。 | End of first crack: 20–30 s, orange light. A medium roast. |
| `cc.manual.roast.5` | 二爆：30–40 s，红灯，发出的爆裂声比一爆更闷；此时结束为深烘焙咖啡豆。 | Second crack: 30–40 s, red light, the cracks fainter than the first. A dark roast. |
| `cc.manual.roast.6` | 超过 40 s 判定为焦咖啡豆；红灯闪烁，烘焙机自动结束烘焙。 | Past 40 s the batch is burnt: the light flashes red and the roaster stops. |

**第 6 页 · 一杯的价值**

| 键 | zh | en |
|---|---|---|
| `cc.manual.score.1` | 一杯的价值取决于三项指标 | A cup's value rests on three factors |
| `cc.manual.score.2` | 研磨度：越接近该档最佳值，得分越高。 | Grind: the closer to the mark for that roast, the higher the score. |
| `cc.manual.score.3` | 剂量：取料量越接近标准值，得分越高；偏差 2 ml 就会显著扣分。 | Dose: the closer to the standard dose, the higher the score; 2 ml off costs dearly. |
| `cc.manual.score.4` | 水质：高于 96 % 逐级加分；低于 96 % 逐级扣分。 | Water: above 96% adds points; below 96% takes them away. |

**第 7 页 · 成品分级**

| 键 | zh | en |
|---|---|---|
| `cc.manual.grade.1` | 成品分级 | Cup Grades |
| `cc.manual.grade.2` | Q 满分 100，越高越值钱；送到对的区还能多卖 30 %。 | Q runs 0–100; higher pays more, and the right Level adds 30%. |
| `cc.manual.grade.3` | 精品级 · Q 95–100 · 211–222 cr | Exceptional · Q 95–100 · 211–222 cr |
| `cc.manual.grade.4` | 上品级 · Q 85–94 · 189–209 cr | Premium · Q 85–94 · 189–209 cr |
| `cc.manual.grade.5` | 良品级 · Q 75–84 · 166–186 cr | Good · Q 75–84 · 166–186 cr |
| `cc.manual.grade.6` | 合格级 · Q 60–74 · 133–164 cr | Fair · Q 60–74 · 133–164 cr |
| `cc.manual.grade.7` | 次品级 · Q 40–59 · 89–131 cr | Poor · Q 40–59 · 89–131 cr |
| `cc.manual.grade.8` | 废品级 · Q 0–39 · 0–87 cr | Ruined · Q 0–39 · 0–87 cr |

> 六档区间由 A§5 的价格公式推出，**按标准杯折算**（萃出 18.5 ml → `2.22 × Q`），首尾相接、无空隙。
> 改 `PricePerPulpMl` 时这张表要跟着重算；**同样分数的杯，浆少的卖得少**（价格按萃出量算，K-105），
> 所以这张表读作「标准杯的参考价」，不是「拿到 Q 就值这么多」。

**第 8 页 · 区域**

| 键 | zh | en |
|---|---|---|
| `cc.manual.grade.9` | 区域差异 | Where Cups Sell Best |
| `cc.manual.grade.10` | 浅烘送上层区 +30 %；送到下层 −30 %。 | Light roast: Upper Levels +30%, Lower Levels −30%. |
| `cc.manual.grade.11` | 深烘送下层区 +30 %；送到上层 −30 %。 | Dark roast: Lower Levels +30%, Upper Levels −30%. |
| `cc.manual.grade.12` | 中烘两区都不加不减；焦糊送哪都是 −50 %。 | Medium is neutral either way; burnt is −50% anywhere. |
| `cc.manual.score.5` | 上层区偏好浅烘，下层区偏好深烘；中烘在两区均无增减。 | The Upper Levels pay more for light roasts, the Lower Levels for dark; medium is neutral in both. |

> 区域加成叠在原版的零售加价 / 小费之上（E§9 的 `OnAddedToWeightedArea`），所以面板上会多出「地区口味」一行。

**第 9 页 · 注意事项**

| 键 | zh | en |
|---|---|---|
| `cc.manual.chain.1` | 三项注意 | Three notes |
| `cc.manual.chain.2` | 搅拌阶段不加水；水在萃取阶段加入。 | Water is added at the brewing stage, not while blending. |
| `cc.manual.chain.3` | 研磨后的咖啡粉倒入其他容器会清除研磨状态，恢复为未研磨。 | Pouring ground coffee into another container resets it to unground. |
| `cc.manual.chain.4` | 焦咖啡粉研磨不会加分但是仍可萃取，只是赚得不多，不建议丢弃。 | Grinding burnt coffee earns no bonus, but it still brews; it just does not earn much, so do not discard it. |

### 3.7 上架（网络升级）

**一个套装项**，不是三个：`harness.coffee_craft.kit`，700 cr，无前置，一次给三台机器 + 手册
（三台全部打「破旧」特性，价值 −75 %）。

| 键 | zh | en |
|---|---|---|
| `cc.upgrade.kit.title` | 咖啡工艺套件 | Coffee Craft Kit |
| `cc.upgrade.kit.subtitle` | 咖啡设备 | Coffee Equipment |
| `cc.upgrade.kit.desc` | 王尔德会替你盘下一家倒闭咖啡馆的整套设备，直接送到店里：烘焙机、研磨机、咖啡机各一台，外加一本工艺手册。机器都是旧货，成色不佳，但运转正常。 | Wilde buys out a closed cafe and has the setup delivered: a roaster, a grinder, an espresso machine and a process manual. All second-hand, but they still turn. |
| `cc.upgrade.bought` | 已解锁 | Unlocked |

- `cc.upgrade.bought` 走 `AddNetworkUpgrade` 的 `alreadyBought`。
- **不传 `tab`**，项落进原版「基础」页——和滤芯打印机、还原蕨一致。为一个模组单开页签，
  玩家要多点一次才找得到，而且页签名还得额外注册一条文案。所以这一组没有页签文案键。
- 价格见 A§7.4：一个套装项买下三台 + 手册，三台全部打「破旧」特性（价值 −75 %），
  所以标价是原三台报价合计的四分之一。
- **`subtitle` 不是「小标签」，它是上架网格的**分组标题**：`NetworkUpgradeLayout.Build` 用 `tab + "\n" + subtitle` 当分组键，所以这一个字符串同时出现在两处——面板标题下面那行小字，和网格里那一组的抬头。原版这一栏是「恩惠 / 引荐 / 许可 / 供货商」这类**关系类型**（你靠什么门路拿到的），我们写「咖啡设备」是**类别**：模组只有这一个套装项，按类别写更好找，「旧货」那层意思留在 `desc` 里。改它等于改分组抬头，只影响显示，不影响存档。
- 升级 id 不能叫 `BREWER`：原版 `NetworkUpgrade.BREWER` 是「红魔鬼酿酒厂（啤酒供应）」。
- 上架面板那一列**不放数值**（价格由 A 算），只放名字与说明。

### 3.8 按钮说明（悬停，9）

条件不满足时按钮锁定，鼠标悬停显示原因（`MachineryButton.SetDescription`）。**一句话，只说缺什么。**

| 键 | zh | en |
|---|---|---|
| `cc.tooltip.roaster.no_pulp` | 原料瓶内没有可烘焙的料 | No coffee to roast |
| `cc.tooltip.roaster.no_power` | 电量不足（需要 {0}） | Not enough power (needs {0}) |
| `cc.tooltip.grinder.no_power` | 电量不足（需要 {0}） | Not enough power (needs {0}) |
| `cc.tooltip.grinder.zero_dose` | 剂量为 0，请先设定时间 | Dose is zero; set a duration first |
| `cc.tooltip.grinder.need_module` | 需要 {0} 个化学模块 | Needs {0} Chem Modules |
| `cc.tooltip.brewer.not_pulp` | 原料瓶内不是咖啡糊 | The input slot does not hold coffee |
| `cc.tooltip.brewer.not_water` | 水箱内须为水 | The water slot needs water |
| `cc.tooltip.brewer.no_power` | 电量不足（需要 {0}） | Not enough power (needs {0}) |
| `cc.tooltip.need_module` | 需要 {0} 个化学模块 | Requires {0} Chem Modules |

### 3.9 机器能力行（物品悬停，红字，3）

照原版加热板的「最高温度 / 加热速度」：**Early 悬停钩子**把这两三行插在售价之后、风味之前，
一律 `LightRed`（E§8.3）。数字随模块数变。

| 键 | zh | en |
|---|---|---|
| `cc.tooltip.machine.power_roast` | 耗电 {0} / 炉 | Uses {0} power per batch |
| `cc.tooltip.machine.power_grind` | 耗电 {0} / 次 | Uses {0} power per run |
| `cc.tooltip.machine.grind_max` | 单次最多 {0} ml | Up to {0} ml per run |

- `cc.tooltip.need_module` 三台共用一个键，`{0}` 是门槛（研磨机 1、咖啡机水量 1、咖啡机连续 2，见 A§2.3）。
  挂在被禁用的那个控件上：`MachineryButton.SetDescription` 或 `MachinerySlider.description`。

> 料不对（空瓶、混液、浆太少）**不锁按钮**，让它干烧并走 §3.5 的状态提示——这是 B§3.4 / G§7.3 的分界线：
> 料的问题让它响，机器没准备好才锁。

### 3.9 弹窗（2）

水质低于准入线时，放水那一刻弹一次（`GenericConfirmationUIManager.OpenPanelSingleButton`，只有正文与按钮，没有标题）。

| 键 | zh | en |
|---|---|---|
| `cc.dialog.dirty_water.body` | 水质 {0} %，低于 80 %，本机不予开工。换一瓶水后再试。 | Water purity is {0}%, below 80%. The machine will not run. Replace the water and try again. |
| `cc.dialog.dirty_water.ok` | 知道了 | Understood |

### 3.10 不进 UI 的内部标签

下面四个键是**逻辑标记**，不要接进任何显示：物品工具提示不渲染任意标签（`GameItemElement` 只认它自己那几个），
所以它们不会漏到玩家眼前；但如果哪天为了显示品质而自己拼字符串，记住**品质走估价**，不要印 `CC_QUALITY`。

| 键 | 用途 |
|---|---|
| `CC_GRIND` | 研磨度 |
| `CC_AUTO_NAME` | 自动名称标记（内部） |
| `CC_QUALITY` | 评分（0–100） |
| `CC_ROAST` | 烘焙档（区域加价用） |

### 3.11 调试机（19）

技术验证机 `cc_probe` 的文字在附录 F §1 最后一条才有存在感：它只在调试菜单里生成，
不上架、不进配方，但它是玩家真能看见的一台机器（地上摆着、工具提示能看、面板能开），所以照样要走 CSV。

| 键 | zh | en |
|---|---|---|
| `cc.probe.name` | 技术验证机 | Test Bench |
| `cc.probe.desc` | 调试用：两只容器槽，把左瓶的液体搬进右瓶。不参与玩法。 | Debug only: two container slots; moves liquid from the left bottle into the right one. Not part of the game. |
| `cc.probe.flavor` | 一块拆掉外壳的电路板，只用来确认这套机器结构真的能跑。 | A bare circuit board with the shell removed. It exists only to confirm that this machine structure really runs. |
| `cc.probe.selftest` | 自检：技术验证机 | Self-test: test bench |
| `cc.roaster.selftest` | 自检：烘焙机 | Self-test: roaster |
| `cc.grinder.selftest` | 自检：研磨机 | Self-test: grinder |
| `cc.panel.probe.left` | 左槽 | Left |
| `cc.panel.probe.right` | 右槽 | Right |
| `cc.panel.probe.control` | 控制 | Control |
| `cc.panel.probe.status` | 状态 | Status |
| `cc.panel.probe.progress` | 进度 | Progress |
| `cc.panel.probe.transfer` | 转移 | Transfer |
| `cc.panel.probe.volumes` | 左 {0} ml · 右 {1} ml | Left {0} ml · Right {1} ml |
| `cc.status.probe.idle` | 待机 | Idle |
| `cc.status.probe.running` | 转移中 | Moving |
| `cc.status.probe.done` | 已转移 {0} ml | Moved {0} ml |
| `cc.status.probe.empty` | 左槽没有可转移的液体 | Nothing to move on the left |
| `cc.status.probe.no_bottle` | 两侧各需要一只瓶子 | Both slots need a bottle |
| `cc.status.probe.blocked` | 右槽装不下 | The right slot has no room |
| `cc.status.probe.no_power` | 电量不足（需要 {0}） | Not enough power (needs {0}) |

- 状态行只有一条，优先级：**动作结果 > 当前卡点 > 待机**（`ProbeMachine` 里那个 `message` 字段）。
  所以「已转移 12.3 ml」不会被随后的槽位刷新顶掉，直到玩家换了瓶子。
- 移走调试机时把这 17 条连同 CSV 一起删，`check_strings.py` 会同时报出来，不会漏。

## 4. 长度与排版

### 4.1 上限（面板一行放得下，**待实测校准**）

| 位置 | 中文上限 | 英文上限 | 超了怎么办 |
|---|---|---|---|
| 按钮 | 6 字 | 12 字符 | 换词（「连续研磨」→ 5 字；en 用 `Continuous`） |
| 状态行 | 28 字 | 56 字符 | 拆两句或只报最要紧的那半句 |
| 读数行（`Status` 的右侧） | 二十二字 | 44 字符 | 减小数位（§4.2） |
| 机器 `desc`（上架面板） | 34 字/行 × 2 行 | 68 字符/行 × 2 行 | 删从句 |
| 手册正文一行 | 33 字（7.5 单位/字） | 60 字符 | 拆成两条键 |
| 按钮悬停说明 | 20 字 | 40 字符 | 只留缺的那一项 |
| 弹窗正文 | 60 字/行 × 2 行 | 60 字符/行 × 2 行 | 正文只说原因与做法 |

### 4.2 数字

- 体积一律 `{0:0.00} ml`（两位小数，`18.50 ml`）；百分比 `{0:0.##} %` 中文、`{0:0.##}%` 英文
  （`98.4 %` / `98.4%`，整数不带小数）；分数 `{0:0.#}`（`88` / `88.5`）；金额 `{0}`：只印数字，不加千分位（和原版一致）。
- **数字与单位之间留一个空格**（`18.50 ml`、`12 s`；中文的 `98.4 %` 也留）。
- **百分号是例外：英文紧贴数字**（`80%`、`−30%`）——原版 63 处百分比无一带空格，`Max Purity: {0}%` 即是；
  跟着原版走才不像机翻。中文照旧留空格。
- 时间用秒，2 位小数只在进度行（如 `12.34 s`），其余用 1 位。
- 英文里不要 `mls`，就是 `ml`；不要 `degrees`。

### 4.3 引号与破折号

- 中文用「」，英文用 `"`（正文）/ `'`（嵌套）；破折号中文 `——`、英文 `—`。
- 原版有 `LocHelper.WrapInLocalizedQuotes`，只对西语/俄语/波兰语等加 `«»`——我们**不调它**，
  文案里自己写引号，省得各语言符号不一致。

---

## 5. CSV 写法与陷阱

| 规则 | 说明 |
|---|---|
| 分隔符 | **第一个逗号**分成键和值；所以值里有逗号必须整段加引号 |
| 引号 | 值以 `"` 开头且以 `"` 结尾才剥；内部 `""` → `"` |
| 换行 | 值里写 `\n`，加载器会替换成真换行；**不要**在 CSV 里真断行 |
| 注释 | 行首 `#`（允许前导空格） |
| 编码 | UTF-8；**不要 BOM**（键会带 `\ufeff` 匹配不上） |
| 键重复 | 后一行覆盖前一行（静默）；合并时要保证唯一 |
| 缺 `zh` 条目 | 回退到 `en`，**不会报错**——所以中文缺了只会「变英文」，最难发现 |
| 空值 | `key,` 是合法空串，界面上就是一格空白；不要用空串占位 |

---

## 6. 术语表（先定死，否则全文会漂）

| 概念 | zh | en | 不要用 |
|---|---|---|---|
| 糊（本模组的物质） | 咖啡糊（浅烘/中烘/深烘/焦） | **mush**（`Coffee Bean Mush` 同族） | ~~pulp~~（咖啡行业特指果肉）、~~mash~~（那是啤酒的糖化醪）、paste、slurry |
| 烘焙度 | 烘焙度（浅/中/深/焦） | roast level / light·medium·dark·burnt | 档位（那是火力） |
| 火力档 | 火力 · N 档 | heat · level N | 温度、火候 |
| 研磨度 | 研磨度 · N | grind · N | 细度、目数 |
| 剂量 | 剂量（ml 料） | dose | 用量、克数 |
| 料占比 | 料占比 | coffee share | ~~pulp share~~、浓度、占比 |
| 浓度（一杯的） | 浓度 | strength | 浓度系数 |
| 萃取 | 萃取 | brew / extract | 冲、泡 |
| 干烧 | 干烧 | dry run | 空转（那是研磨机） |
| 空转 | 空转 | dry spin | 干烧 |
| 件（成品计数） | 件 / 杯 | cup | 个、份（份是剂量） |
| 一批（连续） | 这批 · 第 n 杯 | batch · cup n | 轮 |
| 上下层区 | 上层区 / 下层区 | **Upper Levels / Lower Levels** | ~~district~~、upper/lower area |
| 化学模块 | 化学模块 | **Chem Module**（原版标签同词） | ~~Chemistry~~、chemistry module、chemical equipment module（那是完整物品名） |
| 水质（百分比） | 水质 | **water purity** | ~~water quality~~（原版两种都有；取的就是 `GetWaterPurity`，统一用 purity） |
| 分级（85–94） | 上品级 | **Premium** | ~~Fine~~（英语里 fine 弱于 good，排在 good 之上会被读反） |
| 研磨第 2 档 | 面粉级 | **Superfine** | ~~Flour~~（面粉是比喻不是档名） |

---

## 7. 落地清单（现状：前两步已完成）

1. ✅ **生成 CSV**：`python scripts\make_localization.py` → `mod/Localization/{zh,en}.csv`（138 条/份，无 BOM、值全加引号、按键排序）。
2. ✅ **手册纸**：`mod/Books/cc_manual.json`（9 页 41 条，背景 `notebook_manual`，坐标按 314×402 的设计空间；
   进游戏后按视觉再校准——现在的位置是排版估计，不是实测）。
3. ⬜ **`src/Text.cs`**：`static string Get(string key, params object[] args) => ModHelper.GetLocalized(ModId, key, args);`
4. ⬜ **面板/状态/按钮**：**每次刷新时**取（`MachineryText` 重建或 `SetText`）。
5. ⬜ **物品 `name` / `desc` / `flavor`**：造物品时取一次（照原版 `LocHelper.GetLocalizedItem` 的时机）；
   手册物品例外——它由 Books JSON 自动创建，只带 name/desc。
6. ⬜ **液体 `displayName`**：注册时取一次。
7. ⬜ **机器上架**：`AddNetworkUpgrade` 的 `title` / `description` / `subtitleLabel` 传闭包，不要传死字符串。
8. ⬜ **上架页签**：**不传 `tab`**，落进原版「基础」页（同滤芯打印机 / 还原蕨）。不要为单个模组开页签。
9. ⬜ **进度条标签**：三个 `MachineryProgressBar` 共用 `cc.panel.progress_label`（`{0} / {1} s`），不要各写一套。
10. ⬜ **切语言实测**：面板（立即变）→ 物品名（重进存档）→ 液体名（重进游戏）→ 手册（立即变）。

改文案的标准流程：**改 `mod/Localization/*.csv` → 跑 `python scripts\check_strings.py`**；
若动了结构（加/删键），同步改本文件 §3 与 `scripts/make_localization.py` 的输入表。

## 8. 待定项

| # | 问题 | 现稿 | 备选 |
|---|---|---|---|
| 1 | 机器名要不要带「咖啡」前缀 | 咖啡烘焙机 / 咖啡研磨机 / 咖啡机 | 烘焙机 / 研磨机 / 咖啡机（更短，但上架列表里可能撞原版机器） |
| 2 | 成品叫「咖啡」还是「咖啡（成品）」 | 咖啡 | 一杯咖啡 / 成品咖啡 |
| 3 | 10 档研磨度的形容词 | **已定：1 粉末级 … 10 极粗**（十档全写）；英文 2 档已由 `Flour` 改 `Superfine`（K-87） | 只写数字、只留 3 档形容词 |
| 4 | 手册语气 | **已定：书面说明文体**，不用第二人称 | —（如需更硬，可改成「本机器用于……」的纯说明书腔） |
| 5 | 焦浆的提示要不要更狠 | 「焦了也能卖」 | 「糊了，但还能卖几个钱」 |
| 6 | 要不要加 `zh-Hans.csv` 别名 | 不加（跟 Pharmacy / 游戏一致用 `zh`） | 加一份，防 Unity locale 码是 `zh-Hans` |
| 7 | 第三台机器的英文名 | **已定：`Espresso Machine`**（K-88）。中文是「半自动意式咖啡机」，英文正名就是它；连带改 `cc.manual.process.8`（`Espresso machine · cup and water`）、`about.3`、套件 `desc` 里的 `brewer` | ~~`Coffee Brewer`~~（与 flavor 矛盾）、~~`Coffee Machine`~~（读不出意式） |
| 8 | 手册英文超框 | **已解决**（K-89）：`notebook_manual` 的设计尺寸是 **314 × 402**，纸面可写到 y≈370，原来每页只排到 288——**并没有排满**，不必砍内容。改成 `scripts/layout_manual.py` 按实际行数算 `h` 并重排，顺带把「研磨 + 萃取」那一页拆成两台机器各一页，8 页 → 9 页 | —（以后改手册文案只需重跑这个脚本） |

---

## 9. 改动记录

### v2（2026-11-29，口语 → 书面）

| 位置 | v1 | v2 |
|---|---|---|
| 烘焙机 desc | 把咖啡浆烘到你要的烘焙度：看灯、听爆，掐点结束。 | 按时间轴将咖啡浆烘焙至目标档位；依据指示灯与爆裂声判断结束时刻。 |
| 研磨机 desc | 定细度、定用量——这两个数决定这杯值多少。 | 设定研磨度与剂量；两项参数共同决定成品的品质与售价。 |
| 咖啡机 desc | 配水萃取，压成一杯能卖能喝的咖啡。 | 配水萃取，压制为可出售或饮用的咖啡成品。 |
| 成品 flavor | 从豆到杯，每一步都是你自己来的。 | 自生豆至成杯，全部工序皆在此处完成。 |
| 手册 · 三条提醒 | 搅豆时别兑水……焦了也能卖，别把焦浆当废料倒掉。 | 搅拌阶段不加水；水在萃取阶段加入。…… 焦浆仍可出售，仅价格低廉，不建议丢弃。 |
| 状态 · 完成 | 好了：{0} 分，值 {1} | 完成：{0} 分 · 价值 {1} |

同轮修的三处口径问题：

1. 面板「水」改成**水质**——它读的是 `GetWaterPurity`，和「水量」滑条是两行，不能都叫「水」。
2. 手册第一页原写「三道工序」却又列了四步（搅拌 + 三台机器）；改成「烘焙、研磨、萃取三道工序」，搅拌单独说明。
3. 术语表把「浆占比 / 浓度 / 强度」三者的中文定死：面板叫**浆占比**，一杯的叫**浓度**，英文分别是 pulp share / strength。

### v3（2026-11-29，补缺项）

上一版只覆盖了「面板 + 物品 + 手册」，漏掉三类同样是玩家看得到的文本。补的依据都在反编译里：

| 补的类别 | 数量 | 依据 |
|---|---|---|
| 机器物品的 `short` / `flavor` | +6 | `GameItemElement` 的工具提示会渲染 `shortDescription`（白字）与 `flavorText`（灰斜体），机器也是物品 |
| 按钮悬停说明 `cc.tooltip.*` | +8 | `MachineryButton.SetDescription` 的 `description` 会走 `RichTextBuilder` 显示；R/G/B §7 都写了「条件不满足时 SetDescription 说明缺什么」 |
| 确认弹窗 `cc.dialog.*` | +2 | `GenericConfirmationUIManager.OpenPanelSingleButton(bodyText, confirmText)`——只有正文与按钮，没有标题 |
| 上架「已解锁」`cc.upgrade.bought` | +1 | `ModHelper.AddNetworkUpgrade` 的 `alreadyBought` 参数 |
| 进度条标签 `cc.panel.progress_label` | +1 | 三台都用 `MachineryProgressBar` + `MachineryText` 标签，格式必须统一 |
| 内部标签不进 UI | 说明 | `GameItemElement` 不渲染任意标签，`CC_*` 不会漏到玩家眼前 |

**口径提醒**：`desc`（上架描述）与 `short`（物品一行）是两段不同的文字，不要复制粘贴；
机器名/副标题/描述/短描述/风味 = 五段，物品 = 三段（name / desc / flavor）。

### v4（2026-11-29，落盘）

| 产物 | 内容 |
|---|---|
| `mod/Localization/zh.csv` | 138 条，UTF-8 无 BOM，值全部加引号 |
| `mod/Localization/en.csv` | 138 条，与 zh 键集一一对应 |
| `mod/Books/cc_manual.json` | 4 页（封面 / 时间轴 / 一杯的价值 / 注意事项），18 个文本元素，全部用 `loc` 指向 CSV；`item` 块声明 `cc_book` |
| `mod/manifest.xml` | `<Description>` 从 v0 的生豆文案改成三台机器的一句话介绍（中英） |

新增两个脚本：`scripts/make_localization.py`（生成）、`scripts/check_strings.py`（键集/占位符/长度/JSON 引用检查）。

### v5（2026-11-29，M0 调试机）

M0 的技术验证机 `cc_probe` 是玩家能看见的一台机器（调试菜单生成），它的文字也得走 CSV，
于是补 §3.11 的 17 条，CSV 从 138 条涨到 155 条。

| 组 | 条数 | 键 |
|---|---|---|
| 机器本身 | 3 | `cc.probe.name` / `.desc` / `.flavor` |
| 面板字段 | 7 | `cc.panel.probe.left` / `right` / `control` / `status` / `progress` / `transfer` / `volumes` |
| 状态 | 7 | `cc.status.probe.idle` / `running` / `done` / `empty` / `no_bottle` / `blocked` / `no_power` |

**这是唯一一组「以后可能整体删掉」的文案**：调试机撤掉时，这 17 条连 CSV 一起删，
`check_strings.py` 的 R4 会同时把两边都报出来，不会留下孤儿键。

### v6（2026-11-29，化学模块门槛）

三台机器改成「插化学模块解锁功能」（A§2.3），面板上多出模块仓和两行读数，于是补 4 条，CSV 从 155 到 159。

| 键 | 用在哪 |
|---|---|
| `cc.panel.module` | 模块仓那块面板的标题（三台共用） |
| `cc.panel.modules` | 「化学模块 n / 4」计数行（三台共用） |
| `cc.panel.roaster.heat_cap` | 烘焙机的「上限 m 档」——只有它按模块数改上限，另两台是开/关 |
| `cc.tooltip.need_module` | 被禁用的滑条 / 按钮的悬停说明（`{0}` = 门槛个数） |

**为什么共用一个 `cc.tooltip.need_module`**：三台说的都是同一件事——「插够模块就用」。拆成三个键，
以后调门槛就得改三处，还会出现三种措辞。门槛本身是数字，归 A§2.3。

### v7（2026-11-29，进游戏跑过一遍）

第一次真的把 mod 装进游戏跑（F§2），补一条调试菜单用的按钮名：`cc.probe.selftest`「自检：技术验证机」。
CSV 159 → 160。

同轮修的两处（都是进游戏才看得见的）：

1. **「化学模块 n / 4」那行不显示**——控件建出来了，却没塞进 `MachineryStack`，于是只占位不渲染。
2. 自检报告里的毫升数从 `750` 改成 `750.0`，和面板读数一个口径。

### v8（2026-11-30，M3 咖啡机落地时补的键）

M3 实现过程中发现正文表格里缺这几条（面板槽位标题、进度、读数格式、连续状态），
统一补在这里，措辞与已有键保持一致：

| 键 | zh | en |
|---|---|---|
| `cc.panel.brewer.pulp_slot` | 原料瓶 | Input |
| `cc.panel.brewer.water_slot` | 水箱 | Water |
| `cc.panel.brewer.output` | 输出 | Output |
| `cc.panel.brewer.progress` | 进度 | Progress |
| `cc.panel.brewer.grind` | {0} · 研磨 {1} | {0} · Grind {1} |
| `cc.panel.brewer.unground` | {0} · 未研磨 | {0} · Unground |
| `cc.panel.brewer.pulp_empty` | 空 | Empty |
| `cc.panel.brewer.pulp_mixed` | 混合 | Mixed |
| `cc.panel.brewer.dose_hint` | 每杯 | per cup |
| `cc.panel.brewer.water_value` | {0} ml · 推荐 {1} | {0} ml · rec. {1} |
| `cc.panel.brewer.conc_value` | {0} % · ×{1} | {0}% · ×{1} |
| `cc.panel.brewer.estimate_value` | Q {0} · {1} cr | Q {0} · {1} cr |
| `cc.panel.brewer.stop` | 停止 | Stop |
| `cc.status.brewer.mixed` | 瓶内混了两种烘焙度 | Two roast levels in one bottle |
| `cc.status.brewer.output_full` | 输出格放不下了 | Output is full |
| `cc.status.brewer.remain` | 剩余 {0} s | {0} s left |
| `cc.status.brewer.refund` | 输出格满了，料退回来了 | Output was full — ingredients returned |
| `cc.status.brewer.stopping` | 停止中… | Stopping… |
| `cc.status.brewer.cups` | 已出 {0} 杯 | {0} cups made |
| `cc.status.brewer.ready` | 就绪（每杯 {0} ml） | Ready ({0} ml per cup) |
| `cc.tooltip.machine.power_brew` | 耗电 {0} / 杯 | Draws {0} power per cup |
| `cc.tooltip.machine.brew_cap` | 水 {0}–{1} ml | Water {0}–{1} ml |
| `cc.coffee.region` | 地区口味 | Local taste |
| `cc.brewer.selftest` | 自检：咖啡机 | Self-test: espresso machine |

### v9（2026-11-30，英文术语校对 K-87）

按「英文咖啡行业习惯 + 与原版用词一致」两条尺子过了一遍全部 213 条英文，改动 45 条：

| 类别 | 改法 | 依据 |
|---|---|---|
| 物质名 | `Mash` → `Mush`（4 条液体名 + 8 条正文里的 mash） | 原版 `liquid_coffee_bean_mush` = `Coffee Bean Mush`；`mash` 是啤酒糖化醪 |
| 机器描述里的 mash | 多数改成 `coffee` 或 `mush`，避免 `mash` 这个外来词反复出现 | 同上 |
| 区域 | `upper/lower district` → `Upper Levels / Lower Levels` | 原版 `faction_name_upper_level` / `..._lower_level` |
| 百分比 | `80 %` → `80%`（英文 8 条） | 原版 63 处全是紧贴；中文保持空格 |
| 分级 85–94 | `Fine` → `Premium` | 英语里 fine 弱于 good，排在 good 之上会被读反 |
| 研磨第 2 档 | `Flour` → `Superfine` | 面粉是比喻，不是档名；且和 Powder 谁更细分不清 |
| 一爆尾声 | `Tailing first crack` → `End of first crack` | 行业说 first crack ends / development；`tailing` 不是术语 |
| 二爆爆裂声 | `cracks grow dull` → `the cracks turn faint` | 二爆声是变弱变脆，不是变钝 |
| 化学模块 | `Chemistry` / `chemistry module(s)` / `chem module` 三种写法统一成 `Chem Module` | 原版面板标签 `mech_*_label_module` = `Chem Module`；顺手修掉 `Needs 1 chem module` 的单复数 |
| 水质 | `water quality` → `water purity`（3 条） | 读的是 `WaterHelper.GetWaterPurity`；原版 feature 名也是 `Water Purity` |
| 面板标签 | `{0} · grind {1}` → `Grind`、`unground` → `Unground` | 标签统一首字母大写（与 M3 补表一致） |
| 手册措辞 | `Lamps` → `The lights`、`clears its grind state` → `resets it to unground`、`adds a third` → `adds 30%`、`Where the Cups Sell` → `Where Cups Sell Best` | 前者与原版 `indicator lights` 对齐；`a third` 与 +30 % 不是一个数 |

### v10（2026-11-30，第三台改名 + 手册重排）

| 改动 | 内容 |
|---|---|
| 机器名 | `Coffee Brewer` → **`Espresso Machine`**（K-88）；连带 `cc.manual.process.8` = `Espresso machine · cup and water`、`about.3` 的 `the brewer` → `the espresso machine`、套件 `desc` 的 `a brewer` → `an espresso machine` |
| 手册结构 | 「研磨 + 萃取」那一页拆成两台机器各一页（`process_grind` / `process_brew`），8 页 → **9 页**、40 个元素不变 |
| 手册坐标 | 改由 `scripts/layout_manual.py` 生成：按中英实际宽度取行数、`h = 行数 × 行高`（行高与段间距同在脚本顶部，算法同 §4.1）、自上而下排。依据是 `notebook_manual` 的真实设计尺寸 **314 × 402**（`PaperStarters.DefaultChrome`）、纸面可写到 y≈370——原来每页只排到 288，属于保守留白，**不是排满了**（K-89） |
| 结果 | `dump_manual_text.py` 从 13 条「可能超框」降到 **0** |

### v11（2026-11-30，手册中文整轮改写）

玩家把 9 页中文逐条改了一遍，英文跟着对齐：

| 改动 | 内容 |
|---|---|
| 中文 | 封面两句重写；三台机器的流程补全动作（装电池、哪个槽放什么、按哪个按钮）；时间轴把「档位」统一成「烘焙度」、补上爆裂声的走向；评分页水质改成「高于 96 % 加分 / 低于 96 % 扣分」；注意事项补出「焦的仍可萃取」 |
| 英文 | 跟着改 18 条：`process.1/3/4/5/6/7/8/9/10`、`roast.1`–`roast.6`、`score.3`、`score.4`、`chain.4`。三台机器标题改成同一句式（`sets the roast level` / `sets the grind size` / `sets the cup size`） |
| 页位 | `score.5`（上层区偏好浅烘…）从「一杯的价值」挪到「区域」页尾——区域的事归区域页 |
| 排版 | 段间距与纸面下限各放宽一档（见 `scripts/layout_manual.py` 顶部常量）：中文变长后第 5 页抵到纸面下沿，仍留在圆角之内 |

**两处当日定案**（K-91）：

1. **「咖啡豆 / 咖啡粉 / 咖啡糊」三个词并存，不改**。玩家口径：模组本身要为玩法让步，手册负责的是真实感，两者不矛盾——
   豆是原料、粉是磨过之后、糊是瓶里能倒的那团东西，玩家读手册时不会混淆。K-85 的「同一物质一个叫法」只约束**界面标签**
   （面板、槽位、液体名），不约束手册正文的叙述。
2. **中文百分号一律留空格**（`30 %`、`80 %`、`96 %`），与 §4.2 一致；英文照旧紧贴数字（`30%`）。

其余按玩家 2026-11-30 20:30 的口径收口：`process.6` 两个槽都叫「槽」（`原料槽` / `成品槽`）；`process.9` 末尾补
「低于 80 % 咖啡机无法工作」（原来只说了条件没说后果）；`chain.4` 的「仅价格低廉」改成「只是赚得不多」。

### v12（2026-11-30，`process.9` 拆两句）

第 4 页那段原来一句话塞了五件事（装电池、两个槽放什么、水纯度、模块解锁、80 % 门槛），按玩家要求拆成两条：

| 键 | zh |
|---|---|
| `cc.manual.process.9a` | 装能量电池，原料槽放装有烘焙过并且研磨过的咖啡豆的瓶子、水箱放入装着不低于 80 % 纯度水的瓶子，水的纯度低于 80 % 咖啡机无法工作。 |
| `cc.manual.process.9b` | 1 个化学模块解锁水量调整功能，2 个解锁连续萃取功能。 |

- `cc.manual.process.9` 删除，CSV 从 213 条到 214 条（手册 40 → 41 条）。K-91 里写的「`process.9` 末尾补 80 % 门槛」现在落在 `9a` 里。
- 键名带字母后缀是本项目第一次（`9a` / `9b`），`make_localization.py` 与 `check_strings.py` 的键正则本来就允许 `[a-z0-9_.]`，不用改。

### v13（2026-11-30，套装副标题 `二手设备` → `咖啡设备`）

玩家实机看到上架面板副标题写着「二手设备」，问为什么不是「咖啡设备」。两处一起改：
`cc.upgrade.kit.subtitle` = **咖啡设备 / Coffee Equipment**。

- 这个 `subtitle` 同时是**网格分组抬头**（`NetworkUpgradeLayout.Build`：`tab + "\n" + subtitle` 当分组键），
  所以网格里那一组的名字也跟着变了。改的是显示，不进存档。
- 「旧货、成色不佳」那层意思留在 `desc` 里，没丢。

### v14（2026-11-30，手册补 chrome：翻页键 / 页码 / 关闭）

玩家实机发现手册翻不了页。根因不是排版，是 `mod/Books/cc_manual.json` **从来没有 `chrome` 字段**：

| 事实 | 依据 |
|---|---|
| `PaperBookData.chrome` 默认是空 list，`PaperJson.Normalize` 缺字段也只补空 list | `PaperBookData.chrome` 字段声明 / `PaperJson.Normalize` |
| 只有**代码建书**（`PaperUI.Create`）才会自动填 `PaperStarters.DefaultChrome`；**JSON 建书**（`PaperBookRegistry`）不会 | `PaperUI.Create` vs `PaperUI.FromData` |
| 翻页只能靠 `flip_left` / `flip_right` 这两个 chrome 按钮，没有手势翻页 | `PaperUI` 的 `flip_left` / `flip_right` 分支 |

于是这本书一页控件都没有，卡在封面。补上 5 个元素（close / zoom / flip_left / flip_right / page_indicator），
坐标按 `DefaultChrome(314×402, scale)` 复算——实测屏幕上的书页是 **628×804 px，正好 2.0 倍**，所以 `scale = 2`、`num = 0.5`。

**连带修正两条旧结论**：

1. **y=288 不是随便留白**。chrome 占 y≈374 起那一行，原版把正文停在 288 就是给它让位。上一版说「页没排满」只对了一半。
2. **横向字宽原来高估 1.7 倍**。截图里 254 宽的一行排得下 **34 个汉字** → 7.5 设计单位/全角（不是 13）。
   `layout_manual.py` / `dump_manual_text.py` 已改成 7.5 / 4.2，并按 `PAPER_BOTTOM = 372` 校验；
   改完 9 页最长的一页排到 y=296，离翻页键还有 78。

### v15（2026-11-30，手册改 flow 排版 + 自绘 chrome 图标）

玩家第二次实机截图里，页码「第1/9页」摆对了、翻页键位置也对了，但**三颗按钮还是蓝方块**。
蓝方块不是布局问题，是贴图没取到：`PaperUI.BuildButton` 在 `PaperAssets.Resolve` 返回 null 时
把 `image.color` 设成 `(0.3, 0.5, 0.8)`——就是截图里那个蓝。原版按钮贴图（`paper_buttons_close1` /
`paper_buttons_screen_0` / `paper_buttons_l_1` / `paper_buttons1`）靠 `Resources/PaperUI/PaperAssetCatalog`
查名字，本体运行时这份目录取不到，所以默认解析必然失败。

两条路：自绘小图（工坊里同类书就是这么做的），或继续赌默认解析。改成前者：

| 改动 | 内容 |
|---|---|
| chrome 贴图 | 新增 `mod/Textures/Paper/cc_btn_{close,zoom,left,right}.png`，由 `scripts/make_manual_icons.py` 生成（超采样 8 倍后缩到 56×60，显示 28×30，墨色取 `PaperTextStyle.INK`）。chrome 元素显式写 `"sprite": "harness.coffee-craft:cc_btn_*"`——`Textures/Paper/*.png` 以文件名为键注册，带模组前缀就能查到 |
| 正文排版 | 从「脚本算 y/h」换成 **`flow`**（`VerticalLayoutGroup`）：每页一个 `flow` 框（`x=30, w=254`），文字元素挂在它下面、`w=0 h=0 autoHeight wrap`，段高由 TMP 自己撑。`scripts/layout_manual.py` 现在只决定页序、标题和分几段 |
| 检查工具 | `dump_manual_text.py` 不再估行数/报超框（没意义了），只按段落顺序列中英对照 |

**为什么这次不会再估错**：`flow` 是引擎自己排的，248/254 宽、字号、行距、语言切换全由它算，
脚本里已经没有「字宽」「行高」「行数」这些常量。换语言、改文案都不需要重排。

**两条旧结论作废**（记在这里，免得以后翻到还以为有效）：K-89 的「按实际宽度算行数」与 v14 的
「`PAPER_BOTTOM = 372` 校验」都是给自绘坐标兜底的，flow 版不再需要；`PAPER_BOTTOM` 只留在
`layout_manual.py` 里当 flow 框的下沿（344，让出页码框与翻页键）。

坐标沿用上一版的 `scale=1` 那套（`DefaultChrome(314×402, 1)`）：页码框 66 宽、翻页键在 91/195.5，
页码与按钮不会撞。v14 里「`scale=2`」的推论已被实测推翻——`scale=2` 时页码框只有 33 宽，
放不下「第1/9页」，那正是第一张截图里页码压到按钮上的原因。

### v16（2026-11-30，手册字号调大到 11 / 15 / 21）

玩家拿原版《水培农业手册》对比，问「原版正文那么大，咱们为什么这么小」。查下去发现**两边不是同一套渲染**：

| | 原版手册 | 我们的手册 |
|---|---|---|
| 渲染 | `MultiPageUIManager` + prefab（`MiscItemDirectory.HydroponicGuide` → `OpenUI(2)`） | `PaperUI`（JSON 建书） |
| 字号 | 写在 prefab 的 TMP 组件上，数据里读不到 | `PaperTextStyle.body = 7.5`（设计单位） |
| 页宽 | 实测 1080p 下 **294 px**（≈1 倍） | 314 px（JSON 没写 `width/height`，按背景图原尺寸 1 倍显示） |

所以「原版字号」不是 `PaperTextStyle` 里那个 7.5——那是给便条/小抄用的。截图里逐字量：原版正文墨高约 **8–9 px**、
我们 **7 px**，页宽基本一样 → 原版约是我们的 **1.5 倍**。按 7.5 × 1.5 ≈ 11 定下来：

| 位置 | 原来 | 现在 |
|---|---|---|
| 正文 | `body` 样式默认 7.5 | **`fontSize: 11`**（显式覆盖样式） |
| 页标题 | `title` 默认 11.5 | **`fontSize: 15`** |
| 封面标题 | `serif_title` 默认 17.5 | **`fontSize: 21`** |
| 段间距 | 7 | 8 |

`layout_manual.py` 顶部现在是三个常量（`BODY_SIZE` / `TITLE_SIZE` / `SERIF_TITLE_SIZE`），要微调只改这里。
同一个脚本还加了**高度预估**：按 1.02 em/全角、0.55 em/半角、1.47 em 行高估每页正文块高度，超过 flow 框就
打 WARNING。当前最满的是「烘焙时间轴」209 / 270，还有 60 的余量——想再放大到 12 也放得下。

英文标题也要跟着看：`Espresso machine · cup and water`（第 4 页标题，262 宽、`wrap: false`）在 15 号下约
240 宽，还留 20；再往上加字号就得先缩这行英文。

### v17（2026-11-30，翻页 UI 回到原版尺寸 + 版式补细节）

玩家指出「别人手册的翻页 UI 像原版，我们的大一号，而且整页很空」。

**翻页 UI 的差别是坐标比例**：原版书用的是 `DefaultChrome(314×402, **2**)`——
`num = 1/scale = 0.5`，于是 close/zoom/flip_right 是 **14×15**、flip_left 16×16、页码框 **33×25**。
我们从 v14 起用的是 `scale=1`（28×30、页码框 66 宽），因为当时把页码框撑大才放得下「第1/9页」。
工坊那本书的 chrome 就是 `14×15 / 16×16 / 33×25`，只是把翻页键从 124/176.5 挪到 **112/188**，
给中间那串页码让出位置。这一版照抄这套：

| 元素 | v16 | v17 |
|---|---|---|
| close / zoom | 28×30 @ (280,5) / (233,7) | **14×15 @ (297,2.5) / (273.5,3.5)** |
| flip_left / flip_right | 32×32 @ 91 / 28×30 @ 195.5 | **16×16 @ 112 / 14×15 @ 188** |
| 页码框 | 66×50 @ (124,346.5)，17.5 号 | **33×25 @ (140.5,374)，15.5 号** |

页码用 15.5 而不是 17.5：「第2/9页」在 17.5 下约 62 宽，正好顶到右边那颗 188 的键；15.5 约 55，留 3–4。

**原版图标到底能不能用**：不能。原版 `paper_buttons_close1` / `paper_buttons_screen_0` 等 Sprite 确实在
`sharedassets1.assets` 里，但 `PaperAssets.Resolve` 只认三条路——`PaperAssetCatalog`（`Resources/PaperUI/`）、
`CustomUIManager.SpriteDict`（只有 NPC 头像那类条目）、模组自带贴图。前两条都取不到：全盘扫 `resources.assets`
没有 `PaperAssetCatalog` 这个资产（连字符串都没有），`SpriteDict` 是按名字列出来的小表。所以自己画仍然是唯一解，
只是这次按 **14×15 的画框**画（笔画 1.05）——之前 28×30 的画框让图标视觉上大了整整一倍，才有「不像原版」的感觉。

**版式补的三处**：

| 位置 | 改动 |
|---|---|
| 标题下 | 加一根 `line`（x 30→284，粗 1.0，墨色同正文）——原版书和工坊那本都有这根线，缺了标题就"飘" |
| 页底 | 封面 / 烘焙 / 研磨 / 萃取四页加物品图标插图（`cc_book` / `cc_roaster` / `cc_grinder` / `cc_brewer`，居中、y=286）。插图走 `image` + `fit: "fit"`，sprite 键不带前缀，由 `PaperAssets.Resolve` 落到模组 `Textures/Items/` |
| 页码 | 字号 15.5（见上） |

插图只放在正文短的四页：最长的「烘焙时间轴」正文排到 y≈283，压不下图。`layout_manual.py` 里
`ILLUSTRATIONS` 是张表，加减页只改这张表。

### v18（2026-11-30，接入交付贴图，版式改成「图在上、文在下」）

美术交付包 `delivery/manual_art_v1/`（11 张，`check_manual_art.py --dir` 全 PASS）接进手册：

| 位置 | 改动 |
|---|---|
| 纸底 | `background` → `harness.coffee-craft:cc_manual_page`（314×402，纸色 194±1.4，正文安全区不花） |
| 标题下横线 | 由 `line` 元素换成 `cc_manual_rule` 贴图（254×4），手绘两端收细、两处笔断 |
| 按钮 | 换成交付的手写墨线 14×15 / 16×16，坐标不变（仍是 `DefaultChrome(314×402, 2)` 那套） |
| 封面 | 右上加红章 `cc_manual_stamp`（64×64 @ 236,88），页底换杯图 `cc_art_cup` |
| 插图 | 三台机器 + 杯子统一 **81×104 居中 y=76**，位置从页底挪到**正文上方**（玩家 2026-11-30：上下对调） |
| 正文 | 有图的四页 flow 从 y=188 起（框高 156），纯文字五页从 y=76 起（框高 268） |

**为什么插图不是 92×118**：交付文档按 92×118 写，但图在上后正文只剩 142 的框；「萃取」页按估算是 145，
差 3 就会压到页码。缩到 81×104（宽度按 184:236 算）后剩 156，最紧的「萃取」页还有 11 的余量。

`layout_manual.py` 的结构也随之变了：`geometry(name)` 一处算出「标题 / 横线 / 插图 / 正文」四个 y，
`main()` 的高度预估直接读它，改版式只动这一个函数。`make_manual_icons.py` 已退役（图标改成交付件），
文件留作 `.retired` 备查。
