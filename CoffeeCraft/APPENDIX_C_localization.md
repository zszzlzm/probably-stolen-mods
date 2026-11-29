<!-- doc: level=L3 code=C authority="全部玩家可见文案：中英对照、键名、机制与约束" -->
# 附录 C · 文案与本地化

> **L3 ·「多少 / 为什么」** — 这一份是**所有玩家可见文字**的唯一权威：键名、中英对照、长度上限、术语表。
> 数值看 [A](APPENDIX_A_balance.md)，界面控件看 [R](SPEC_roaster.md) / [G](SPEC_grinder.md) / [B](SPEC_brewer.md) §7，素材看 [D](APPENDIX_D_art_audio.md)。

**状态：草稿 v1（2026-11-29）**。`mod/Localization/` 还没落盘——落地时**按下表生成**
`mod/Localization/{zh,en}.csv`，之后 **CSV 是权威**，本表退化为「为什么这么写 + 术语表」。
（理由：CSV 是玩家真正读到的字节，文档再准也会漂。）

---

## 0. 范围

| 覆盖 | 不覆盖 |
|---|---|
| 4 种液体、3 台机器、2 件物品的名字与描述 | 原版豆的名字（`coffee_bean` 不改名，只换贴图） |
| 三台机器的面板字段、按钮、状态与错误提示 | 控制台日志（一律英文，玩家看不到） |
| 手册 4 页正文 | 音效、贴图、价格数字（价格由 A 算，不写死在文案里） |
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
| 机器 | `cc.machine.cc_roaster.name` / `.subtitle` / `.desc` | 三 × 三 |
| 物品 | `cc.item.cc_coffee.name` / `.desc` / `.flavor` | 二 × 三 |
| 面板字段 | `cc.panel.brewer.dose` … | 三十 |
| 状态与错误 | `cc.status.brewer.no_pulp` … | 二十六 |
| 手册 | `cc.manual.roast.1` … | 二十二 |
| 上架 | `cc.upgrade.cc_roaster.title` / `.subtitle` | 六 |

---

## 3. 全量文案（v1 草稿）

> 中英都先给一版；**语气：面板用短句、手册用第二人称、错误提示说「缺什么」不说「你错了」**。
> 带 `{0}` 的是格式化位，数字格式见 §4.2。

### 3.1 液体（4）

| 键 | zh | en |
|---|---|---|
| `cc.liquid.cc_light.name` | 浅烘咖啡浆 | Light Roast Pulp |
| `cc.liquid.cc_medium.name` | 中烘咖啡浆 | Medium Roast Pulp |
| `cc.liquid.cc_dark.name` | 深烘咖啡浆 | Dark Roast Pulp |
| `cc.liquid.cc_burnt.name` | 焦咖啡浆 | Burnt Pulp |

- 瓶子提示里会拼成「浅烘咖啡浆 · 18.50 ml」，所以**名字本身不要带括号或单位**。
- 全称（手册/首次出现）可以用 `cc.liquid.*.full`：浅烘咖啡浆（一爆末）／Light roast coffee pulp (end of first crack)——**暂不启用**，留给手册那一页。

### 3.2 机器（3）

| 键 | zh | en |
|---|---|---|
| `cc.machine.cc_roaster.name` | 咖啡烘焙机 | Coffee Roaster |
| `cc.machine.cc_roaster.subtitle` | 咖啡工艺 · 第一台 | Coffee Craft · I |
| `cc.machine.cc_roaster.desc` | 把咖啡浆烘到你要的烘焙度：看灯、听爆，掐点结束。 | Roast the pulp to the level you want: watch the lights, listen for the cracks, stop on time. |
| `cc.machine.cc_grinder.name` | 咖啡研磨机 | Coffee Grinder |
| `cc.machine.cc_grinder.subtitle` | 咖啡工艺 · 第二台 | Coffee Craft · II |
| `cc.machine.cc_grinder.desc` | 定细度、定用量——这两个数决定这杯值多少。 | Set the grind and the dose. Those two numbers decide what the cup is worth. |
| `cc.machine.cc_brewer.name` | 咖啡机 | Coffee Brewer |
| `cc.machine.cc_brewer.subtitle` | 咖啡工艺 · 第三台 | Coffee Craft · III |
| `cc.machine.cc_brewer.desc` | 配水萃取，压成一杯能卖能喝的咖啡。 | Brew it with water, then press out a cup you can sell or drink. |

- `en` 里机器名大写首字母、不写「Machine」；`subtitle` 是上架列表里那行小字。
- 三台的 `desc` 都要能在**一行内**读完（上架面板宽度约 34 个半角字符/行，见 §4.1）。

### 3.3 物品（2 + 原版豆）

| 键 | zh | en |
|---|---|---|
| `cc.item.cc_coffee.name` | 咖啡 | Brewed Coffee |
| `cc.item.cc_coffee.desc` | 一杯做好的咖啡。品质与售价已经写在上面。 | A finished cup. Its quality and price are already on the label. |
| `cc.item.cc_coffee.flavor` | 从豆到杯，每一步都是你自己来的。 | From bean to cup, you did every step yourself. |
| `cc.item.cc_book.name` | 咖啡工艺手册 | Coffee Craft Manual |
| `cc.item.cc_book.desc` | 双击阅读：时间轴、评分、三步链路。 | Double-click to read: the timeline, the scoring, the three steps. |
| `cc.item.cc_book.flavor` | 三张表都夹在里面，翻烂了也不亏。 | All three charts are inside. Wear it out. |

- 原版豆 `coffee_bean`：**名字、描述一律不改**（只换贴图）；玩家看到的还是原版那句。
- 成品的 `name` 不要带品质（「咖啡（88 分）」那种），品质走标签与估价，名字越短越好。

### 3.4 面板字段（30）

**烘焙机（7）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.roaster.heat` | 火力 | Heat |
| `cc.panel.roaster.heat_value` | {0} 档 · {1} | Level {0} · {1} |
| `cc.panel.roaster.progress` | 进度 | Progress |
| `cc.panel.roaster.remain` | 剩余 | Left |
| `cc.panel.roaster.phase_dehydrate` | 脱水 | Drying |
| `cc.panel.roaster.phase_crack1` | 一爆 | First crack |
| `cc.panel.roaster.phase_crack1_late` | 一爆尾声 | First crack, tailing |
| `cc.panel.roaster.phase_crack2` | 二爆 | Second crack |
| `cc.panel.roaster.phase_burnt` | 烘焦了 | Burnt |
| `cc.panel.roaster.start` | 开始 | Start |
| `cc.panel.roaster.stop` | 结束 | Stop |

**研磨机（10）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.grinder.grind` | 研磨度 | Grind |
| `cc.panel.grinder.grind_value` | {0} · {1} | {0} · {1} |
| `cc.panel.grinder.grind_1` … `_10` | 极粗 / 粗 / 中粗 / 中 / 中细 / 细 / 很细 / 极细 / 面粉级 / 粉末级 | Extra coarse / Coarse / Medium coarse / Medium / Medium fine / Fine / Very fine / Extra fine / Flour / Powder |
| `cc.panel.grinder.dose` | 剂量 | Dose |
| `cc.panel.grinder.dose_value` | {0} s → {1} ml，其中浆 {2} ml | {0} s → {1} ml, {2} ml pulp |
| `cc.panel.grinder.conc` | 浓度 | Pulp share |
| `cc.panel.grinder.left` | 余浆 | Pulp left |
| `cc.panel.grinder.room` | 可装 | Room |
| `cc.panel.grinder.progress` | 进度 | Progress |
| `cc.panel.grinder.grind_btn` | 研磨 | Grind |
| `cc.panel.grinder.stop_btn` | 停止 | Stop |
| `cc.panel.grinder.continuous` | 连续研磨 | Continuous |

**咖啡机（13）**

| 键 | zh | en |
|---|---|---|
| `cc.panel.brewer.pulp` | 浆 | Pulp |
| `cc.panel.brewer.pulp_value` | {0} · {1} | {0} · {1} |
| `cc.panel.brewer.left` | 余浆 | Pulp left |
| `cc.panel.brewer.share` | 浆占比 | Pulp share |
| `cc.panel.brewer.draw` | 取料 | Draw |
| `cc.panel.brewer.dose` | 剂量 | Dose |
| `cc.panel.brewer.dose_value` | {0} ml · {1} | {0} ml · {1} |
| `cc.panel.brewer.one` | 一份 | One dose |
| `cc.panel.brewer.all` | 整瓶 | Whole bottle |
| `cc.panel.brewer.cup` | 一杯 | Cup |
| `cc.panel.brewer.water` | 水 | Water |
| `cc.panel.brewer.water_amount` | 水量 | Water |
| `cc.panel.brewer.extract` | 萃出 | Extracted |
| `cc.panel.brewer.conc` | 浓度 | Strength |
| `cc.panel.brewer.estimate` | 预估 | Estimate |
| `cc.panel.brewer.batch` | 这批 | Batch |
| `cc.panel.brewer.continuous` | 连续萃取 | Continuous |
| `cc.panel.brewer.brew` | 萃取 | Brew |

### 3.5 状态与错误（26）

**烘焙机（4）**

| 键 | zh | en |
|---|---|---|
| `cc.status.roaster.no_pulp` | 浆瓶里没有可烘的浆 | No pulp in the bottle |
| `cc.status.roaster.no_power` | 电量不足（需要 {0}） | Not enough power (needs {0}) |
| `cc.status.roaster.running` | 烘焙中 | Roasting |
| `cc.status.roaster.done` | 完成：{0} | Done: {0} |

**研磨机（11）**

| 键 | zh | en |
|---|---|---|
| `cc.status.grinder.no_slot` | 机器里没有可磨的浆 | Nothing to grind |
| `cc.status.grinder.empty_bottle` | 瓶子是空的 | The bottle is empty |
| `cc.status.grinder.not_pulp` | 瓶里没有可磨的浆 | That is not pulp |
| `cc.status.grinder.mixed` | 瓶里混了两种浆 | Two kinds of pulp in one bottle |
| `cc.status.grinder.right_not_empty` | 右槽要空瓶 | The right slot needs an empty bottle |
| `cc.status.grinder.no_power` | 电量不足（需要 {0}） | Not enough power (needs {0}) |
| `cc.status.grinder.zero_dose` | 剂量为 0 | Dose is zero |
| `cc.status.grinder.short` | 只出得了 {0} ml | Only {0} ml to give |
| `cc.status.grinder.remain` | 剩余 {0} s | {0} s left |
| `cc.status.grinder.moved` | 已搬 {0} ml · 浆 {1} ml | Moved {0} ml · {1} ml pulp |
| `cc.status.grinder.done` | 已出 {0} ml，研磨度 {1} | {0} ml out, grind {1} |

**咖啡机（11）**

| 键 | zh | en |
|---|---|---|
| `cc.status.brewer.no_bottle` | 浆瓶是空的 | No pulp bottle |
| `cc.status.brewer.not_pulp` | 瓶里不是咖啡浆 | That is not coffee pulp |
| `cc.status.brewer.too_little` | 浆不够一杯（至少 {0} ml） | Not enough pulp for a cup (needs {0} ml) |
| `cc.status.brewer.half` | 只有 {0} ml，这杯是半份 | Only {0} ml — half a dose |
| `cc.status.brewer.no_water` | 水槽里没有水 | No water |
| `cc.status.brewer.not_water` | 水槽里得是水 | The water slot needs water |
| `cc.status.brewer.water_short` | 水只剩 {0} ml，这杯要 {1} ml | Only {0} ml of water; this cup needs {1} ml |
| `cc.status.brewer.water_thin` | 水只够萃出 {0} | Water only extracts {0} |
| `cc.status.brewer.dirty` | 水太脏（{0} %） | Water too dirty ({0} %) |
| `cc.status.brewer.batch` | 第 {0} / 共 {1} 杯 · 还能 {2} 杯 | Cup {0} of {1} · {2} more |
| `cc.status.brewer.done` | 好了：{0} 分，值 {1} | Done: {0} points, worth {1} |

> 干烧那条不另写文案：它复用上面的「缺什么」提示（B§3.4），机器照响、报告一句就够。

### 3.6 手册（四页，二十二条）

<!-- example-of: A§3 -->

> 手册里的时间与分数是 A 的照抄示例；改数值只改 A，这里跟着改。

**第 1 页 · 封面**

| 键 | zh | en |
|---|---|---|
| `cc.manual.about.1` | 咖啡工艺 | Coffee Craft |
| `cc.manual.about.2` | 从一颗豆到一杯咖啡，中间只有三步。 | Three steps between a bean and a cup. |
| `cc.manual.about.3` | 搅拌机打浆 → 烘焙机定档 → 研磨机定细度与用量 → 咖啡机配水压杯。 | Blend the beans, roast the pulp, grind and dose it, then brew with water. |

**第 2 页 · 烘焙时间轴**

| 键 | zh | en |
|---|---|---|
| `cc.manual.roast.1` | 烘焙时间轴（一档） | Roast timeline (level 1) |
| `cc.manual.roast.2` | 脱水：0–10 s，绿灯，什么都不会变。 | Drying: 0–10 s, green. Nothing changes. |
| `cc.manual.roast.3` | 一爆：10–20 s，黄灯，爆音变密；结束得浅烘。 | First crack: 10–20 s, yellow, cracks quicken. Stop here for a light roast. |
| `cc.manual.roast.4` | 一爆尾声：20–30 s，橙灯；结束得中烘。 | Tailing first crack: 20–30 s, orange. Medium roast. |
| `cc.manual.roast.5` | 二爆：30–40 s，红灯，声音更闷；结束得深烘。 | Second crack: 30–40 s, red, duller cracks. Dark roast. |
| `cc.manual.roast.6` | 过了 40 s 就是焦的：红闪、自动结束。 | Past 40 s it burns: red flashing, the machine stops itself. |

**第 3 页 · 一杯值多少**

| 键 | zh | en |
|---|---|---|
| `cc.manual.score.1` | 一杯值多少，看三件事 | What a cup is worth |
| `cc.manual.score.2` | 研磨度：越接近该档的最佳值越好。 | Grind: closer to the right setting is better. |
| `cc.manual.score.3` | 剂量：浆量越准越好，差 2 ml 就掉一截。 | Dose: accuracy pays. Two millilitres off and the score drops. |
| `cc.manual.score.4` | 水质：96 % 以下开始扣分，80 % 以下不给做。 | Water: below 96 % costs points; below 80 % it will not brew. |
| `cc.manual.score.5` | 上层区偏爱浅烘，下层区偏爱深烘；中烘两边都不亏。 | Uptown pays for light, downtown pays for dark. Medium is safe everywhere. |

**第 4 页 · 三条提醒**

| 键 | zh | en |
|---|---|---|
| `cc.manual.chain.1` | 三条提醒 | Three things to remember |
| `cc.manual.chain.2` | 搅豆时别兑水：水留到咖啡机那一步加。 | Do not add water when blending. Save it for the brewer. |
| `cc.manual.chain.3` | 磨好的浆倒进别的瓶子，标签就没了——等于没磨。 | Pour ground pulp into another bottle and the tags are gone. |
| `cc.manual.chain.4` | 焦了也能卖，只是便宜。别把焦浆当废料倒掉。 | Burnt pulp still sells. Do not dump it. |

### 3.7 上架（网络升级）

| 键 | zh | en |
|---|---|---|
| `cc.upgrade.cc_roaster.title` | 咖啡烘焙机 | Coffee Roaster |
| `cc.upgrade.cc_roaster.subtitle` | 解锁咖啡工艺 | Unlocks Coffee Craft |
| `cc.upgrade.cc_grinder.title` | 咖啡研磨机 | Coffee Grinder |
| `cc.upgrade.cc_grinder.subtitle` | 需要烘焙机 | Needs the roaster |
| `cc.upgrade.cc_brewer.title` | 咖啡机 | Coffee Brewer |
| `cc.upgrade.cc_brewer.subtitle` | 需要研磨机 | Needs the grinder |

---

## 4. 长度与排版

### 4.1 上限（面板一行放得下，**待实测校准**）

| 位置 | 中文上限 | 英文上限 | 超了怎么办 |
|---|---|---|---|
| 按钮 | 6 字 | 12 字符 | 换词（「连续研磨」→ 5 字；en 用 `Continuous`） |
| 状态行 | 28 字 | 56 字符 | 拆两句或只报最要紧的那半句 |
| 读数行（`Status` 的右侧） | 二十二字 | 44 字符 | 减小数位（§4.2） |
| 机器 `desc`（上架面板） | 34 字/行 × 2 行 | 68 字符/行 × 2 行 | 删从句 |
| 手册正文一行 | 30 字 | 60 字符 | 拆成两条键 |

### 4.2 数字

- 体积一律 `{0:0.00} ml`（两位小数，`18.50 ml`）；百分比 `{0:0.##} %`（`98.4 %`，整数不带小数）；
  分数 `{0:0.#}`（`88` / `88.5`）；金额 `{0}`：只印数字，不加千分位（和原版一致）。
- **数字与单位之间留一个空格**（`18.50 ml`、`98.4 %`、`12 s`）；中文里也一样。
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
| 浆 | 浆 / 咖啡浆 | pulp | mush、paste、slurry |
| 烘焙度 | 烘焙度（浅/中/深/焦） | roast / light·medium·dark·burnt | 档位（那是火力） |
| 火力档 | 火力 · N 档 | heat · level N | 温度、火候 |
| 研磨度 | 研磨度 · N | grind · N | 细度、目数 |
| 剂量 | 剂量（ml 浆） | dose | 用量、克数 |
| 浓度（浆占比） | 浆占比 | pulp share | 浓度（留给§4.3 的「浓度」= strength） |
| 浓度（一杯的） | 浓度 | strength | 浓度系数 |
| 萃取 | 萃取 | brew | 冲、泡 |
| 干烧 | 干烧 | dry run | 空转（那是研磨机） |
| 空转 | 空转 | dry spin | 干烧 |
| 件（成品计数） | 件 / 杯 | cup | 个、份（份是剂量） |
| 一批（连续） | 这批 · 第 n 杯 | batch · cup n | 轮 |

---

## 7. 落地清单（实现时照这个做）

1. 建 `mod/Localization/en.csv` + `zh.csv`，键取 §3 全表（**en 必须全**，zh 缺了不会报错）。
2. 加 `src/Text.cs`：`static string Get(string key, params object[] args) => ModHelper.GetLocalized(ModId, key, args);`
3. 面板/状态/按钮：**每次刷新时**取（`MachineryText` 重建或 `SetText`）。
4. 物品 `name` / `desc` / `flavor`：造物品时取一次（照原版 `LocHelper.GetLocalizedItem` 的时机）。
5. 液体 `displayName`：注册时取一次。
6. 机器上架：`AddNetworkUpgrade` 的 `title` / `description` / `subtitleLabel` 传闭包，不要传死字符串。
7. 手册：paper JSON 用 `loc` 字段（`PaperUI.ResolveText` 会自动走模组 CSV），**不要**把中文写进 `text`。
8. 切语言测一遍：面板（立即变）→ 物品名（重进存档）→ 液体名（重进游戏）→ 手册（立即变）。

---

## 8. 待你拍板（改这一节就行）

| # | 问题 | 现稿 | 备选 |
|---|---|---|---|
| 1 | 机器名要不要带「咖啡」前缀 | 咖啡烘焙机 / 咖啡研磨机 / 咖啡机 | 烘焙机 / 研磨机 / 咖啡机（更短，但上架列表里可能撞原版机器） |
| 2 | 成品叫「咖啡」还是「咖啡（成品）」 | 咖啡 | 一杯咖啡 / 成品咖啡 |
| 3 | 10 档研磨度的形容词 | 极粗…粉末级 | 只写数字（`3 · 细`），形容词只留 3 档 |
| 4 | 手册语气 | 第二人称、短句 | 说明书腔（「本机器用于……」） |
| 5 | 焦浆的提示要不要更狠 | 「焦了也能卖」 | 「糊了，但还能卖几个钱」 |
| 6 | 要不要加 `zh-Hans.csv` 别名 | 不加（跟 Pharmacy / 游戏一致用 `zh`） | 加一份，防 Unity locale 码是 `zh-Hans` |
