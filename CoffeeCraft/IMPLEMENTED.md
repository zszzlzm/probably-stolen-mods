<!-- doc: level=L1 code=I authority="已实现的机器、对应规格与代码、验证状态" -->
# 咖啡工艺 · 已实现部分

> **L1 ·「已经做完什么」** — 只列已落地的机器、对应规格与验证状态；未实现的部分仍在 [PLAN](PLAN.md)。
> 本文件由 `scripts/archive_implemented.py` 生成。

## 已实现

| 里程碑 | 机器 | 规格（已归档） | 代码 | 关键提交 | 验证 |
|---|---|---|---|---|---|
| M1 | 烘焙机 `cc_roaster` | [R](docs/implemented/SPEC_roaster.md) | `src/Roaster.cs`、`RoastAudio.cs`、`RoastSelfTest.cs` | `fcfb04e` M1 落地；`3b933f6` 焦浆规则；`9534da0` 转化方向 | 自检十炉；F§1 第 3–6、20 条 |
| M2 | 研磨机 `cc_grinder` | [G](docs/implemented/SPEC_grinder.md) | `src/Grinder.cs`、`GrindAudio.cs`、`GrindSelfTest.cs` | `fa8ba03` M2 落地；`c829909`/`fa0ba69`/`41a30b4` 连续研磨修正；`1bc6755` 自定义名称显示、删 `CC_DOSE` | 2026-11-30 16:24 游戏内自检 **PASS**（23 项）；F§1 第 7–8、15、17 条 |
| M3 | 咖啡机 `cc_brewer` | [B](docs/implemented/SPEC_brewer.md) | `src/Brewer.cs`、`BrewAudio.cs`、`BrewSelfTest.cs`、`Coffee.cs` | 2026-11-30 M3 落地 | 2026-11-30 17:09 游戏内自检 **PASS**（13 行）；输出格真实放入已验 |
| M4 | 区域加价 + 手册 | [B§4.4](docs/implemented/SPEC_brewer.md)；[D§1.2](APPENDIX_D_art_audio.md) | `src/Coffee.cs`（`ItemFeature` 写区域加成）、`mod/Books/cc_manual.json`、`scripts/layout_manual.py` | `a80c1ff` 改挂 `OnAddedToWeightedArea`；`7ae2cd3` 实测记录；`9ec264f` 套件上架；`4fe0580`→`d99bbe1` 手册九页 | 2026-11-30 18:10 区域加价 **PASS**（179 → 上层 286 / 下层 152；**基数是改价前的 179，K-105 之后现价 222，数值待重测**）；手册九页玩家实机翻页核对 |
| M0 | 技术验证机 `cc_probe` | — | `src/ProbeMachine.cs`、`ProbeSelfTest.cs` | 早期骨架 | F§2 八步冒烟 + F§2.1 一键自检 |

三台机器共用的骨架仍留在根目录的实现里：`Liquids.cs`、`Modules.cs`、`Tags.cs`、`Tick.cs`、`Text.cs`、`Balance.cs`、`CoffeeCraftMod.cs`。

## 验证记录

| 日期 | 机器 | 结果 | 备注 |
|---|---|---|---|
| 2026-12-07 20:37 | 研磨机 | **玩家确认**：连续研磨 20 %/s + 1 s 搬液节拍 | 低配下卡顿消失、10 L 五秒搬完，玩家说「符合预期，推送」；v1.0.7 已上传工坊 |
| 2026-12-07 01:47 | 三台机器 | **玩家确认**：「能量不足」悬停红字 | 玩家实机测试后说「没问题，发布」；v1.0.6 已上传工坊（46 文件 / 3,100,526 B），同版含四档成品内框与研磨机按钮文案键 |
| 2026-12-02 20:57 | 研磨机 + 咖啡机 | 面板锁定态（K-121）**实机确认** | 玩家四张截图（0 / 4 模块两态）：模块不够时滑条、两排 ± 键、连续键+灯**整排不在**，读数行留着（研磨「5 · 细」「8.00 s → 40.0 ml」、咖啡「18.50 ml · 每杯」「90 ml · ×1.00」）；面板底部没有留白（`MachineryPanel` 的 `requestedHeight` 只增不减，必须显式清零）。判定「看着可以」 |
| 2026-12-02 20:27 | 咖啡机 `cc_brewer` | **PASS**，13 行用例全 ok | 报告 `brewselftest.txt`；四级解锁后 `modules count=4`、`case single dose=18.50 water=93.00 value=205`（自检瓶是纯 `cc_light`，无咖啡因）、`drain water=7.0`、`continuous (module count=4)`。这份覆盖了 K-105~K-120 的价格、取水与解锁改动 |
| 2026-12-01 | 咖啡机 `cc_brewer` | 价格重构（K-105 + K-106）**待实机** | 价格改成 `c = 0.875·萃出量 × 12.666 + 杯内咖啡因 × 5.39`、再乘 Q%（标准杯 205 + 17 = 222）；水量 80–100 换四个按钮、`WaterPerPulp` 1.62 → 5。`build.ps1 -NoProbe` 通过、已重签。自检期望值已改（18.5 ml 浆 + 93 ml 水 → Q 100；有咖啡因 222、自检那瓶无咖啡因 205；余水 7 ml），**PASS 要开游戏才有**。顺带要看：一杯 131 ml 的显示、连打 8 杯 720 ml 水够不够、四按钮那排的排版 |
| 2026-11-30 16:24 | 研磨机 `cc_grinder` | **PASS**，23 项 case 全 ok | 报告 `ModData/harness_coffee-craft/grindselftest.txt`；名称通道实测 `name=中烘咖啡浆 · 研磨 5`；`case topup` 目标瓶是混浆（cc_dark 6 + cc_light 5）→ `name=-`，符合「混浆不写名」，但该用例因此没有覆盖「续磨后名字刷新」 |
| 2026-11-30 17:09 | 咖啡机 `cc_brewer` | **PASS**，13 行用例全 ok | 报告 `ModData/harness_coffee-craft/brewselftest.txt`；`case math` s1/s2/s3 全 1.00、Q=100 / 价 222；`case single drain` 浆 21.5 / 水 70.0 精确；**输出格真实路径跑通**（`cups=2 in output=2`，两杯 1×2 成品都放进了 4×4 输出格）；`case dirty` 水占 50 % 时 `Problem()`=「水质过低（50 %）」。尚未实测：区域加价、面板高度、退出重进后的存档表现 |
| 2026-11-30 18:10 | 咖啡机 `cc_brewer` | **区域加价 PASS** | **旧价记录**（K-105 把基数从 179 改成 222 之前）：浅烘基础价 179：上层区 零售 +15 / 小费 +15 / **地区口味 +30** → 总计 **286**（×1.60）；下层区 零售 +15 / **地区口味 −30** → **152**（×0.85）。日志两行 `region: faction=… roast=0 -> ±30 %`。修的是 K-84 的挂点错误（原挂 `OnAddedToClientArea` 不触发） |
| 2026-11-30 17:21 | 咖啡机 `cc_brewer` | 面板实机确认 | 截图核对：五个槽位标签（化学模块 / 浆瓶 / **水箱** / 输出）齐全；控制列 20 余行**无截断**，底部「完成：74.9 分 · 价值 172」完整可见；`172 = round(22 + 2×74.9)` 与公式一致；tooltip「预估价值 172 / 基础价值 172」相等，符合 K-83（不在顾客区不加价）。同时复现了「**（未拥有）** 咖啡」红字，17:22 已修（`bf2a159`） |

## 未实现（仍在计划）

- M5 美术 + 打包发布：**图 6 张、音效 17 个（17/17 通过）、工坊长描述与封面、打包管线都已完成**（2026-12-02）。**工坊已上传并公开**（条目 3849588348，现 v1.0.2）。剩下：① 3 张工坊截图（本地无记录，不确定拍没拍）；② ~~工坊上传~~ **已完成**；③ ~~咖啡机自检重跑~~ **已完成（2026-12-02 20:27 PASS，见验收表）**。
- K-77 的面板按钮上色（Harmony postfix `ApplyState`）当时说「留到 M5 与三台面板配色一起做」，**建议推到 1.1**：它只影响观感，且按钮文字颜色没有现成 API。

## 归档说明

三台机器的规格都已从项目根移到 `docs/implemented/`（`SPEC_roaster.md`、`SPEC_grinder.md`、`SPEC_brewer.md`），根目录不再保留规格文件。计划书 [PLAN](PLAN.md) 与其它文档里的链接已同步改到新路径。

2026-12-01 又做了一次**按内容**的归档：[PLAN](PLAN.md) 里已经落地的四节（P§1 为什么改成液体、P§3 物品与液体、P§4 三台机器、P§5 定价）正文搬进 [PI](docs/implemented/PLAN_implemented.md)，
PLAN 只留一句摘要与指针。搬的是章节内容而**不是整份文件**——PLAN 仍然是 L1 的「是什么」入口，章节号也保持原样，所以别处对 `P§3`、`P§5` 的引用不受影响。

同一天还归了两处：

| 文件 | 从哪来 | 为什么 |
|---|---|---|
| [M3_PREP](docs/implemented/M3_PREP.md) | 项目根 | M3 咖啡机开工前的盘点（就绪 / 缺口 / 顺序 / 风险）。M3 已落地，这份只作「当时缺什么」的记录 |
| [docs/archive/](../docs/archive/) 三份 | 项目根 | 两份被 K-105 / K-106 取代的价格草案，加一份附录 C 的逐轮文案改动记录 v2–v18。**照它们做会做错**，所以单独立一个存档目录，不进守卫 |

分工：`docs/implemented/` 放**做完且现在仍成立**的记录，`docs/archive/` 放**做完但与现状不符**或**没采用**的方案。
