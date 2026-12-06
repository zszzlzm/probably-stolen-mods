# 工坊上传步骤（简单热度）

> **当前状态（2026-12-06 10:12）**：**已发布，公开**。条目 **3851546048**，`visibility=0`，
> v1.0.0 内容 **127,770 字节**（6 文件，`Committing update...Success.`）；API 回查
> `file_size=127770`、描述 1,507 字符（2,006 UTF-8 字节，整段写进 vdf，中英都在），
> 工坊下载 6 个文件与本地逐字节一致。**tags 仍为空**，需要在页面上手动加
> （建议 Utilities / Gameplay，中英各一份）——SteamCMD 不能设置标签。
> id 同时记在 **`packaging/workshop_id.txt`**（入库，权威）；`package.sh` 优先读 dist 里的 vdf，
> vdf 丢了就从那份文件恢复，避免重建时再新建一个重复条目。

> **2026-12-06 改名记录**：工坊页面标题已手动从「热度归一化」改为「简单热度 / Heat in Nights」
> （「归一化」太术语，玩家看不懂）。按要求**没有重新上传**：v1.0.0 已上传包里的
> `manifest.xml`、封面、描述正文仍是旧名，页面描述里的 h1 也还是旧标题。
> 仓库里的 manifest / README / 描述文本 / 封面脚本已同步改成新名，**下次 `package.sh` + 上传时生效**；
> `mod/preview.png` 仍是旧图，重打包会按新名重绘。本地 `Mods/HeatNights` 里部署的也还是旧 manifest，
> 重新 `build.sh` 后要再跑一次 `trust_local.py`。

## 1. 打包

```bash
bash HeatNights/scripts/package.sh
```

脚本依次做：Release 构建 → 重出封面（`scripts/make_cover.py`，按 `docs/RETROSPECTIVE.md` §4.3 版式）
→ 干净组装 → 校验 → 压 zip → sha256 → 写 vdf。首次发布要公开就加 `VIS_OVERRIDE=0`：

```bash
VIS_OVERRIDE=0 CHANGENOTE='v1.0.0 首次发布：赃物热度按剩余晚数显示。' bash HeatNights/scripts/package.sh
```

| 文件 | 用途 |
|---|---|
| `HeatNights-v1.0.0/` | 上传给 Steam 的 contentfolder（DLL / manifest / preview / README / `Localization/{zh,en}.csv`） |
| `HeatNights-v1.0.0.zip` | 给不在工坊下载的人手动安装 |
| `SHA256SUMS.txt` | 每个文件 + zip 的校验和 |
| `harness.heat-nights.vdf` | SteamCMD 用的条目配置 |
| `workshop_description.txt` | 工坊描述全文（中文正文 + 英文附录） |

## 2. 校验拦了什么

| 检查 | 判据 |
|---|---|
| 封面 | 1280×720、< 1 MB（现在 119,145 B） |
| 本地化 | `Localization/{zh,en}.csv` 必须存在，且都含 `heat.tooltip.many` / `heat.tooltip.one` |
| manifest | 必须有 `<Capabilities>`、`<Assembly>HeatNightsMod.dll</Assembly>`、ID 不变 |
| 必需文件 | README.txt / preview.png / DLL 都不能缺 |
| 违禁载荷 | 不含 exe/bat/cmd/ps1/js/vbs/lnk/zip/psd/aseprite/pdb，除本模组 DLL 外无其它 dll |
| 描述 | 无 ASCII 双引号、UTF-8 ≤ 7,900 字节（现在 2,006） |

## 3. 上传

```bash
"C:/steamcmd/steamcmd.exe" +login zszzlzm +workshop_build_item \
  "C:/Users/zszzl/Documents/deepseek-harness/default-workspace/HeatNights/dist/harness.heat-nights.vdf" +quit
```

首次会新建条目，并把新 `publishedfileid` 写回 vdf。上传后回查：

```bash
curl -sS --max-time 25 --noproxy "*" -X POST "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/" \
  -d "itemcount=1&publishedfileids[0]=3851546048"
```

内容 CDN 比元数据慢几分钟，刚传完用 `workshop_download_item 4348910 <id>` 可能还是旧包；
下载后逐文件比 SHA256，本条的 6 个文件与 `dist/HeatNights-v1.0.0/` 完全一致。

## 4. 本地部署

```bash
bash HeatNights/scripts/build.sh      # 需先关游戏（DLL 被占用）
python tools/trust_local.py --folder "/f/SteamLibrary/steamapps/common/Probably Stolen/Mods/HeatNights" --id harness.heat-nights --dll HeatNightsMod.dll
```

`trust_local.py` 在仓库根的 `tools/`；本次 combined `e7d85cf4f80016cd75ef5be2320e499fc5157ebbb96099abef660f72ff4e0192`。
`build.sh` 会一起复制 `mod/Localization/*.csv` 和 `preview.png`。

## 5. 实机验收

1. 拿一件赃物（热度 25，比如价值 18–49 的物品）悬停：提示应为 **「[赃物（剩余 2 晚）]」**，
   颜色和位置与原来的「% 热度」行一致。
2. 睡一夜（物品热度 25 → 7）再看：应为 **「[赃物（剩余 1 晚）]」**；再过一夜这一行消失。
3. 找一件 100 热度的赃物（价值 ≥140，或豪华补给箱）：应显示 **「[赃物（剩余 6 晚）]」**。
4. 切英文：应显示 `[Stolen (2 nights left)]`；1 晚时是 `[Stolen (1 night left)]`。
5. 对照原版数值：同一件 100 热度的赃物，检查时被查出的几率仍是 100%、买入折扣仍是 −25%，
   说明只改了显示。

## 6. 怎么实现的（给后来人）

- **口径**：`StolenHelper.UpdateStolenItem` 每晚扣 `DEFAULT_HEAT_LOSS = 18`，扣到 ≤0 清掉
  `STOLEN_TAG`，所以剩余晚数 = `ceil(heat / 18)`。`src/HeatMath.cs` 就这一个公式，
  25→2、50→3、75→5、100→6；25 过一夜变 7，再算就是 1。
- **挂点**：`StolenHelper.CreateStolenItemTooltip` 的 Prefix（`src/StolenTooltipPatch.cs`）。
  非赃物返回 `true` 交给原版；赃物则写一行本地化文案并返回 `false`，拦住原版的「% 热度」。
  颜色仍用原版的 `RenderHandler.ColorPalette.LightRed`。
- **只改显示**：`STOLEN_VALUE_INT` 原样保留 0–100。这个整数在原版里同时当四种量用，
  所以归一化只做在提示层，数值层一个字节都没动：

  | 用途 | 位置 | 归一化后 |
  |---|---|---|
  | 检查时被查出的几率 | `GetFoundChance` → `RNG.Roll`（柜台 / 展示柜 / 搜查 6 处） | 不变 |
  | 销赃、交付的犯罪额 | `SecData.cs:595`、`:638` 的 `value × heat / 100` | 不变 |
  | 赃物买入折扣档 | `ApplyStolenDiscount` 的 ≤25/≤50/≤75/else | 不变 |
  | 卖赃声望倍率 | `GetStolenItemTradingRepBonus` 的 1.5/2/2.5/3× | 不变 |

- **原版 bug**：违禁等级存的是 `CONTRABAND_LEVEL` 的**字符串值**（`ContrabandHelper.InitContrabandItem`），
  `UpdateStolenItem` 却用 `item.IsTag("CONTRABAND_LEVEL_LOW")` 判断，永远不成立，
  所以「违禁品冷却更快」那段是死代码，实际恒 −18。本模组按 −18 算，和实际行为一致。
- **本地化**：`mod/Localization/{zh,en}.csv`，键 `heat.tooltip.many` / `heat.tooltip.one`
  （英文单复数）。中文两条同文；没有日/德/俄/法/西/波文件，会按加载器规则回落到英文。
