# Probably Stolen 模组源码 / Mod Sources

《Probably Stolen》（0.46D，Unity 2021.3.45f2 / Mono / netstandard2.1）的十三个模组源码。
每个模组都对应一个创意工坊条目，源码放在这里，方便后来的人改数值、修 bug、或者接着往下做。

Source for thirteen mods for **Probably Stolen** 0.46D. Reusable under [Apache-2.0](LICENSE).

## 模组列表

| 模组 | 工坊 ID | 版本 | 做什么 | 目录 |
|---|---|---|---|---|
| 滤水器打印机 / Filter Cartridge Printer | [3840097356](https://steamcommunity.com/sharedfiles/filedetails/?id=3840097356) | 1.2.3 | 一台新机器：按五类截留物质打印 37 种专用滤水器（含「全部污染物」组合滤水器），打印一次 120 电；水滤水器用于脱水；自带机身贴图 | [`FilterPrinter/`](FilterPrinter/) |
| 合法药品 / Lower-District Pharmacy | [3840842240](https://steamcommunity.com/sharedfiles/filedetails/?id=3840842240) | 1.0.4 | 化学精制机两条配方：澄心剂（价值 12）、消痛片（价值 20）；v1.0.4 改名并换新封面 | [`Pharmacy/`](Pharmacy/) |
| 净化无上限 / Purifying Uncapped | [3841246322](https://steamcommunity.com/sharedfiles/filedetails/?id=3841246322) | 1.0.0 | 一个 Prefix，把净化上限从 95% 提到 100% | [`PurifyingUncapped/`](PurifyingUncapped/) |
| 更好的拾荒 / Scavenger's Notes | [3841523504](https://steamcommunity.com/sharedfiles/filedetails/?id=3841523504) | 0.3.0 | 6×4 拾荒小游戏：线索、手电、放大镜（工坊条目原名「拾荒手记」） | [`ScavGame/`](ScavGame/) |
| 还原剂蕨 / Reduction Fern | [3844217940](https://steamcommunity.com/sharedfiles/filedetails/?id=3844217940) | 0.1.5 | 新作物还原蕨：种出来、割下来、搅碎就是还原剂；解锁后每天可补孢子 | [`ReductionFern/`](ReductionFern/) |
| 更好的奥克莫吸注射器 / Luxury Nomore Injector | [3844271622](https://steamcommunity.com/sharedfiles/filedetails/?id=3844271622) | 1.1.1 | 给奥克莫吸注射器加「奢侈品」类型，基础价值 50 → 350 | [`LuxuryNomoreInjector/`](LuxuryNomoreInjector/) |
| 删除种类多样 / No More Variety | [3845143246](https://steamcommunity.com/sharedfiles/filedetails/?id=3845143246) | 1.0.0 | 「种类多样」去掉「每种只买一件」，规则改名为「慷慨」，+15% 柜台加成保留 | [`GenerousBuyer/`](GenerousBuyer/) |
| 试剂可售 / Reagent Resale | [3845593063](https://steamcommunity.com/sharedfiles/filedetails/?id=3845593063) | 1.0.1 | 拆包后的化学试剂按水价计价、可作为化学用品出售，并修掉原版把非水液体判成「沟渠水 −90%」的兜底；试剂退出化学反馈，不会再有「买家被毒死」的纸条 | [`ChemResale/`](ChemResale/) |
| 咖啡工艺 / Coffee Craft | [3849588348](https://steamcommunity.com/sharedfiles/filedetails/?id=3849588348) | 1.0.7 | 三台机器（烘焙 / 研磨 / 萃取）+ 咖啡师起始专精 + 九页手册；化学模块四级解锁；成品内框随烘焙度换色；连续研磨每秒 20% | [`CoffeeCraft/`](CoffeeCraft/) |
| 小营养果 / Small Nutrifruit | [3851092529](https://steamcommunity.com/sharedfiles/filedetails/?id=3851092529) | 1.0.0 | 把巨型营养果从 3×3 格缩到 2×2 格（贴图 32×32），价值 / 成分 / 卡路里不变；只影响之后新收获的果子 | [`NutrifruitSlim/`](NutrifruitSlim/) |
| 简单热度 / Heat in Nights | [3851546048](https://steamcommunity.com/sharedfiles/filedetails/?id=3851546048) | 1.0.1 | 赃物提示把「25% 热度」显示成「剩余 2 晚」（25 / 50 / 75 / 100 → 2 / 3 / 5 / 6 晚）；只改显示，检测率 / 犯罪额 / 折扣 / 声望不变 | [`HeatNights/`](HeatNights/) |
| 水培芦苇保留有机废物模组 / Hydroreed Organic Waste Retention Module | [3852822120](https://steamcommunity.com/sharedfiles/filedetails/?id=3852822120) | 1.0.2 | 水培模块：这台机器里的水培芦苇净化时保留有机废物、滤掉矿物质（原版正好相反）；解锁后每天可复购一枚；只对芦苇有效，需要「净化」基因 | [`HydroreedMineralFilter/`](HydroreedMineralFilter/) |
| 买垃圾 / Buy Junk | [3852851841](https://steamcommunity.com/sharedfiles/filedetails/?id=3852851841) | 1.0.2 | 人脉网络里一张可重复购买的引荐卡：每天一单，48 买 16 份垃圾直接送进库存；回收机靠垃圾产废金属、3D 打印耗材和玻璃料，而垃圾只能靠垃圾场翻；库存 / 后柜台 / 前柜台都满时自动留到下次补发 | [`JunkOrder/`](JunkOrder/) |
| 自动滤水机 / Auto Water Filter | [3854413862](https://steamcommunity.com/sharedfiles/filedetails/?id=3854413862) | 0.1.7 | 自动滤水机：两个水箱、四枚滤芯串联，电池供电（每次运行 2 电），可装「自动上料」升级（6 个电子元件）；把一趟趟倒水变成等一会儿 | [`AutoFilter/`](AutoFilter/) |

## 玩家：怎么装

1. 从创意工坊订阅（推荐），或者下载 Releases 里的 zip；
2. 手动装的话，把 zip 里的整个模组文件夹解压到 `<游戏目录>/Mods/`，
   路径形如 `Mods/LuxuryNomoreInjector/`，里面有 `manifest.xml`；
3. 启动游戏 →「模组」菜单 → 找到模组 → 审核并启用 → 可能需要重启一次。

每个模组目录里的 `packaging/README.txt` 是该模组的玩家说明（安装、数值、注意事项）。

## 已知冲突（来自工坊评论，玩家实机排查）

- **合法药品**（原「下层药房」）：若化学精制机里看不到澄心剂 / 消痛片配方，先查是否同时装了「成型机配方保护」类模组——
  2026-12-02 有玩家实测确认是它导致配方不显示，不是本模组的问题。另一处容易误判：配方面板是**滚动列表**，
  两条新配方排在原版 7 条之后，要往下滚才能看到。
  出处：[合法药品工坊页评论](https://steamcommunity.com/sharedfiles/filedetails/comments/3840842240)（specter_w00、众神之子，2026-12-02）。

## 改代码的人：从这里开始

- 构建、部署、打包的完整步骤见 **[docs/BUILDING.md](docs/BUILDING.md)**；目录与命名规则见 **[docs/LAYOUT.md](docs/LAYOUT.md)**。
- 要做物品/机器贴图，先读 **[docs/SPRITES.md](docs/SPRITES.md)**：三条画法路线、尺寸与占格规则、原版色板、
  验收清单，以及还原蕨和滤水器打印机（原滤芯打印机）踩过的坑。
- 每个模组都有一份 `docs/RETROSPECTIVE.md`，写的是**为什么这么做**：踩过的坑、反编译出来的平台事实、
  哪些数值有原版锚点。改之前建议先读，能省掉一整轮试错。
- [`docs/RETROSPECTIVE.md`](docs/RETROSPECTIVE.md) 是跨模组的平台经验（Hook、存档信任、SteamCMD、封面流水线）。
- 游戏作者更新了、模组要跟着修时，照 **[docs/UPDATE-PLAYBOOK.md](docs/UPDATE-PLAYBOOK.md)** 走：
  先用 `bash tools/build_all.sh` 出编译体检表，再用 `tools/patch_baseline.py` 比补丁数基线
  （基线在 `baselines/`，0.46D 的程序集快照在 `backups/game-0.46D-2026-12-07/`）；
  编译通过但怕「原版偷偷改了方法体」时，用 `python tools/method_diff.py <旧反编译目录> <新反编译目录> 文件.cs 方法名 ...`
  逐字比对被补丁的那个方法。

## 接手 / Contributing

- Bug、数值调整、新想法都欢迎开 issue 或直接提 PR；单个模组的改动不需要碰其它模组。
- 如果我不再维护，而你想长期接手某个模组（包括工坊条目），开个 issue 说一声——
  可以把仓库转成共同维护者，或者把该模组的开发指引整理给你。
- 提交前请读 `docs/BUILDING.md` 最后一节：不要提交 `build/`、`obj/`、`dist/`、`refs/`，
  以及任何反编译出来的游戏源码。

## 仓库结构

```
<每个模组>/
  src/               C# 源码
  mod/               manifest.xml + 运行时资源（打包进工坊条目的东西）
  scripts/           build.sh（构建+部署）、package.sh（打包+vdf）、make_cover.py、gen_*.py
  packaging/         README.txt（玩家说明）、UPLOAD.md（上传步骤）、workshop_description.txt
  docs/              这个模组的 PLAN / HANDOFF / RETROSPECTIVE / ART_SPEC / spec
  refs/ dist/        草稿与产物（不进 git）
tools/               跨模组共用脚本（信任记录、打包 zip、生图入口、几何自检）
docs/                项目级文档：BUILDING、SPRITES、RETROSPECTIVE、LAYOUT、AI_ART_LICENSE_AUDIT、entry-plan
                    一次性记录（快照 / 排查日志 / 已完成的计划）在 docs/archive/
```

## 许可证与免责

- 源码：[Apache-2.0](LICENSE)。你可以修改、再发布、甚至拿去上架自己的工坊条目，保留版权与许可声明即可。
- **仓库里不包含任何游戏本体资源**：没有 `Assembly-CSharp.dll`、没有图集、没有游戏内文本。
  构建时引用的是你自己机器上已经安装的游戏（见 [BUILDING.md](BUILDING.md)）。
- 与 Questing Goose Studio 无关，非官方内容。
