<!-- doc: level=L2 code=R authority="烘焙机：槽位、流程、状态机、面板、产物" -->
# 烘焙机 `cc_roaster` · 详细设定

> **L2 · 「怎么做」** — 烘焙机：槽位、流程、状态机、面板、产物
> 时间轴与常量走 [A](APPENDIX_A_balance.md)，爆音参数走 [D](APPENDIX_D_art_audio.md)。

> 把 R§1 和 [APPENDIX_A_balance.md](APPENDIX_A_balance.md) 里跟烘焙机有关的全部内容摊平在一处。
> 只写烘焙机，不含研磨机 / 咖啡机。**标 ⚙ 的是可调旋钮，标 ❓ 的是还没定。**
> 2026-11-29：§10 的十一条已由你拍板，写进正文；同日拍板**面板全部用原版机器控件**（§7 已重写，自绘白灯作废）。

---

## 1. 身份与基本参数

| 项 | 值 | 来源 |
|---|---|---|
| ID | `cc_roaster` | R§1 |
| 名称 | 咖啡烘焙机 / Coffee Roaster | 文案见附录 C（待写） |
| 尺寸 | 3×4 格 | D§1（像素与判格） |
| 类型 | `MACHINE` | P§3 |
| 贴图 | `Textures/Items/cc_roaster.png` | D§3.3（16 色、alpha、画法） |
| 解锁价 | — | A§2.2 |
| 升级前置 | 水处理（网络升级链第 1 台） | P§10 |
| 耗电 | — | A§2.2 |
| 耗时 | `RoastSeconds`（可提前结束） | A§7.1 |
| 防误判 | `MODULE_UPGRADE_STAGE_INT = 2` | A§2.2 |

---

## 2. 槽位

| 槽位 | 收什么 | 说明 |
|---|---|---|
| 浆瓶 | 1 格容器槽，收含 `coffee_mush` 或 `cc_*` 的瓶子 | 与蒸发器同款 `SetupWaterSlot`，认 `LIQUID_CONTAINER_TAG` |
| 化学模块仓 | 4×4 网格，只收 `MODULE_TYPE_CHEM` | 原版加热板同款；插进去就 `SetModuleStuck`（A§2.3） |
| 电池 | 1 格 | `MachineHelper.SetupBatterySlot` |

槽位序号（`GetBodyStorage` 的下标，别搞错）：**0 电池 / 1 化学模块仓 / 2 浆瓶**。
电池必须留在 0 号——`MachineHelper.GetBatterySlot` 硬编码读 0 号。

- **只有一个容器槽（2026-11-29 拍板）**：烘焙是**原地换相**——把瓶里的 `coffee_mush` 换成等体积的 `cc_*`，
  其余液体一个不动。体积不变，所以结果直接装得回同一个瓶子，**不需要第二个瓶子**。
- **不销毁任何东西**：水、脂肪、蛋白质、咖啡因、物理杂质在烘焙后仍原样留在瓶里。它们是生豆自己的成分
  （`ChemicalCompositionHelper.SetCoffeeBeanComposition`），烘焙只改「浆」这一相。
- 后续由研磨机**只取 `cc_*` 那一相**，其余留在原料瓶当废液（G§3.1 / G§5.3）。
- **烘焙中锁槽**：容器槽和电池槽在烘焙期间不可取出/拖走，结束（含作废）后解锁。

---

## 3. 流程

### 3.1 开始条件

同时满足才能按「开始」：

1. 浆瓶格有瓶，且瓶里 `coffee_mush` + 已有 `cc_*` 的合计体积 > 0（**回炉再烘**也走这一条）；
2. 电池电量 ≥ 12；
3. 当前没有在烘焙。

### 3.2 进行中

- 从 0 开始记现实秒 `t`，由**自建时钟**每帧推进（§3.5）；**游戏没有全局暂停**，`t` 不会停，关掉窗口也继续。
- 面板/进度条每帧刷新。
- 按 §4 的时间轴切灯、放爆音、放底噪。
- 中途「结束」按钮 = **立即按当前 `t` 判定档位**（不是作废、不是暂停）。

### 3.3 判定（结束时取进度 `p = t / 总时长`）

判定按进度 `p = t / 总时长`（一档的秒数见 A§3.1，十档见 A§3.3）：

- `p < 0.25` → 什么都不发生（浆原样退回）
- `0.25 ≤ p < 0.50` → `cc_light`
- `0.50 ≤ p < 0.75` → `cc_medium`
- `0.75 ≤ p < 1 − s` → `cc_dark`
- `p ≥ 1 − s` → `cc_burnt`，自动结束

边界归属「左闭右开」：恰好 `p = 0.25` 算浅烘。

### 3.3.1 换相怎么算（全模组唯一一处改液体种类的地方）

```text
V = 瓶里 coffee_mush 的量 + 所有 cc_* 的量
把 coffee_mush 与全部 cc_* 归零 → 写入 V 的 cc_<新档>
其余液体（水 / fat / protein / caffeine / physical_contaminant / 溶剂水…）一个不动
```

- **体积守恒**：V 进、V 出，所以同一个瓶子一定装得下，不存在「成品瓶放不下」。
- **回炉**：`coffee_mush` 和已有的 `cc_*` 会合并成同一档，所以「浅烘再烘成深烘」是合法操作；
  但 `< 10 s` 结束什么都不改，所以**烘不回去**。
- **混合瓶**：瓶里同时有 `coffee_mush` 和一种熟浆时，`V` 是两者之和，出瓶时**全部**变成目标档——
  不会「生的烘成熟、熟的留原样」各占一半。
- **焦浆也能救回来**：`cc_burnt` 和别的熟浆一样被归零重写，所以「焦 → 浅」也合法；
  代价是照常扣电、照常占一炉时间，不给折扣也不保底（K-74）。
- 一瓶里永远不会出现两种 `cc_*` —— 研磨机的「恰好一种 `cc_*`」判据因此总能满足（G§3.1）。

### 3.4 存档 / 退出

中途存档或退出 → 本次作废：浆原样留在那个瓶里（不换相），不留状态（R§1）。

### 3.5 时间驱动（自建时钟）

**这是整个模组唯一「不是原版机制」的地方，必须单独说清楚。**

原版机器只有两种时间源（已逐条核对）：

| 机制 | 频率 | 谁在用 |
|---|---|---|
| `onCycleEndSlotItemFunc` | **一天一次**（`PlayerStore.EndNight` 的夜间流程；早/晚三批 `:1707`/`:1760`/`:1765`） | 熔炉 `MachineFurnace.Furnace`、水培机 `MachineHydroponic.Hydroponic`、打印机 `MachinePrinter.Printer`、冰箱、蒸馏台 |
| `onOneSecondItemFunc` | 1 秒一次（`EmporiumEntry.Update` 累加 `oneSecondTimer`，`EmporiumEntry.Update`） | 容器温度 `ChemicalHelper.InitContainerTempFunction`、冰箱、加热板、成型机状态文字 |

**原版没有每帧回调**，官方 `ModHook` 也只有关卡/场景级事件（`ModHook`）。
这个游戏的时间单位是「天」——原版熔炉是「今天放料、睡一觉出一块锭」。所以烘焙的一档时长是我们自己数出来的（`RoastSeconds`）：

| 项 | 做法 |
|---|---|
| 时钟 | mod 自建 `MonoBehaviour` + `DontDestroyOnLoad`（同类写法见 `CustomUIManager.Awake`、`ModHook.Awake`），`Update()` 里 `t += Time.deltaTime` |
| 驱动范围 | 只遍历**本模组正在烘焙的机器**（1–3 台），不碰全场物品 |
| 清理 | 机器被卖掉 / 拆走 / 读档时从列表剔除，每帧校验 `GameItem` 是否还存在 |
| 暂停 | **游戏没有全局暂停**（`timeScale` 只被 DOTween 局部改过，没人设 0），`t` 不会停；关掉窗口继续跑 |
| 降级 | 自建 tick 出问题时可退回 `onOneSecondItemFunc`（1 Hz 下 `RoastSeconds` 步，烘焙够用） |

**为什么不 Harmony patch `EmporiumEntry.Update`**：效果一样，但那要动原版类；自建 GameObject 一行不 patch，兼容性最好（E§5 的「与实时模组共存」也靠这个）。

**为什么不用原版的「一天一步」**：一档烘焙要几十步，按天算就是一炉要几十天，玩法直接消失。

---

## 4. 火力档位与时间轴

### 4.1 十档火力（玩家开局前选定）

**一档 = `RoastSeconds`**；每升一档，总时长在上档基础上除以 `HeatHalving`。
十档的总时长、每阶段秒数、爆音间隔起止见表 **A§3.3**——这里不重复。

> 十档是给「手速狂人 / 抖 M」的自我挑战，不给额外收益（见 §4.5）。十档整场 78 ms，等于按下去就结束——留作彩蛋即可。

### 4.2 缩放规则：两套边界

- **真实档位边界**（决定成品液体）：`0.25 / 0.50 / 0.75 / 1.00`，**十档都一样**。
- **显示边界**（决定灯色、阶段文字、爆音、以及**结束点**）：`0.25 − s / 0.50 − s / 0.75 − s / 1.00 − s`，其中 `s = 0.025 × (n − 1)`。四条同量平移，四段宽度仍是各 25%；最后一条既是「提示烘焦」也是机器的硬结束点。
- 一档时 `s = 0`，两套重合，与旧表完全一致。
- 火越高，显示越**超前**于真实档位——这就是高火力的代价（见 §4.5）。

### 4.3 选档方式

- 面板上放一个 **`MachinerySlider`（1–10 档，`SetSteps(10)` 吸附整数）**，旁边一个 `MachineryText` 读数
  「3 档 · 10.0 s」。默认 1 档；烘焙中 `SetDisabled(true)`，结束后可改。
- 滑条不再被否：早先否它的理由是没有读数，这里的读数是**独立的**文本控件，绑 `onChanged` 实时刷新。
- 档位记在机器标签上（`CC_HEAT_SETTING`），不是全局设置；两台烘焙机各记各的，存档跟着机器走。
- **档位上限由化学模块决定**（A§2.3）：没有模块只有 1–2 档，每插一个多 2 档，插满 4 个才到 10 档。
  滑条 `SetRange(1, 上限, 1)`，面板上另起一行写「化学模块 n / 4」「上限 m 档」。
- **烘焙中拔模块不影响这一炉**：一档的总时长在按下「开始」那一刻就算好了。
  而且模块插进去就上锁（`SetModuleStuck`），正常玩法下拔不出来——真要拔得用「模块抽取器·高级」。
- 模块数变少导致当前档位超过上限时，**就地降到上限**并写回 `CC_HEAT_SETTING`，不是报错。

### 4.4 一档的完整时间轴

> 时间与爆音间隔见 A§3.1；这里只写「阶段 → 灯 / 提示 / 音效 / 液体」的对应。

| 阶段 | 指示灯 | 面板提示 | 音效 | 成品液体 |
|---|---|---|---|---|
| 脱水 | 绿 | 脱水 | 无（只有底噪） | `coffee_mush`（原样退回） |
| 一爆·变密 | 黄 | 一爆 | `crack1_*`，间隔线性收紧 | `cc_light` |
| 一爆·转稀 | 橙 | 一爆尾声 | `crack1_*`，间隔线性放松 | `cc_medium` |
| 二爆 | 红 | 二爆 | `crack2_*`（更闷），间隔再收紧 | `cc_dark` |
| 超时 | 红闪 | 烘焦了 | 全停 | `cc_burnt` |

灯用原版四色 `IndicatorElement`，色值见 D§4.2；闪灯频率见 A§3.1。

### 4.5 高火力的代价（已定）

> 完整表（错位量、各档结束点、实际时长）在 A§3.2。

- **显示边界整体提前，真实档位不动**：高火力下你会「先听到二爆、后拿到深烘」。
- 结束点跟着显示走：面板一提示烘焦就停并出 `cc_burnt`，不再有「灯说焦了、豆子还是深烘」的空档。
- 十档是给你赌的：窗口窄到几乎按不住，这是有意的代价，让玩家有理由留在低档。

### 4.6 ❓ 高火力下的爆音

爆音颗粒的长度见 D§5；档位上去以后间隔缩到几十毫秒（A§3.1），颗粒会**叠成一片连续噪声**。

这其实是真实手感（火越猛，爆裂越连成轰鸣），但三个通道轮转会互相打断，需要定策略：

| 方案 | 做法 |
|---|---|
| **A. 加通道** | 按「同时可播放数 = ceil(颗粒时长 / 间隔)」动态开 `AudioSource`（三档约 5 个） |
| **B. 换素材** | 4 档以上切到一条「密集爆裂」循环（像底噪那样无缝），不再逐颗触发 |
| **C. 限密度** | 间隔设下限（如 60 ms），高火力靠音量/音高变化表达强度 |

> 我倾向 **B**：三档以下逐颗，四档以上切循环，听觉上「从噼啪变成轰鸣」，正好符合火力直觉。

---

## 5. 产物：4 种液体

### 5.1 液体字段（注册进 `Liquid.Liquids`，A§1.1）

| 字段 | `cc_light` | `cc_medium` | `cc_dark` | `cc_burnt` |
|---|---|---|---|---|
| 名称 zh / en | 浅烘咖啡浆 / Light-roast coffee pulp | 中烘 / Medium-roast | 深烘 / Dark-roast | 焦 / Burnt |
| `identifier` | `cc_light` | `cc_medium` | `cc_dark` | `cc_burnt` |
| `part` | `PART_CC_LIGHT` | `PART_CC_MEDIUM` | `PART_CC_DARK` | `PART_CC_BURNT` |
| `currentPart` | `CURRENT_PART_CC_LIGHT` | …`_MEDIUM` | …`_DARK` | …`_BURNT` |
| `color` ⚙ | `8a5a3b` | `4a2f38` | `2a1a16` | `14100e` |
| `particleSize` ⚙ | 200 | 200 | 200 | 200 |
| `euphoria` ⚙ | 1.0 | 0.9 | 0.8 | 0.3 |
| `baseMaxPurityFromMachine` ⚙ | 12 | 12 | 12 | 12 |
| `basePurifierRemoveAmount` ⚙ | 4000 | 4000 | 4000 | 4000 |
| `lethality` / `addictiveness` / `metabolismRatePerDay` | 0 / 0 / 0 | 同 | 同 | 同 |
| `boilingPoint` / `filterDurabilityUsage` / `filterVolumeRemoved` | 100 / 2 / 1000 | 同 | 同 | 同 |

> 中烘颜色 `4a2f38` 故意与原版 `coffee_mush` 相同（A§1.2）。

### 5.2 咖啡因

**不改，也不拿走。** 烘焙只把 `coffee_mush` 换成 `cc_*`，瓶里原本的 `caffeine`（一颗豆 4.4 ml）原样留着。
之后研磨机只取 `cc_*` 那一相，咖啡因跟其余成分一起留在原料瓶里当废液——杯子里的咖啡因由咖啡机按品质重新算
（B§4.3），不是从这颗豆继承的。

---

## 6. 音效

### 6.1 文件（已落盘，`mod/Sounds/`）

| 文件 | 时长 | 峰值 | 频谱重心 | 用途 |
|---|---|---|---|---|
| `crack1_a.wav` | 105 ms | −3 dB | 2106 Hz | 一爆·单颗 |
| `crack1_b.wav` | 205 ms | −3 dB | 3015 Hz | 一爆·双颗（间隙 45 ms） |
| `crack1_c.wav` | 298 ms | −3 dB | 2427 Hz | 一爆·三颗（28/55 ms） |
| `crack2_a.wav` | 127 ms | −6 dB | 665 Hz | 二爆·单颗 |
| `crack2_b.wav` | 274 ms | −6 dB | 698 Hz | 二爆·双颗 |
| `roast_done.wav` | 750 ms | −6 dB | 1738 Hz | 结束三连音（G5/B5/E6） |
| `roaster_run.wav` | 2.00 s 循环 | RMS −28 dBFS | — | 机器运转底噪（用户自录音，53 Hz 电机线） |

### 6.2 调度规则（A§3 ⚙）

| 参数 | 值 |
|---|---|
| 抖动量 | ±20%（每个间隔随机浮动，避免机关枪感） |
| 一爆音量 | 0.7 |
| 二爆音量 | 0.5 |
| 完成提示音量 | 0.6 |
| 变体选择 | 三个 `crack1` / 两个 `crack2` 随机 |

**烘焦**：完成提示音压低一档（0.4），配合红闪与一次性文案。

### 6.3 播放通道

`ModHelper.PlaySound` 只有一个共享 `AudioSource`（`AudioManager.Play`），0.3 s 的爆音配 0.25 s 间隔会互相打断。
→ 爆音自建 3 个 `AudioSource` 轮转；底噪单独一个 `AudioSource`（`loop = true`）。

**多台同时烘焙**：每台各有自己的爆音源；**底噪全局只播一条**，跟随最近开始的那台，它结束时停。

---

## 7. 面板

**2026-11-29 拍板：全部用原版机器控件**（不做 CustomUI 浮窗）。原版自带一整套 `PixelElement` 控件，
机器窗口 `MachineHelper.Panel(label, content)` 直接收：

| 控件 | 类型 | 内容 |
|---|---|---|
| 标题 | `MachineryText` | 咖啡烘焙机 |
| 化学模块仓 | `GameGridInventory(4,4)` 单独一块 `MachineHelper.Panel(label, bay, "module")` | 只收 `MODULE_TYPE_CHEM`；槽位序号 1 |
| 化学模块 | `MachineryText` | 「化学模块 n / 4」（n 变就重算，`onSlotAddItemEndFunc` 里刷） |
| 火力上限 | `MachineryText` | 「上限 m 档」，跟着模块数走（A§2.3） |
| 火力 | `MachinerySlider`（1–上限，step 1）+ `MachineryText` 读数 | 默认 1；读数「1 档 · `RoastSeconds`」；烘焙中 `SetDisabled(true)` |
| 进度条 | `MachineryProgressBar.SetValue(0–1)` | 档位无关 |
| 指示灯 ×4 | `IndicatorElement` ×4 | 绿 / 黄 / 橙 / 红，当前档 `Light()`、其余 `Dark()` |
| 阶段文字 | `MachineryText` | 脱水 / 一爆 / 一爆尾声 / 二爆 / 烘焦了 |
| 剩余时间 | `MachineryText.Status("剩余", "12.34 s")` | 保留 2 位小数（三档以上 1 位不够看） |
| 开始 | `MachineryButton` | 条件不满足时 `SetDisabled(true)` + `SetDescription` 说明缺什么 |
| 结束 | `MachineryButton` | 烘焙中才可用 |

**灯**：`IndicatorElement`（`IndicatorElement.IndicatorColor`）本来就是四色灯，`Light()/Dark()` 两态，
自带 `indicator_frame` 边框（同文件 `:144`）。**自绘 8×8 白灯 + `SetImageColor` 那条作废，`cc_lamp.png` 不用画了。**
原版别的四色灯素材（`indicator_green/orange/red` 等）也都不需要了。

**为什么滑条这次能用**：早先否掉滑条是因为「没有读数」——这里的读数是另一个 `MachineryText`，
绑滑条 `onChanged` 实时刷新，读数和滑条是两件东西，那个坑就填了。

**「阶段文字」那一行兼作状态行**：烘焙中显示阶段名（脱水 / 一爆 / 一爆尾声 / 二爆），其余时候显示
结果（完成：浅烘咖啡浆）或卡点（浆瓶内无可用浆）。C 里没有单独的状态行键，`cc.status.roaster.*` 四个键
就落在这一行（K-73）。面板上的读数一律关掉控件的自动大写，否则「40.0 s」会渲染成「40.0 S」（E§8.1）。

控件都是 C# 对象引用，没有 id 前缀，也没有窗口尺寸要定。详见 G§7.1。

---

## 8. 数值常量

全部见 A§7.1（唯一的常量表）。本文件不重复数字：正文里凡是常量都写符号名。

---

## 9. 已解决的不一致（2026-11-29）

全部条目在 [K](DECISIONS.md)：**K-01 – K-03**（1.1 烘焙机 · 已解决的不一致）。本节不再重复内容。

## 10. 已拍板的十三条（2026-11-29）

全部条目在 [K](DECISIONS.md)：**K-04 – K-16**（1.2 烘焙机 · 已拍板）。本节不再重复内容。
