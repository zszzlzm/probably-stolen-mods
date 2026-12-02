<!-- doc: level=L3 code=C authority="全部玩家可见文案：中英对照、键名、机制与约束" -->
<!-- 数字账: scripts/verify_strings_sync.py -->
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

<!-- count:begin -->
| 组 | 键形如 | 数量（本版） |
|---|---|---|
| 液体 | `cc.liquid.cc_burnt.name` | 4 |
| 机器 | `cc.machine.cc_brewer.desc` | 15 |
| 物品与名称 | `cc.coffee.region` | 7 |
| 手册 | `cc.manual.about.1` | 41 |
| 弹窗 | `cc.dialog.dirty_water.body` | 2 |
| 上架（套装） | `cc.upgrade.bought` | 4 |
| 起始专精 | `cc.scenario.barista.desc` | 8 |
| 机器能力行 | `cc.tooltip.machine.brew_cap` | 5 |
| 按钮说明 | `cc.tooltip.brewer.next_continuous` | 17 |
| 面板·烘焙 | `cc.panel.roaster.bottle` | 13 |
| 面板·研磨 | `cc.panel.grinder.conc` | 25 |
| 面板·萃取 | `cc.panel.brewer.brew` | 26 |
| 调试机 | `cc.brewer.selftest` | 21 |
| 面板·通用 | `cc.panel.module` | 2 |
| 状态·烘焙 | `cc.status.roaster.already_burnt` | 6 |
| 状态·研磨 | `cc.status.grinder.done` | 11 |
| 状态·萃取 | `cc.status.brewer.cups` | 17 |
| **合计** | | **224** |
<!-- count:end -->

> 这张表**由 `scripts/count_strings.py` 生成**，不要手改：`python scripts/count_strings.py --write` 重写，
> `check_strings.py` 的 **R7** 每次都会比对（2026-12-01 之前它是手写的，加起来比实际少了 16 条，几个版本都没人发现）。
> 分组规则写在该脚本的 `RULES` 里——**有序、互斥**，任何键没被规则覆盖会直接报错。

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
| `cc.coffee.region` | 地区口味 | Local taste |

- 原版豆 `coffee_bean`：**名字、描述一律不改**（只换贴图）。
- 成品的 `name` 不带品质；品质见标签与估价。名字越短，列表越整齐。
- `cc.coffee.region` 不是物品名，是成品上那条**市场特性**的标题（`ItemFeature` 写区域加成，K-84）：
  卖出时面板会多出「地区口味」一行，值由烘焙度与所在区决定。
- **手册物品由 `mod/Books/cc_manual.json` 的 `item` 块创建**（`PaperBookRegistry.CreateItem`）：
  它只读 `nameLoc` / `descriptionLoc`（→ `name` 与 `shortDescription`），**没有 flavorText 通道**
  （`PaperItemData` 只有 `name` / `description`，原版 `ChemistryGuide()` 同样只设这两个）。
  所以原本分开写的 flavor 已并入 desc（2026-11-30），不再保留单独的风味键。

### 3.4 面板字段（53）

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
| `cc.panel.grinder.dose_value_simple` | {0} s → {1} ml | {0} s → {1} ml |
| `cc.panel.grinder.conc` | 料占比 | Coffee share |
| `cc.panel.grinder.conc_value` | {0} % | {0}% |
| `cc.panel.grinder.left` | 余量 | Left |
| `cc.panel.grinder.room` | 可装 | Room |
| `cc.panel.grinder.progress` | 进度 | Progress |
| `cc.panel.grinder.grind_btn` | 研磨 | Grind |
| `cc.panel.grinder.stop_btn` | 停止 | Stop |
| `cc.panel.grinder.continuous` | 连续研磨 | Continuous |

**咖啡机（31）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.brewer.pulp` | 料 | Mush |
| `cc.panel.brewer.pulp_slot` | 原料瓶 | Input |
| `cc.panel.brewer.pulp_value` | {0} · {1} | {0} · {1} |
| `cc.panel.brewer.unground` | {0} · 未研磨 | {0} · Unground |
| `cc.panel.brewer.grind` | {0} · 研磨 {1} | {0} · Grind {1} |
| `cc.panel.brewer.left` | 余量 | Left |
| `cc.panel.brewer.pulp_empty` | 空 | Empty |
| `cc.panel.brewer.pulp_mixed` | 混合 | Mixed |
| `cc.panel.brewer.share` | 料占比 | Coffee share |
| `cc.panel.brewer.draw` | 取料 | Draw |
| `cc.panel.brewer.dose` | 剂量 | Dose |
| `cc.panel.brewer.dose_value` | {0} ml · {1} | {0} ml · {1} |
| `cc.panel.brewer.dose_hint` | 每杯 | per cup |
| `cc.panel.brewer.cup` | 成品 | Cup |
| `cc.panel.brewer.output` | 输出 | Output |
| `cc.panel.brewer.progress` | 进度 | Progress |
| `cc.panel.brewer.water` | 水质 | Water purity |
| `cc.panel.brewer.water_slot` | 水箱 | Water |
| `cc.panel.brewer.water_amount` | 水量 | Water amount |
| `cc.panel.brewer.water_value` | {0} ml · ×{1} | {0} ml · ×{1} |
| `cc.panel.brewer.extract` | 萃出 | Extracted |
| `cc.panel.brewer.estimate` | 预估 | Estimate |
| `cc.panel.brewer.estimate_value` | Q {0} · {1} cr | Q {0} · {1} cr |
| `cc.panel.brewer.continuous` | 连续萃取 | Continuous |
| `cc.panel.brewer.brew` | 萃取 | Brew |
| `cc.panel.brewer.stop` | 停止 | Stop |

**模块（三台共用，1）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.module` | 化学模块 | Chem Module |

- 化学模块仓那块面板的标题用 `cc.panel.module`（和原版机器一样，标签是「化学模块」而不是「模块」——这台机器只收这一种）。
- 2026-12-02 删掉了「化学模块 0 / 4」这行计数（K-112）：槽位面板就在旁边，装了几个一眼能数，这行没人看。

### 3.5 状态与错误（33）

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
| `cc.status.brewer.mixed` | 瓶内混了两种烘焙度 | Two roast levels in one bottle |
| `cc.status.brewer.remain` | 剩余 {0} s | {0} s left |
| `cc.status.brewer.stopping` | 停止中… | Stopping… |
| `cc.status.brewer.cups` | 已出 {0} 杯 | {0} cups made |
| `cc.status.brewer.ready` | 就绪（每杯 {0} ml） | Ready ({0} ml per cup) |
| `cc.status.brewer.output_full` | 输出格放不下了 | Output is full |
| `cc.status.brewer.refund` | 输出格满了，料退回来了 | Output was full — ingredients returned |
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
> 改 `PricePerPlantMatterMl` / `PricePerCaffeineMl` 时这张表要跟着重算；**同样分数的杯，浆少的卖得少**（价格按萃出量算，K-105），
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
| `cc.upgrade.kit.desc` | 王尔德会替你盘下一家倒闭咖啡馆的整套设备，直接送到店里：烘焙机、研磨机、咖啡机各一台，外加一本工艺手册。机器都是破旧的，但运转正常。 | Wilde buys out a closed cafe and has the setup delivered: a roaster, a grinder, an espresso machine and a process manual. All shabby, but they still turn. |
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

### 3.9 机器能力行（物品悬停，红字，13）

照原版加热板的「最高温度 / 加热速度」：**Early 悬停钩子**把这两三行插在售价之后、风味之前，
一律 `LightRed`（E§8.3）。数字随模块数变。

| 键 | zh | en |
|---|---|---|
| `cc.tooltip.machine.power_roast` | 耗电 {0} / 炉 | Uses {0} power per batch |
| `cc.tooltip.machine.power_grind` | 耗电 {0} / 次 | Uses {0} power per run |
| `cc.tooltip.machine.grind_max` | 单次最多 {0} ml | Up to {0} ml per run |
| `cc.tooltip.machine.power_brew` | 耗电 {0} / 杯 | Draws {0} power per cup |
| `cc.tooltip.machine.brew_cap` | 水 {0}–{1} ml | Water {0}–{1} ml |
| `cc.tooltip.grinder.next_level` | 需 {0} 个化学模块：研磨度调节 | Needs {0} chem module: grind level |
| `cc.tooltip.grinder.next_info` | 需 {0} 个化学模块：面板读数 | Needs {0} chem modules: panel readouts |
| `cc.tooltip.grinder.next_dose` | 需 {0} 个化学模块：时间调节 | Needs {0} chem modules: grind time |
| `cc.tooltip.grinder.next_continuous` | 需 {0} 个化学模块：连续研磨 | Needs {0} chem modules: continuous |
| `cc.tooltip.brewer.next_dose` | 需 {0} 个化学模块：剂量调节 | Needs {0} chem module: dose |
| `cc.tooltip.brewer.next_water` | 需 {0} 个化学模块：水量调节 | Needs {0} chem modules: water amount |
| `cc.tooltip.brewer.next_info` | 需 {0} 个化学模块：面板信息 | Needs {0} chem modules: panel info |
| `cc.tooltip.brewer.next_continuous` | 需 {0} 个化学模块：连续萃取 | Needs {0} chem modules: continuous |

- 研磨机的能力行多一条**按模块数切换**的提示（K-118）：0 / 1 / 2 / 3 个模块分别显示 `next_level` / `next_info` / `next_dose` / `next_continuous`，插满 4 个不显示。
- 咖啡机同理（K-119）：0 / 1 / 2 / 3 个模块分别显示 `next_dose` / `next_water` / `next_info` / `next_continuous`，插满 4 个不显示。
- `cc.tooltip.grinder.need_module` 挂在研磨机的「连续研磨」键上（`{0}` = `GrindContinuousModules`，现 4）；`cc.tooltip.need_module` 给咖啡机的「连续萃取」用（`{0}` = `BrewContinuousModules`，2，见 A§2.3）。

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

### 3.11 调试机（20）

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
| `cc.brewer.selftest` | 自检：咖啡机 | Self-test: espresso machine |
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

### 3.12 起始专精「咖啡师」（8）

新游戏专精卡片上的文字（`Scenario.cs`，K-108）。**清单行数照原版**：原版 3–6 行，我们 5 行；
**长度也照原版**——中文 6–20 字、英文 23–52 字符（实测自游戏本地化表），超了会被 `AutoSize` 缩字号。

| 键 | zh | en |
|---|---|---|
| `cc.scenario.barista.name` | 咖啡师 | Barista |
| `cc.scenario.barista.desc` | 在跟随导师训练期间，你对咖啡展现出了浓厚的兴趣。你学会了如何烘焙、研磨、萃取。凭借你的专业技能，你能为下层区提供咖啡，从中稳定赚钱。 | During your training with The Mentor, coffee caught your interest. You learned to roast, grind and brew it — skills that let you supply the Lower Levels and earn a steady income. |
| `cc.scenario.barista.gear1` | 三台咖啡设备与原版搅拌机 | Coffee equipment and the vanilla blender |
| `cc.scenario.barista.gear2` | 水培系统、水培指南与营养片 | Hydroponic system, guide and nutrient tablets |
| `cc.scenario.barista.gear3` | 咖啡工艺手册 | Coffee Craft manual |
| `cc.scenario.barista.gear4` | 生豆 6 颗、饮用水 2 瓶 | 6 green beans, 2 bottles of water |
| `cc.scenario.barista.gear5` | 初始资金更少、房租更高 | Less starting cash, higher rent |
| `cc.scenario.barista.tag` | 进阶开局 | Advanced start |

- 标签用 `TagTone.Warning`（橙色），和原版枪匠 / 水培农夫同档；「进阶开局」就是原版 `advanced_start` 的译法。
- 最后一行是**代价行**，照原版写法（原版水培农夫 / 私酒贩子都有「初始房租更高」这一行）。
- 清单是**卡片上的文字**，实际发物在 `Scenario.OnStart`；改一边必须改两边，否则玩家看到的和拿到的不一样。
- 机器破旧这件事不写进清单（原版也不写），tooltip 上会显示条件名「破旧」。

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

**逐轮明细已归档：[文案改动记录（v2–v18）](docs/archive/CHANGELOG_localization.md)。**
本文件只保留当前状态；以后每轮改完在归档文件末尾追加一节，这里只加一行索引。

| 版本 | 日期 | 一句话 |
|---|---|---|
| v2 | 2026-11-29 | 口语 → 书面 |
| v3 | 2026-11-29 | 补缺项 |
| v4 | 2026-11-29 | 落盘 |
| v5 | 2026-11-29 | M0 调试机 |
| v6 | 2026-11-29 | 化学模块门槛 |
| v7 | 2026-11-29 | 进游戏跑过一遍 |
| v8 | 2026-11-30 | M3 咖啡机落地时补的键 |
| v9 | 2026-11-30 | 英文术语校对 K-87 |
| v10 | 2026-11-30 | 第三台改名 + 手册重排 |
| v11 | 2026-11-30 | 手册中文整轮改写 |
| v12 | 2026-11-30 | `process.9` 拆两句 |
| v13 | 2026-11-30 | 套装副标题 `二手设备` → `咖啡设备` |
| v14 | 2026-11-30 | 手册补 chrome：翻页键 / 页码 / 关闭 |
| v15 | 2026-11-30 | 手册改 flow 排版 + 自绘 chrome 图标 |
| v16 | 2026-11-30 | 手册字号调大到 11 / 15 / 21 |
| v17 | 2026-11-30 | 翻页 UI 回到原版尺寸 + 版式补细节 |
| v18 | 2026-11-30 | 接入交付贴图，版式改成「图在上、文在下」 |
