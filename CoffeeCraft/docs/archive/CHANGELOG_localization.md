<!-- archive: 历史存档，不进文档守卫；现值以 APPENDIX_C_localization.md 与 CSV 为准 -->
# 附录 C · 文案改动记录（v2–v18）

> **历史存档** — 2026-11-29 至 2026-11-30 期间每一轮文案改动的**逐条明细**（改前/改后对照、依据、连带影响）。
> 2026-12-01 从 [附录 C](../APPENDIX_C_localization.md) 的 §9 原样搬出，C 里只留一张索引表。
> **现值一律以 C 与 `mod/Localization/{zh,en}.csv` 为准**；本文件里的键名、数字都是当时的样子。

---

## 改动记录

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
