<!-- doc: level=L3 code=F authority="测试用例与验收期望值" -->
<!-- 数字账: scripts/verify_prices.py -->
# 附录 F · 测试与验收

> **L3 ·「多少 / 为什么」** — 这一份写「怎么验证做对了」。期望值是从 A 抄来的，**冲突时以 A 为准**。
> 后面还要补：分阶段冒烟、边界用例（倒空 / 混液 / 满瓶 / 读档 / 卸载 / 多机并发）、调试手段。

<!-- example-of: A§5 -->

## 1. 游戏内验收清单

<!-- example-of: A§5 -->

> 本节数字是 A 的照抄示例。


1. 原版咖啡豆显示为青绿色，仍能种、仍能卖 28。
2. 豆 + 水进原版搅拌机 → 得到一瓶**含约 26 ml 咖啡浆**的混合液（另有脂肪/蛋白/咖啡因/杂质）。
3. 烘焙机：唯一的容器槽里放浆瓶 → 按「烘焙」→ 开始 → 绿灯无声；10 s 起黄灯 + 零星爆音。
4. 10–20 s 结束 → 液体换成 `cc_light`；20–30 s → `cc_medium`；30–40 s → `cc_dark`；40 s 不动 → 换 `cc_burnt` 并提示失败。
5. 0–10 s 结束 → **什么都不换**，瓶里还是 `coffee_mush`（等于没烘，仍可喝/可卖）。
6. 烘焙中存档退出 → 浆还在槽里、相没换、无残留状态。
7. 研磨机：研磨度 3 + 8.20 s → 搬 41 ml 内容物、其中浆 18.5 ml，瓶上 `CC_GRIND=3`，瓶名显示「浅烘咖啡浆 · 研磨 3」。
8. 原料只剩 10 ml 内容物时设 11.00 s → 只搬 10 ml 并提示不足；连续模式磨到读数 18.50 ml 按「停止」→ 出 18.50 ml 浆并写标签。
9. 咖啡机：18.5 ml 浅烘浆 + 研磨度 3 + **93 ml** 纯水 → 一件 Q≈100 的咖啡成品，物品价值约 222（自检用的纯 `cc_light` 瓶没有咖啡因，同样条件只有 **205**）；换脏水 Q 与价值明显下降。
10. 卖给上层顾客时浅烘 +30%、深烘 −30%；下层顾客相反；中烘都不变。
11. 咖啡成品能喝，喝后有效果（咖啡因/少量精力）。
12. 手册双击能读，写的时间轴/评分与实际一致。
13. 咖啡机收未研磨的浆 → 照样出杯，Q = 18，卖 40（上层 52 / 下层 28）。
14. 磨好的浆倒进另一个瓶子 → 两端 `CC_GRIND` 与自定义名称都清掉，再萃取掉到 40。
15. 研磨机空载（左槽没瓶 / 空瓶 / 不是浆）按启动 → 只播空转音、1.50 s 后自动复位，不扣电、不出浆。
16. 烘焙机**不插化学模块** → 火力滑条只能拨到 2 档；插满 4 个 → 能拨到 10 档（A§2.3）。
17. 研磨机 **0 个化学模块** → 研磨度滑条、四个剂量键、连续键**都不在**（不是灰着，K-121）；读数仍是「5 · 细」「8.00 s → 24 ml」。插 1 个 → 滑条出现；2 个 → 读数有值；3 个 → 剂量键出现；4 个 → 连续键出现。
18. 咖啡机 **0 个模块** → 剂量四键、水量四键、连续键**都不在**，只剩「18.50 ml · 每杯」「90 ml」两行读数；**1 个** → 剂量键出现；**2 个** → 水量键出现；**3 个** → 预估有值；**4 个** → 连续键出现。
    这两条还有个入口提示：0 个模块时悬停机器本身 → 红字最后一行写「需 1 个化学模块：…」（研磨）/「需 1 个化学模块：剂量」（咖啡），插满 4 个就不写。
19. 把化学模块插进去之后**拔不出来**（拖它会提示"卡住"，要「模块抽取器·高级」）——这是原版规矩，不是 bug。
20. **浆与浆之间只能往上转化**（R§3.3.2）：生浆能烘成任意档；浅 → 中/深/焦；中 → 深/焦；深 → 焦；
    焦浆照常能按开始，出来还是焦（面板先提示「焦浆再烘也不会变」）；
    把深烘浆只烤到 30 % → 状态行写「没有变化：还是深烘咖啡浆」，瓶里仍是 20 ml 深烘（不会掉回浅烘）。

21. **悬停机器**（背包或地上）→ 提示框里有两三行红字：烘焙机「耗电 12 / 炉」「上限 N 档」；研磨机「耗电 8 / 次」
    「单次最多 55.0 ml」「需要 1 个化学模块」（插了模块后这行消失）。插满模块再悬停 → 上限变成 10 档（E§8.3）。
22. **起始专精「咖啡师」**：新游戏专精栏里多一张卡，标题/正文/三条清单/右上标签都是**正常文字**（不是 `cc.scenario.barista.*`）；
    选它开局 → 现金 350（默认 600 减 250）、周租 240；店里地上有烘焙机 / 研磨机 / 咖啡机 / 原版搅拌机 / **原版水培机**（各 100 电，
    水培机水槽已灌水）、咖啡工艺手册、水培指南、一盒营养片、6 颗生豆、**2 瓶灌满的基础水**（各 750 ml，
    鼠标悬停显示 `750 / 750`，不是 `0 / 750`）。A§7.5 / K-109。
23. **读档不丢成品贴图**：萃取一杯 → 存档 → 退回主菜单 → 读档，成品图标仍是咖啡杯（不是空白/`unknown`），
    工具提示第一行没有红字「（未拥有）」；再把那杯卖给顾客，区域加价行照常出现。E§4 / K-110。
    旧档里已经变空白的杯子，读档时会被 `onLoaded` 自动修好。

> **哪几条 AI 能自己断言**：第 3–6 条与第 20 条的「档位 + 体积 + 水不动 + 方向表」由「自检：烘焙机」（§3）覆盖；
> 灯色、爆音密度、手感只能人看。

---

## 2. M0 冒烟：技术验证机 `cc_probe`

`cc_probe` 是一台**只从调试菜单生成**的机器（`ModHelper.AddDebugFunction`，分类 `Spawn`，
名字就是「技术验证机」）。它不上架、不进配方、没有网络升级——它的全部意义是**在三台真机器写出来之前，
先把「这套结构能不能跑」证掉**（P§9 的 M0 那几条）。R§2 的「烘焙中锁槽」也在这里先试。

一次完整冒烟 = 下面八步，全过才进 M1：

| # | 操作 | 该看到什么 | 对应哪条风险 |
|---|---|---|---|
| 1 | 调试菜单 → Spawn → 技术验证机 | 玩家背包里出现一台机器，名字/一行说明/灰斜体风味都在；能摆到地上、能双开窗口 | 物品注册、`MACHINE` 类型、工具提示三段 |
| 2 | 窗口里放：左槽一只装液体的瓶、右槽一只空瓶、电池槽一块有电的电池 | 面板上的「左 X ml · 右 Y ml」跟着槽位立刻变；电池进了以后按钮从灰变亮 | 多容器槽 + 电池槽、`GetBodyStorage` 的槽位序号（电池必须是 0 号） |
| 3 | 往**化学模块仓**里塞 `chem_module`，塞满 4 个 | 计数行从「化学模块 0 / 4」走到 4 / 4；每个模块塞进去就拔不出来（`MODULE_STUCK_TAG`） | `MachineBlender.SetupChemModuleGrid` 真的挂上了、模块计数读的是 1 号仓 |
| 4 | 按「转移」 | 进度条从空走到满；走的过程中两只瓶子和电池**都拔不下来** | 自建时钟驱动面板每帧刷新、`LockInv()` 锁槽 |
| 5 | 进度条走完 | 左瓶少掉的那部分**恰好**出现在右瓶里；右瓶贴图/颜色跟着变；状态行留一句「已转移 X ml」 | `TransferLiquid` 的实际行为、体积换算（0.001 ml 与浮点 ml 只在一处换） |
| 6 | 换瓶子（拿走或换一只） | 状态行那句「已转移」消失，回到「待机」或新的卡点提示 | 状态行优先级：动作结果 > 卡点 > 待机 |
| 7 | 右槽已经满了 / 左槽空瓶 / 没电池 / 电池没电 | 按钮变灰，悬停说明写清缺哪一项；状态行同时说同一件事 | `MachineryButton.SetDisabled` + `SetDescription` 的用法 |
| 8 | 存档 → 读档 → 再开窗口 | 模块还在仓里，计数行还是满的；机器没有残留的计时或锁 | 模块跟着存档走、读档重置运行态 |

**第 1–3 步之外的拖放，AI 做不了**：Windows 侧合成的鼠标拖拽在 Unity 里不生效（drag 与「点一下拿起」
两条路都试过，槽位始终是空的）。所以 **AI 复跑走 §2.1 的自检**，人手验证走上面这张表。

### 2.1 一键自检（AI 与回归都走这条）

调试菜单 → Spawn → **自检：技术验证机**。它由游戏自己的代码造物品、放槽位、按「转移」、两秒后对答案，
把 `bottled_water`（750 ml，先灌满纯水）搬进 `mini_bottle`（250 ml），所以**期望值是算得出来的**：
右瓶正好 250.0 ml 满、左瓶剩 500.0 ml，两个槽跑完要解锁。

结果写进 `ModData/harness_coffee-craft/selftest.txt`（路径也打进日志）。**目录名不是 modId 原样——点被换成了下划线**，所以别拼路径，按 `ModData/*/selftest.txt` 找最新的那份（`scripts/test-m0.ps1` 就是这么做的）。一份通过的报告长这样（`modules` 的两个数字跟着 `Balance.ModuleSlots` 走，改了仓的大小就跟着变）：

```text
cc_probe selftest @ 2026-11-29 22:41:07
spawn       ok     cc_probe
fill        ok     left=750.0 ml, right=0.0 ml (empty expected)
place       ok     battery=ok module=ok left=ok right=ok
modules     ok     count=4 (expected 4)
module lock ok     all 4 modules carry MODULE_STUCK_TAG
battery     ok     energy=100
start       ok     running, slots locked=left+right
elapsed     ok     2.01 s
after       ok     left=500.0 ml, right=250.0 ml
unlock      ok     both slots unlocked after the run
RESULT       PASS
```

任何一行 `FAIL` 都带期望值，照着数字就能定位是单位换算、槽位序号还是锁没解开。

`modules` 行报的是**封顶后**的有效数：仓里被强塞到 4 个以上时（连点两次自检就会，`UncheckedAccept` 绕过格子碰撞）显示 4，后面跟一段 `raw=7 (capped)`，日志里另有一行 `module bay overflow`。**看到 `capped` 不用慌**，那是测试自己造的，重新生成一台机器就干净了。

**第 5 步要看的日志**（控制台一律英文）：

```text
[CoffeeCraft] probe start: left=<内部单位> room=<内部单位>
[CoffeeCraft] probe done: moved=<内部单位> (<ml> ml), left now=..., right now=...
```

`moved` 与「左瓶减少量」对不上就是单位换算出错（A§0 那张表），别往下走。

### 2.2 烘焙机自检的报告长什么样

「自检：烘焙机」灌 **20 ml 生浆 + 100 ml 水**、插 2 个模块、把火力拨到 5 档（一炉 2.5 s），连跑**十炉**：
前四炉从生浆走到四档，后面测 R§3.3.2 的转化方向（中→深、深 30 % 不变、混合瓶合并、生浆与熟浆不足 25 % 原样退回、
焦瓶照常烘、焦+生合并成焦）。每炉都对四件事：只有期望的那一种浆、浆合计仍是 20 ml、水仍是 100 ml、`CC_ROAST` 对得上。
带 `refill` 的行是自检在换炉前把瓶子重灌成新的输入（真实玩家靠拖瓶子，测试只能改标签）；每炉前还会把电池充满
（一炉扣 12，十炉会超过一块电池）。一份通过的报告：

```text
cc_roaster selftest @ 2026-11-29 23:51:28
spawn       ok     cc_roaster
fill        ok     coffee_mush=20.0 ml, water=100.0 ml (expected 20 + 100)
place       ok     battery=ok bottle=ok
modules     ok     count=2 (expected 2)
heat        ok     5 (cap 6, total 2.5 s)
case mush->light ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case mush->light tag ok     CC_ROAST=0
case mush->medium ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case mush->medium tag ok     CC_ROAST=1
case mush->dark ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case mush->dark tag ok     CC_ROAST=2
case mush->burnt ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case mush->burnt tag ok     CC_ROAST=3
refill cc_medium ok     20.0 ml pulp, 1 phase(s)
case medium->dark ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case medium->dark tag ok     CC_ROAST=2
refill cc_dark ok     20.0 ml pulp, 1 phase(s)
case dark->dark ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case dark->dark tag ok     CC_ROAST=2
refill cc_light ok     20.0 ml pulp, 2 phase(s)
case mixed->medium ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case mixed->medium tag ok     CC_ROAST=1
refill coffee_mush ok     20.0 ml pulp, 1 phase(s)
case mush->noop ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case mush->noop tag ok     CC_ROAST=-1
refill cc_dark ok     20.0 ml pulp, 1 phase(s)
case dark->noop ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case dark->noop tag ok     CC_ROAST=2
refill cc_burnt ok     20.0 ml pulp, 1 phase(s)
case burnt->burnt ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case burnt->burnt tag ok     CC_ROAST=3
refill cc_burnt ok     20.0 ml pulp, 2 phase(s)
case mix-burnt->burnt ok     ok 20.0 ml of it, no other pulp, pulp total 20.0 ml, water 100.0 ml kept
case mix-burnt->burnt tag ok     CC_ROAST=3
RESULT       PASS
```

读这份报告只需要看这五处：

| 看哪 | 说明 |
|---|---|
| `water ... kept` | 每炉都必须还是 100.0 ml。变了就是换相时误动了别的液体的标签（R§2） |
| `dark->dark` | 只烤到 31 %（时间只够浅烘），但地板是深烘 → **仍是 `cc_dark`**：回炉不会掉档（R§3.3.2 第 1 条） |
| `refill ... 2 phase(s)` | 混合瓶确实灌进了两种浆，接着那炉 `mixed->medium` 仍只出一种——合并生效 |
| `mush->noop` / `dark->noop` | `p < 0.25` 什么都不改：一个还是生浆（`CC_ROAST=-1`）、一个还是深烘（`CC_ROAST=2`） |
| `burnt->burnt` / `mix-burnt->burnt` | 焦浆照样能按开始（没被拦），出来还是焦；`refill ... 2 phase(s)` 那炉是「焦 + 生」，烘完整瓶合并成焦 |

`mush->burnt` 与 `dark->dark` 这两炉最容易看出回归：前者要是停在 80 % 而不是自动结束，说明自动结束点没跟着 `1 − s`；
后者要是变成 `cc_light`，说明地板 `max(时间档, 现有档)` 被删了。

### 2.3 研磨机自检的报告长什么样

「自检：研磨机」插 1 个化学模块（解锁连续模式）、研磨度 5、一瓶 `cc_medium 27 ml + 水 33 ml`，
按 G§3.4 的分界线把各种情形都走一遍：真磨（等比 + 标签 + 扣电 + 锁槽）、原料不足、**往已有浆的瓶里接着磨**（K-80）、空转、混液、剂量 0、连续模式、除不尽的组合、连续磨到见底。
结果写 `grindselftest.txt`：

```text
cc_grinder selftest @ 2026-11-30 12:12:35
spawn       ok     cc_grinder
place       ok     battery=ok source=ok target=ok
modules     ok     count=1 (expected 1) bay=ok
grind       ok     5 (expected 5)
case preset ok     source=cc_medium 27 + water 33, dose=4.00 s
case preset lock ok     source=ok target=ok (both must be locked while grinding)
case preset ok     dose moved 9.0 ml pulp (expected 9.0), source left 40.0 ml (expected 40.0)
case preset tag ok     CC_GRIND=5 name=中烘咖啡浆 · 研磨 5
case preset power ok     drew 8.0 (expected 8)
case short  ok     source=cc_dark 6 + water 4 (10 ml), dose=8.00 s (40 ml planned)
case short  ok     moved 6.0 ml pulp (expected 6.0), source left 0.0 ml (expected 0)
case topup  ok     target already holds 6.0 ml, source=cc_light 10 + water 10, dose=2.00 s, grind=8
case topup  ok     target pulp=11.0 ml (expected 11.0), CC_GRIND=8 (expected 8), name=-
case idle   ok     source=water 20 ml, no pulp
case idle no-lock ok     source slot locked=False
case idle   ok     ran 1.52 s, target pulp=0, energy 0.00 (expected 0)
case mixed  ok     source=cc_light 5 + cc_dark 5
case mixed  ok     target pulp=0, source keeps both kinds
case zero dose ok     dose=0.00 Problem()=剂量为 0
case continuous ok     on=True (module count=1)
case continuous runs ok     moved 6.1 ml content in 1.22 s (expected about 6.0)
case continuous stop ok     pulp=3.6 ml, share=0.60 (expected 0.60)
case odd    ok     source=cc_medium 100 + water 23.8 (123.8 ml), dose=4.90 s
case odd    ok     moved 19.8 ml pulp (expected 19.79), stopped in 4.91 s
case cont-empty ok     source=cc_light 3 + water 2 (5 ml), continuous on
case cont-empty ok     moved 3.0 ml pulp (expected 3.0), source left 0.0 ml
RESULT       PASS
```

三处最容易看出回归的读数：

| 看哪 | 说明 |
|---|---|
| `case preset` 的两个数 | 搬 20 ml 内容物、其中浆 **9.0**（= 20 × 浆占比，比例见 A§6），原料剩 **40.0**。浆对但内容物不对 = 比例算错；两个都不对 = 剂量算错（`dose × 5`） |
| 瓶名 | 必须是「中烘咖啡浆 · 研磨 5」——浆量不再写标签，名字是玩家唯一能直接看到的档位 |
| `case idle` 的 `energy 0.00` 与 `locked=False` | 空转不扣电、不锁槽是 G§3.4 的明确要求；扣了电或锁了槽说明空转走了真磨的分支 |
| `case topup` | 右槽不要求空瓶（K-80）：旧浆 6.0 + 本次 5.0 = **11.0**，标签只记最近一次——`CC_GRIND` 必须是 **8**。这一例的目标瓶里是两种烘度（cc_dark 6 + cc_light 5），按「混浆不写名」规则 `name` 必须是 **`-`**；因此它**不**用来验证名字刷新（见下条待补） |

`case short` 若报 `moved 6.0` 但 `source left` 不是 0，说明「搬到底即停」的条件没写；
`case continuous stop` 的 `share` 若不是 0.60，说明连续模式的等比搬运被写成了「只搬浆」。

> **待补的覆盖（2026-11-30 记录）**：现有用例只验证了「第一次磨完写名字」（`case preset tag`）。
> 「往同种浆的瓶里续磨、名字应刷成新档位」没有用例——`case topup` 是混浆场景，名字被按规则清空。
> 补法：加一例目标瓶先装 `cc_dark`、源瓶也是 `cc_dark`，续磨后断言名字为「深烘咖啡浆 · 研磨 N」。

`case odd` 是**回归用例**：100 : 23.8 这种除不尽的组合，逐相取整后累计量永远差几个 0.001 ml。
它的 `stopped in 4.9x s` 就是断言——**要是这一行等不到，研磨机会一直转**（K-79）。
`case cont-empty` 验的是连续模式自己会在原料见底时停（同一套容差）。

---


### 2.4 咖啡机自检的报告长什么样

调试菜单 → Spawn → **自检：咖啡机**，报告写到 `ModData/harness_coffee-craft/brewselftest.txt`。
用例与期望（浅烘 40 ml + 研磨 3 + 纯水 100 ml，2 个化学模块；单杯那组用 **93 ml** 水，连续那组补到 300 ml）：

> 下面这段代码块是 **2026-11-30 那次真实报告**，留作格式参照——里面的 `222` / `70.0` / `30.00` 是 30 ml 时代的旧数，
> 现行期望值看再下面的表（K-105/106 之后）。

```
spawn       ok     cc_brewer
place       ok     battery=ok pulp=ok water=ok modules=ok
modules     ok     count=2 (expected 2)
fill        ok     pulp=40.0 ml grind=3, water=100.0 ml
case math   ok     ... Q=100.0 price=222 (expected 100 / 222)
case unground ok   Q=18.0 (expected about 18)
case single ok     cups=1 Q=100 roast=0 value=222
case owned  ok     IS_OWNED_TAG=True
case single drain ok  pulp=21.5 ml (expected 21.5), water=70.0 ml (expected 70.0)
case continuous ok     on=True (module count=2)
case continuous cups ok  cups=2 in output=2 (expected 2)
case dirty  ok     Problem()=水质过低（50 %） (expected a dirty-water lock)
RESULT      PASS
```

三个最容易看出回归的读数：

| 看哪 | 说明 |
|---|---|
| `case single drain` | 浆扣 **18.50**、水扣 **93.00**，扣完必须正好剩 21.5 / 7.0。扣多了说明等比舀出没按 `d ÷ share` 算 |
| `case single` 的 `Q` / `value` | 完美浅烘必须是 **100 / 205**——自检那瓶是纯 `cc_light`、**不含咖啡因**，只算植物质；带咖啡因的真杯才是 222。掉分多半是 s2 用了按钮值而不是**实际萃出** |
| `case owned` | 必须是 `True`。变 `False` 说明工厂漏了 `GeneralHelper.SetItemOwned`，工具提示会挂「（未拥有）」 |
| `case dirty` | 水占 50 % 时必须锁按钮（`Problem()` 非空），不能只是扣分 |

### 2.5 区域加价（手工，2026-11-30 实测）

同一杯**浅烘**（基础价 179）分别拿给两个区的顾客：

| 顾客 | 「市场与商人」明细 | 系数 | 总计 |
|---|---|---|---|
| 上层区私人厨师 | 零售加价 +15 %、小费 +15 %、**地区口味 +30 %** | 1.60 | **286** |
| 下层区顾客 | 零售加价 +15 %、**地区口味 −30 %** | 0.85 | **152** |

日志应有两行：

```
region: faction=FACTION_UPPER_LEVEL roast=0 -> 30 % on cc_coffee
region: faction=FACTION_LOWER_LEVEL roast=0 -> -30 % on cc_coffee
```

判读：明细里必须有独立的**「地区口味」**一行。若总价仍是 `179 × 1.30`（= 250）、明细只有
「零售加价 / 小费」，说明加价又挂回 `OnAddedToClientArea` 了——那条路拖秤时不触发（见 E§9）。

## 3. 调试手段

| 手段 | 怎么用 | 什么时候用 |
|---|---|---|
| 调试菜单 → Spawn → 技术验证机 | 生成一台测试机到玩家背包 | 每次改完机器骨架 |
| 调试菜单 → Spawn → **自检：技术验证机** | 一键跑完 M0 冒烟并写 `selftest.txt`（§2.1） | 每次改完机器骨架与模块仓，**AI 复跑也走这条** |
| 调试菜单 → Spawn → **自检：烘焙机** | 灌 20 ml 生浆 + 100 ml 水、插 2 个模块、5 档连跑**十炉**：四档、中→深、深 30 % 不变、混合瓶合并、生浆/熟浆不足 25 % 原样退回、焦瓶照常烘、焦+生合并成焦；每炉都对档位、浆体积、水、标签，写 `roastselftest.txt` | 每次改时间轴 / 换相 / 转化方向之后 |
| 调试菜单 → Spawn → **自检：研磨机** | 一瓶 `cc_medium 27 + 水 33` 磨 4.00 s：验等比搬运、标签与自定义名称、扣电 8、锁槽；再验原料不足、右槽不空、空转（不扣电不锁槽）、混液、剂量 0、连续模式按停结算，写 `grindselftest.txt` | 每次改搬运 / 标签 / 连续模式之后 |
| 日志里的 `postfix fired (n/3)` | 每个 Harmony 补丁在一局里**前三次无条件打一行**，之后只在真的清掉了标签时出声 | 确认补丁挂上了（玩家平时倒水不该刷屏） |
| 日志里的 `probe refused: <原因>` | 按钮被拒时把原因写进日志 | 面板说一套、日志说另一套时，以日志为准 |
| `scripts/check_strings.py` | 键集/占位符/长度/JSON 引用，改完文案就跑 | 每次动 CSV 或附录 C |

### 3.1 改完 DLL 怎么进游戏

游戏运行时 `Mods/CoffeeCraft/CoffeeCraftMod.dll` 被占用，直接覆盖会失败（报错是「请求的操作无法在使用用户映射区域打开的文件上执行」）。所以部署一律走脚本，不要手抄：

```bash
bash scripts/deploy-when-closed.sh          # 等游戏退出，然后构建 + 部署
bash scripts/deploy-when-closed.sh --now    # 游戏已关，立刻构建 + 部署
```

脚本每隔一小段时间查一次进程，DLL 还被占用就重试；构建与拷贝交给 `scripts/build.ps1`，成功时最后一行是 `deployed -> <目录>`。**它可以挂着当后台任务跑**，游戏一关就自动写入，不必人盯着。

只部署还不够：重编换了哈希，还得重签，进游戏才不会变回「未审核（已禁用）」。**整条链路（部署 + 重签 + 启动 + 判卷）用 §4 的 `scripts/test-m0.ps1`，别分两步手抄。**

**AI 能做什么、不能做什么**（2026-11-29 实测）：

| 能 | 不能 |
|---|---|
| 启动/关闭游戏、载入存档、开 `F9` 调试面板、点按钮 | 把物品**拖进**槽位（合成拖拽与「点一下拿起」都不生效） |
| 改完自动部署（挂着 §3.1 的脚本等游戏关，或 `--now` 立刻写） | 判断窗口缩放/字体在你的显示器上好不好看 |
| 读 `Player.log`、`mod-audit.log`、`selftest.txt` | 判断一个配方/价格是否「手感对」 |
| 用自检跑数值断言 | 走完需要连续手动操作的长流程 |

所以分工是：**AI 用自检跑可断言的部分，人手验证需要拖放与手感的步骤。**

---

## 4. 一次完整复跑（从构建到判卷）

改完代码到拿到 PASS/FAIL，机器那半边全在一条命令里：

```powershell
pwsh -File scripts/test-m0.ps1
```

| # | 谁 | 做什么 | 该看到 |
|---|---|---|---|
| 1 | 脚本 | 查进程：游戏开着就跳过部署（DLL 被占用，覆盖必失败） | `state    : game not running -> deploy` 或 `... game running -> skip ...` |
| 2 | 脚本 | `scripts/build.ps1` 构建 + 拷进 `Mods/CoffeeCraft` | `deployed -> <目录>` |
| 3 | 脚本 | 调 `tools/trust_local.py` 重签 | `trusted: harness.coffee-craft`（**这一步不能省**，见下） |
| 4 | 脚本 | 启动 `Probably Stolen.exe`（`-ViaSteam` 则走 Steam） | `launch   : …` |
| 5 | **人** | 载入存档 → `F9` → Spawn → 「自检：技术验证机」 | 背包里出现一台机器，日志开始刷 `[CoffeeCraft]` |
| 6 | 脚本 | 等 `ModData/harness_coffee-craft/selftest.txt` 的修改时间晚于启动时刻，打印全文并判卷 | `VERDICT  : PASS` |

**为什么第 3 步不能省**：审核记录是**哈希**（`tools/trust_local.py` 算的 `combinedHash`）——**改代码 / 改 `mod/` 目录里任何文件才会换哈希；同源重编不换**（PNG 也进 `folderHash`；`DebugType=none` + 确定性编译，2026-12-02 实测重跑一次 `build.ps1` 后 `combined` 仍是 `234a72ba…`）。只部署不重签，进游戏看到的就是「未审核（已禁用）」，跟改坏了长得一模一样——这是最容易浪费半小时的坑。

**路径**：`tools/` 在**仓库根**（`default-workspace/tools/`），不在 `CoffeeCraft/` 下。手动跑要么在仓库根执行 `python tools/trust_local.py …`，要么给绝对路径；在 `CoffeeCraft/` 目录下照抄相对路径会报找不到文件（2026-12-02 修了 `build.ps1` 与 `test-m0.ps1` 里打错的提示）。

退出码就是结论：`0` PASS / `1` FAIL 或超时 / `2` 构建或重签失败。**拿到 `2` 别进游戏**，进去只会看到禁用。

| 参数 | 什么时候用 |
|---|---|
| `-NoLaunch` | 游戏已经开着，只想等报告 |
| `-ViaSteam` | 需要走 Steam 启动时 |
| `-TimeoutSec 60` | 只想等一分钟（默认等十五分钟） |

### 4.1 报告怎么看

先看最后一行 `RESULT`，再看这三组：

| 组 | 行 | 失败说明什么 |
|---|---|---|
| 模块仓 | `modules` / `module lock` | 仓没建起来、塞的不是 `chem_module`、或 `SetupChemModuleGrid` 没挂上 |
| 搬运 | `start` / `elapsed` / `after` | 单位换算（左减 ≠ 右增）、时钟没走、容量没截断 |
| 锁 | `start … locked=` / `unlock` | `LockInv()` 没生效或没解开——玩家能把瓶子从运行中的机器里拔走 |

超时且**一条 `[CoffeeCraft]` 都没有**：模组根本没加载。去看 `mod-audit.log` 与存档里的 `modOrder`，不要怀疑自检代码。

| 现象 | 多半是 |
|---|---|
| 游戏里找不到「技术验证机」按钮 | 模组没启用或被判未审核 → 关游戏重跑本脚本（会重签） |
| 点了自检却不出报告 | 点成了「技术验证机」（生成物品），要点**「自检：技术验证机」** |
| 报告里 `count=0` | 模块仓没建出来，或塞进去的不是 `chem_module` |
| 只有 `spawn ok` 后面全缺 | 写盘失败，看日志里打出的报告路径是否存在 |

