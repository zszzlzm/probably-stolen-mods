# 工坊上传步骤（滤水器打印机，原名滤芯打印机）

> **当前状态（2026-12-02 00:56）**：条目 id **3840097356**，`visibility 0`（公开）。**v1.2.1 已上传工坊**（贴图顶面提亮 + 「全部污染物」组合滤芯 + 耗电设置修复，见 §9–§11；包在 `dist/FilterPrinter-v1.2.1.zip`）。
> 上传回执：`Committing update...Success.`（steamcmd，2026-12-02 00:56）。
> **v1.2.2**：解锁过、但手上已经没有 `fp_printer` 时，杰克逊的柜台会补一台新机（1200）——
> 和咖啡工艺 v1.0.3 同一套 `ModHook.OnPlaceInventorInventoryItemEarly` 做法（见 `src/Restock.cs`）。
> **v1.2.2 已上传**（2026-12-04 23:20，`Committing update...Success.`）：contentfolder 7 文件 753,820 字节，zip 734,672 字节；API 回查 `file_size=753820`、`visibility=0`，工坊下载 7 个文件与本地逐字节一致。
> v1.1.4 已上传（2026-11-27 15:00，英文文案按中文审阅稿重写；删掉 `printer.status.converter`
> 与 `printer.status.hypertech` 各一条早先的重复条目）。
> v1.1.1 修了两件事：老存档的机器显示成「？」（§5），以及贴图背景不透明导致的黑色边框（§6）。
> SteamCMD 会把 id 写回 `.vdf`，之后 `package.sh` 每次都会沿用这个 id 和可见性。
> 从 v1.1.1 起，工坊长描述也由 `package.sh` 写进 vdf 的 `description` 字段，不用再手动粘贴。

## 1. 打包

```bash
CHANGENOTE="v1.1.4：英文文案按中文审阅稿重写。" bash scripts/package.sh
```

产物在 `dist/`：

| 文件 | 用途 |
|---|---|
| `FilterPrinter-v<版本>/` | 上传给 Steam 的 contentfolder（dll、manifest、语言包、preview、Textures） |
| `FilterPrinter-v<版本>.zip` | 给不在工坊下载的人手动安装 |
| `SHA256SUMS.txt` | 每个文件的校验和 |
| `harness.filter-printer.vdf` | SteamCMD 用的条目配置 |
| `workshop_description.txt` | 工坊描述全文（中文正文 + 英文附录） |

脚本会自己跑：构建、重出封面（1280×720）、干净组装、校验、压 zip、算 sha256、写 vdf。
校验里新增两项：`Textures/Items/fp_printer.png` 必须是 48×48 RGBA；DLL 里必须真的引用了
`fp_printer` 这个 sprite key（.NET 字符串是 UTF-16，用 python 按 UTF-16LE 查，别用 grep）。

## 2. 上传

```bash
"C:/steamcmd/steamcmd.exe" +login zszzlzm +workshop_build_item \
  "C:/Users/zszzl/Documents/deepseek-harness/default-workspace/FilterPrinter/dist/harness.filter-printer.vdf" +quit
```

看到 `Upload finished ... : OK` 即成功。日志里有账号名，提交前别把日志原样贴进仓库。

## 3. v1.1.0：为什么现在才有专用贴图

1.0.x 直接借用原版 3D 打印机的贴图（`Items/items_tool2` / `printer_off`），占位相同（48×48 = 16px 网格的
3×3），所以同一个存档里两台机器长得一模一样，玩家分不清哪台是原版、哪台是这个模组。

v1.1.0 起改用模组自带贴图：

| 项 | 做法 |
|---|---|
| 文件 | `mod/Textures/Items/fp_printer.png`，48×48 RGBA，全不透明 |
| 游戏内加载 | 游戏原生支持 `Textures/Items/*.png`，以文件名作为 sprite key，point 过滤、无 mipmap |
| 代码 | `GameItem.SetSpriteAndShapeFromMod(ModId, "fp_printer")`；找不到时回退原版 `printer_off` |
| 旧存档 | 存档按物品记录 `spriteAtlasPath`/`spritePath`，所以在 `onLoaded` 里把旧机器的贴图就地改成新贴图 |
| 占位 | 依旧 3×3 格（9 个格心都不透明），商店摆放不受影响 |
| 美术 | 布局来自 Qwen-Image 概念图（`refs/gen/machine_s22.png`），最终像素图按原版机器调色板和 16px 网格手工重画（`scripts/make_machine_sprite.py`，可复现） |

调色板全部取自原版 `items_tool2`：`#292234` 描边、`#5F6868` 机身、`#D5D2B8` 米色滤芯、
`#275654`/`#45918B` 青绿饰条、`#4B5B5D` 玻璃、`#3D823F`/`#9F526D`/`#D5A54A` 指示灯。

## 4. 本地部署与信任

```bash
bash scripts/build.sh      # 构建 + 部署到 <游戏>/Mods/FilterPrinter（含 Textures）
python tools/trust_local.py --folder "<游戏>/Mods/FilterPrinter" \
  --id harness.filter-printer --dll FilterPrinterMod.dll
```

**加文件会改 folderHash**：v1.1.0 新增了 `Textures/Items/fp_printer.png`，不重新跑 trust 脚本，
游戏会以「文件指纹不符」拒绝加载这个模组。部署和信任都要在游戏关闭时做（DLL 被占用）。

## 5. v1.1.1：老存档里的机器显示成「？」问号图

**症状**：1.0.x 时代存档里留下的那台打印机，图标和工具提示里的图变成一个紫色「？」。
`Player.log` 里恰好一条：

```
Mod sprite 'printer_off' from mod 'Items/items_tool2' not found. Loading dummy sprite.
```

**这条日志就是判据**：`GameItemElement.ResolveSpriteByName`（`GameItemElement.cs:222-232`）只会在
`useSpriteFromMod == true` 时走这个分支，并且把 `spriteAtlasPath` 当成 **mod id** 去查。它说
mod 叫 `Items/items_tool2` —— 一个原版图集路径 —— 说明物品处在「标志说用 mod 贴图、路径却是原版值」
这种自相矛盾的状态，查不到就画 `RenderHandler.unknownSprite`（`Items/itematlas` 里的 `unknown`，
正是那张问号图）。

**为什么会出现**：读档顺序是 `SaveManager.cs:182`

1. `DirectoryMaster.Item(id)` 先跑我们的工厂 → `SetSpriteAndShapeFromMod` 成功，标志置 true；
2. 紧接着 `GameItem.SetSprite(saved.atlas, saved.path)` 用存档里的值把两个路径覆盖掉，
   **但不清 `useSpriteFromMod`**；
3. v1.0.x 存档里存的是原版 `Items/items_tool2` / `printer_off` → 状态自相矛盾；
4. `onLoaded` 里我们的修复被 `if (item.useSpriteFromMod) return;` 挡住 —— 这个守卫恰好只在
   「不需要修」的情况下放行，在真正需要修的时候跳过。

**修法**（`src/FilterPrinterMachine.cs` 的 `RepointSprite`）：

- 判据从「`useSpriteFromMod` 是否为真」改成「标志 + `spriteAtlasPath == ModId` + `spritePath == fp_printer` 三者同时成立」才跳过；
- 走原版兜底（安装里没有 PNG）时显式 `item.useSpriteFromMod = false`，否则原版路径会继续被当 mod id 查，
  问号图依旧；
- 工厂里也复用这一个函数，创建和读档只有一条代码路径。

**教训**：`useSpriteFromMod` 是个**不可信的缓存**——它只有一个写入点（`GameItem.cs:396`），
且从不被 `SetSprite` / `SetSpriteAndShape` 清掉。任何「已设置过就别再设」的守卫都要连路径一起验证。

## 6. v1.1.1 追加：贴图四周的黑色边框

**症状**：1.1.0 的机器图标外面一圈纯黑，像贴了张黑底图片。

**原因在我自己写的手册里**：`SPRITES.md` 当时写「机器类整张不透明」，`make_machine_sprite.py` 就照着把
48×48 画布整张填了不透明黑。核原版才发现这条不成立——

| 原版机器 | 不透明像素 | 四周 |
|---|---|---|
| `printer_off` | 2070/2304 | 看着满幅，其实是机箱顶到了画布边，黑边是机身自己的边缘 |
| `chem_finisher` | 1917/2304 | 透明 |
| `blender` | 1483/2304 | 透明 |

**修法**（`scripts/make_machine_sprite.py`）：

- 画布默认 `"."`（alpha 0），渲染时透明；
- 删掉后来试过的 `silhouette_outline()`——`shell()` 已经沿轮廓描了 1 px 藏青边（`#292234`），
  那就是机身边缘，外面再加黑环只是把边框加厚；
- **占格不受影响**：`SetSpriteAndShapeFromMod` 只采样 9 个格心，机身仍压住全部 9 点 → 3×3 不变。

**教训**：机器贴图是「机身盖住 9 个格心 + 其余透明」，不是「整张不透明」。`SPRITES.md` §2/§3 已按这个改正。

## 7. v1.1.2：贴图改成原版机器的俯视正面

**症状**：1.1.0 / 1.1.1 的机器是纯正面平视图，和原版机器放一起风格不一致——原版机身贴满格子、
顶面是一条向后收窄的梯形；我们是留 3 px 边距、还加了两只脚的「正视图」。

**量出来的差距**（`refs/vanilla/items_tool2__*`）：

| 指标 | 原版 printer_off / furnace | 1.1.1 |
|---|---|---|
| 占用 | 列 1–46、行 2–46，顶格 | 列 3–44、行 4–44 + 两只脚 |
| 顶面 | 梯形，每往下 1 行左右各放 1 px | 正交井壁，没有「面」 |
| 侧壁 | 左右各 2–3 px 竖亮列 | 无 |
| 底边 | 4 行内收 | 平底 |
| 色数 | 9–12 | 18 |

**修法**（`scripts/make_machine_sprite.py`）：

- 轮廓照 furnace 的梯形重画：顶面 4 行收边、底部 4 行内收、左右顶到 1..46、去掉两只脚；
- 顶面开一个**矩形装料舱口**（不是梯形敞口——梯形加两侧亮壁会被读成 `furnace` 的提手）；
  舱底最暗、远壁受光，舱口在顶面和正面各投 1 px 影；
- 三支滤芯填满舱口，中间只留 1 px 暗缝；
- 色数压到 12；
- 光影照 `scripts/gen_render3d.py` 跑出来的三维打光渲染补：两侧轮廓光、顶面比正面亮一档、
  凹槽上沿亮下沿暗、底部接触阴影（见 `docs/SPRITES.md` §6.1「光影」）。

**占格不受影响**：2030 实心像素、9 个格心全盖住，仍是 3×3。

## 8. v1.2.0：滤芯分类改版（36 种，五类）

**改了什么**：滤芯从 37 种改成 36 种，正好覆盖游戏全部液体（含 `water`）；分类从「基础 + 污染物/药物/营养素/化学制剂」改成按玩法用途切的五类。

| 类 | 数量 | 成员 |
|---|---|---|
| 污染物 | 9 | 微生物、重金属、有机废物、矿物质、化学污染物、物理污染物、微塑料、植物质、不溶性碎屑 |
| 食品成分 | 6 | 蛋白质、脂肪/油脂、淀粉、糖、果酿萃取液、水 |
| 药物前体 | 3 | 梦帽菇糊、咖啡豆糊、梦魇帽菇糊 |
| 原料药 | 10 | 梦帽菇萃取液、梦魇帽菇萃取液、咖啡因、芬太、赛纳普斯、奥克莫吸、山奈德、避孕激素、牲畜类固醇血清、牲畜免疫血清 |
| 化学品 | 8 | 酸、碱、氯、还原剂、稳定剂、N-羟甲基碱、脂合剂、酒精 |

**删掉的两种**：

- `all`（全部污染物）：它实际拦 12 项（9 种污染物 + 3 种蘑菇糊），和面板分类不一致，本身也没有保留必要。
- `plain`（原版孔径水滤芯）：之前把它理解成「复刻原版 `water_filter`」是错的，整条特殊路径删除。

**水滤芯的新语义**：`water` 现在是普通截留目标——只拦水、其余物质通过，用于脱水/浓缩；不再回落到原版 `HandleFilter` 的孔径逻辑。`Blocks("water", "water")` 返回 true，孔径统一 999，耐久用水的 `filterVolumeRemoved=1000 / filterDurabilityUsage=2`。

**代码改动**：

- `RetentionTargets.cs`：五组数组重排；删 `AllId`、`Containments`、`Blocks` 的 all/plain 分支；新增 `WaterId`。
- `Cartridges.cs`：删 `plain` 特殊命名与孔径分支，所有滤芯走统一模板。
- `HandleFilterPatch.cs`：删 plain 回落到原版的提前 `return true`。
- `Balance.cs`：删 `PlainFilterSize = 22`。
- `zh.csv` / `en.csv`：换成 5 个新 tab 键；删 `tab.basic/drugs/nutrients/other`、`target.all/plain`、`cartridge.plain.*`。
- `README.txt` / `workshop_description.txt`：37 → 36，分类描述重写。

**验证**：36/36 覆盖，无缺失、无重复；源码/本地化/文档无旧键残留；`dotnet build` 0 警告 0 错误；本地化键 zh/en 各 38 条、键集一致。

**发布时**：

```bash
CHANGENOTE="v1.2.0：滤芯分类改为 36 种五类；删「全部污染物」；水滤芯改为「只截留水」的脱水滤芯。" bash scripts/package.sh
```

**注意**：`manifest.xml` 的 `ModVersion` 已改成 1.2.0，`package.sh` 与 `build.sh` 都从它读版本；不要只改 `README.txt` 的标题。

## 9. v1.2.1：贴图顶面提亮 + 左上角反光点（纯美术）

**改了什么**（贴图 + 一处代码；本地化不变）：

| 项 | 旧 | 新 |
|---|---|---|
| 顶面主色 | `#88948A`（136,148,138） | `#96A297`（150,162,151），**整片提亮，不做后亮前暗** |
| 顶面左上角 | 无 | 1 px 白 `#ECF0E8` + 右/下各 1 px `#C4CBC2` + 斜下 1 px `#A8AEA5` |
| 色数 | 12 | 15（原版单机 8–27，未越界） |
| 人脉网络卡片图标 | 没传 `iconKey` → 兜底到原版 `BUY_REFERAL`（通用推荐图） | 传 `harness.filter-printer:fp_printer`，显示本模组的机器贴图 |

**为什么改**：有一版判断说「顶面比其他像素都亮」。量下来不成立——顶面 136，全图最亮的是两条 44 px 的 168 分隔线，而顶面/正面的亮度比 1.41 和原版 `printer_off` 完全一致。真正的问题在别处：顶面是一块**没有层次的平板**，立体感全靠那两条亮线撑着；而那两条线压在顶面与正面的交界上，容易被看成「顶面的前缘」。

试过照原版熔炉做「后亮前暗」的渐变：熔炉顶面是 40×7 的真平面，我们的顶面被 22×5 的装料井吃掉，渐变只能落在两条 11 px 窄边和 1 px 前沿上，3 倍图下看不出来，遂放弃（`refs/gen/gradient_variants_x12.png` 留了对比）。改成整片提亮 + 角上一个反光点。

**顺带删的**：`top_face()` 里「顶面最靠后的一行更亮」（`g.put(x, 2, "w")`）是一行死代码——描边最后会用 `K` 覆盖第 2 行，从 1.1.2 起就没生效过。

**验证**：重跑 `python scripts/make_machine_sprite.py`，与确认稿逐像素比对 **0 差异**；2030 实心像素、轮廓（透明度）未变、9 个格心仍全盖住，占格 3×3 不变。`dotnet build` 0 警告 0 错误。

**图标尺寸的已知问题**：原版人脉图标是 **36×36**，我们的机器贴图是 48×48，槽位会把它按 0.75 双线性缩到 36（`refs/gen/icon36_sim.png` 有模拟对比），1 px 描边和反光点会发虚。要彻底干净得单独出一张 36×36 的图标；先上 48 看实机效果再决定。

**发布时**：

```bash
CHANGENOTE="v1.2.1：滤芯打印机贴图顶面提亮，左上角加一个反光点。" bash scripts/package.sh
```

**注意**：这一版**有源码改动**（`FilterPrinterMod.cs` 加 `iconKey`），DLL 会变。不新增任何能力（`Capabilities` 仍为空），按官方说明不需要玩家重新确认，只是本机的哈希记录会更新。

## 10. v1.2.1：新增「全部污染物」组合滤芯（37 种）

**是什么**：污染物页第一格，一个跨 9 种污染物的组合目标，不是某一种液体。打印耗电 **360**（= 单体 × 3；单体可在设置里改，组合跟着变）、物品价值 360、耐久 900（与单体相同）。只拦 `microbe / heavy_metal / organic_waste / mineral / chemical_contaminant / physical_contaminant / microplastic / plant_matter / debris` 九种；**水、药物前体（蘑菇糊）、原料药、化学品都不拦**。

**为什么价格是三倍**：打印只耗电、不耗材料，单体 120。如果组合芯也 120，那 9 张单体卡立刻作废（同价覆盖 9 种）。定 360 = 单体的 3 倍：比买 9 张（1080）便宜——玩家买的是「不用先知道液体里有什么」的保险；又比单体贵，保证「知道成分就买单体」仍然划算。**耐久不翻倍**：吞吐这个维度不白送，一张芯还是 900。

**代码改动**：

- `RetentionTargets.cs`：新增 `AllContaminantsId = "contaminants_all"`；`Blocks()` 对它改成查 `ContaminantIds`；`BuildCategories()` 把它插在污染物页首位（走 `AddCategory` 会被 `LiquidDict` 过滤掉，所以单独构造该页）；`CartridgeTargetIds` 首位加入，物品 id 为 `fp_cartridge_contaminants_all`。
- Balance.cs：AllContaminantsCostMultiplier = 3、AllContaminantsValue = 360，以及 PrintCost(target, singleCost) / ValueOf(target) 两个取值口。**用倍数而不是写死 360**：单体耗电可在模组设置里改（print_power），写死会让组合芯和设置脱节（见 §11）。
- `Cartridges.cs`：价值改由 `Balance.ValueOf(target)` 决定；组合芯用专门说明 `cartridge.desc.all_contaminants`（模板那句「只截留{0}」会被读成「拦一个叫全部污染物的东西」）。
- FilterPrinterMachine.cs：打印耗电改由 Balance.PrintCost(ReadSelected(machine), FilterPrinterMod.PrintPowerCost) 决定（**第二个参数是设置里那个已夹取的单体耗电**）；RefreshStatus 多接一个 machine，**切页签时状态行会跟着刷新**（否则选了组合芯还显示 120）。
- `zh.csv` / `en.csv`：新增 `target.all_contaminants`、`cartridge.desc.all_contaminants`。
- `README.txt` / `workshop_description.txt`：36 → 37，补组合芯与 360 耗电。

**验证**：`dotnet build` 0 警告 0 错误；注册 38 个物品 id（37 滤芯 + 1 机器）；污染物页 10 格（组合芯 + 9 单体），左右两列各 5。

**待实机确认**：组合芯拦不拦得干净（水与原料必须原样通过）、切页签后状态行的耗电数字是否跟着变、360 这个价格在店里是否合适。

**发布**：与 §9 同一批，仍走 1.2.1：

```bash
CHANGENOTE="v1.2.1：贴图顶面提亮 + 左上反光点；人脉图标改用本模组贴图；新增「全部污染物」组合滤芯（37 种）。" bash scripts/package.sh
```

## 11. v1.2.1 修订：打印耗电设置失效的修复

**问题**：§10 的第一版把两处耗电都改成 Balance.PrintCost(target)，而它在 Balance 里读的是常量 PrintPowerCost = 120，**不读模组设置**。结果玩家把「打印耗电」改成 0（免费）或 50 时，界面显示和实际扣电都还是 120，组合芯固定 360。设置项等于被静默关掉了。

**修法**：组合芯改成「单体 × 3」，单体由调用方传入 FilterPrinterMod.PrintPowerCost（已夹取 0–100000）。设置 0 → 组合 0；设置 50 → 组合 150；默认 120 → 360，和 §10 的定价一致。

**验证**：dotnet build 0 警告 0 错误；packaging/README.txt 与 workshop_description.txt 里「可在模组设置里改，0 表示免费」重新成立。

**发布**：与 §9/§10 同一批，仍走 1.2.1。
