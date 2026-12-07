# 工坊上传步骤（咖啡工艺）

> **当前状态（2026-12-07 20:37）**：**已上传，公开**。条目 **3849588348**，`visibility=0`；最新 **v1.0.7** 内容 **3,100,986 字节**（46 文件），SteamCMD 报 `Committing update...Success.`，API 回查 `file_size=3100986`，工坊下载 46 个文件与本地逐字节一致；描述 3,713 字符（5,061 字节）。本次改动：K-128 搬液 1 s / 读数 0.25 s 固定节拍、K-129 连续研磨每秒 20 %。杰克逊补货表见 §4a。
> `dist/` 不进仓库，所以 id 另记在 **`packaging/workshop_id.txt`**（入库，权威）；`package.sh` 优先读 dist 里的 vdf，
> vdf 丢了就从这份文件恢复，避免重建时再新建一个重复条目。
> 包在 `dist/CoffeeCraft-v1.0.7/`（46 文件，3,100,986 字节）与 `dist/CoffeeCraft-v1.0.7.zip`（2,684,207 字节）。
> **v1.0.4 已上传**（2026-12-05 18:09，`Committing update...Success.`）：contentfolder 42 文件 **3,097,857 字节**，zip 2,681,085 字节；API 回查 `file_size=3097857`、`visibility=0`，工坊下载 42 个文件与本地逐字节一致，描述 3,713 字符（含中英两条水培种子预览兼容说明）。

## 1. 打包

```bash
bash scripts/package.sh
```

脚本依次做：发布版构建（`-p:CoffeeProbe=false`，探针不注册）→ 重出封面 → 干净组装 → 校验 →
压 zip → 算 sha256 → 写 vdf。

产物在 `dist/`（已被 `.gitignore` 的 `*/dist/` 排除，不进仓库）：

| 文件 | 用途 |
|---|---|
| `CoffeeCraft-v1.0.7/` | 上传给 Steam 的 contentfolder |
| `CoffeeCraft-v1.0.7.zip` | 给不在工坊下载的人手动安装 |
| `SHA256SUMS.txt` | 每个文件 + zip 的校验和 |
| `harness.coffee-craft.vdf` | SteamCMD 用的条目配置 |
| `workshop_description.txt` | 工坊描述全文（5,061 字节，上限 8 000） |

带变更说明重打：`CHANGENOTE="v1.0.1：…" bash scripts/package.sh`。
首次就想公开：`VIS_OVERRIDE=0 bash scripts/package.sh`（建议先按默认的 2 上传，进游戏看过再改）。

## 2. 校验拦了什么

| 检查 | 判据 |
|---|---|
| 封面 | 必须 1280×720、RGB、< 1 MB（现在是 99 KB）；文字版式/四色照 `docs/RETROSPECTIVE.md` §4.3 的统一规格 |
| manifest | 必须有 `<Capabilities>`、`<Assembly>CoffeeCraftMod.dll</Assembly>`、ID 不变 |
| DLL | 必须含 `harness.coffee-craft` / `cc_manual` / `cc_brewer`（按 UTF-16LE 查，grep 找不到） |
| 语言包 | 恰好 2 份，键数必须相等且 ≥ 200（现在 222 / 222，注释行已排除） |
| 物品贴图 | 7 张，尺寸逐个对：烘焙机 48×64、研磨机 32×48、咖啡机 48×64、成品 16×32、手册 32×48、豆 16×16、专精图标 19×19，全部 RGBA |
| 手册 | `Books/cc_manual.json` 能解析、页数 ≥ 9（现在 9） |
| 音效 | ≥ 15 个 `.wav` 且每个以 `RIFF` 开头（现在 17） |
| 违禁载荷 | 不含 exe/bat/cmd/ps1/js/vbs/lnk/zip/psd/aseprite/pdb，除本模组 DLL 外无其它 dll |

**不能靠字符串判断探针有没有被排掉**：`-p:CoffeeProbe=false` 关掉的是「注册那几行」，
`ProbeMachine` 类的字符串常量照样会编进程序集（C# 不做类型裁剪）。要确认它没被注册，
只能进游戏看商店里有没有「技术验证机」。

## 3. 上传

```bash
"C:/steamcmd/steamcmd.exe" +login zszzlzm +workshop_build_item \
  "C:/Users/zszzl/Documents/deepseek-harness/default-workspace/CoffeeCraft/dist/harness.coffee-craft.vdf" +quit
```

看到 `Upload finished ... : OK` 即成功（首次会打印新建的 `publishedfileid`）。日志里有账号名，
提交前别把日志原样贴进仓库。

上传完成后：

1. 看 `dist/harness.coffee-craft.vdf` 里的 `publishedfileid` 是否已从 `0` 变成真实 id，
   并把同一个 id 写进 `packaging/workshop_id.txt`（已做：`3849588348`）；
2. 在工坊页面确认封面与描述；本游戏没有定义工坊标签（API `tags` 为空属正常），不用管；
3. 进游戏订阅一次，确认从工坊下载的版本和本地 `Mods/CoffeeCraft` 行为一致。

## 4. 首次发布前必须实机过一遍

这篇是**第一次上架**，本地一直用「未审核」的信任记录跑，工坊版本走的是另一条加载路径。
按 `APPENDIX_F_testing.md` §1 过第 22、23 条即可覆盖这轮新增：

- **第 22 条**：新游戏 → 专精栏出现「咖啡师」→ 选它 → 店里地面有三台机器、原版搅拌机、原版水培机、
  手册、营养片、6 颗生豆、**2 瓶灌满的基础水**（悬停显示 750 / 750）；现金 350、周租 240。
- **第 23 条**：萃一杯 → 存档 → 退回主菜单 → 读档 → 成品图标仍是咖啡杯，悬停无红字「（未拥有）」。

另外这轮改过的三处面板值得顺手看一眼：两栏高度是否接近、磨豆机/咖啡机空仓（0 模块）能不能正常出活、
悬停红字是否随模块数切换。

## 4a. v1.0.3 的新东西：杰克逊补货（K-122）

原版夜里进店时 `StoreClientList.PlaceInventorInventory` 会摆「你现在没有的东西」，模组靠
`ModHook.OnPlaceInventorInventoryItemEarly` 插进同一张柜台（`src/InventorStock.cs`）：

- 只有**买过「咖啡工艺套件」**（`harness.coffee_craft.kit` 已解锁）才摆，没买过一件不摆；
- 三台机器各缺一台补一台，手册 `cc_book` 缺了补一本；
- 机器 `unitValue` 从 0 改成原价 900 / 700 / 1200，补的是**新机、不打破旧**，实付原价；
  手册按 json 的 **50**；
- `isOwend: false` 摆柜台，要谈价；买走即 owned，下次进店不再摆；没买就走会被 `Leave()` 清掉。

实机验收：进一次杰克逊 → 柜台上应出现缺的机器/手册 → 买一台 → 再进一次确认不重复摆。
**这台机器是真花 225 的，别在原版存档里试**。

## 5. 版本号

`mod/manifest.xml` 现在是 **1.0.3**（2026-12-04：杰克逊补货表，K-122）。之后每次改动：

| 改了什么 | 升哪一位 |
|---|---|
| 只改文案 / 贴图 / 音效 | 1.0.**x** |
| 加机器、加物品、改玩法 | 1.**x**.0 |
| 改存档结构或依赖 | **x**.0.0 |

版本号只改 `manifest.xml`，`package.sh` 从那里读，不用改脚本。
