# 工坊上传步骤（简单热度）

> **当前状态（2026-12-06 21:46）**：**已发布，公开**。条目 **3851546048**，`visibility=0`，
> **v1.0.1** 内容 **127,758 字节**（6 文件，`Committing update...Success.`）；API 回查
> `file_size=127758`、描述 1,506 字符（2,003 UTF-8 字节，整段写进 vdf，中英都在），
> 标题、描述 h1、封面、包内 manifest 全部是「简单热度」；工坊下载 6 个文件与本地逐字节一致。
> **tags 为空是正常的**：本游戏没有定义工坊标签（页面无入口、别的模组也全是空），无需处理。
> id 同时记在 **`packaging/workshop_id.txt`**（入库，权威）；`package.sh` 优先读 dist 里的 vdf，
> vdf 丢了就从那份文件恢复，避免重建时再新建一个重复条目。

> **2026-12-06 改名收尾**：v1.0.1 已把工坊的描述 h1、封面、包内 manifest 全部刷成「简单热度」；
> 页面标题本来就是新名。本地 `Mods/HeatNights` 也同步到 1.0.1（combined `49c1aedc…`），
> 旧的 v1.0.0 包不再保留。

> **2026-12-08 1.0.2（open_beta 专用，未发布）**：本地 1.0.2 已部署并实测通过，
> 扫描器放行（无反射，直接引用 `RepackagerHelper`）。**工坊仍是 1.0.1（0.46D），这版不要上传**：
> 0.46D 没有 `RepackagerHelper`，会加载失败。等 open_beta 转正式版后，用正式版 `Managed` 重编，
> 把 `manifest.xml` 的 `GameVersions` 从 `1.0.1.2` 改成正式版号，`README.txt` /
> `workshop_description.txt` 里「需要 0.46D」同步改，再按 §1 打包。
> 原因、改动和验收清单见 `docs/HANDOFF.md` §8；现在 `packaging/README.txt` 仍是 1.0.1 文案。

> **2026-12-11 正式版已到（1.0.1.5，Junker 更新），上述待办已处理**：对正式版 `Managed` 重编（14/14 PASS）并部署；
> `manifest.xml` 的 `GameVersions` 是**追加** `<Version>1.0.1.5</Version>`、保留 `1.0.1.2` / `1.0.1.4`
> （前缀匹配新旧都认，见 `docs/UPDATE-PLAYBOOK.md` §8.4，不是「替换」）；
> `README.txt` / `workshop_description.txt` 的版本行已同步为 `1.0.1.2 / 1.0.1.4 / 1.0.1.5`。
> 工坊上传按 §8.7 与其余 13 个模组一起做，一次弹完「重新审核」。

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
| `HeatNights-v1.0.1/` | 上传给 Steam 的 contentfolder（DLL / manifest / preview / README / `Localization/{zh,en}.csv`） |
| `HeatNights-v1.0.1.zip` | 给不在工坊下载的人手动安装 |
| `SHA256SUMS.txt` | 每个文件 + zip 的校验和 |
| `harness.heat-nights.vdf` | SteamCMD 用的条目配置 |
| `workshop_description.txt` | 工坊描述全文（中文正文 + 英文附录） |

## 2. 校验拦了什么

| 检查 | 判据 |
|---|---|
| 封面 | 1280×720、< 1 MB（现在 118,983 B） |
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
下载后逐文件比 SHA256，本条的 6 个文件与 `dist/HeatNights-v1.0.1/` 完全一致。

## 4. 本地部署

```bash
bash HeatNights/scripts/build.sh      # 需先关游戏（DLL 被占用）
python tools/trust_local.py --folder "/f/SteamLibrary/steamapps/common/Probably Stolen/Mods/HeatNights" --id harness.heat-nights --dll HeatNightsMod.dll
```

`trust_local.py` 在仓库根的 `tools/`；v1.0.1 本地 combined `49c1aedcb71e1282b5dbb10518e30cbe4afe1d891a8887f076c138798c05046f`。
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
