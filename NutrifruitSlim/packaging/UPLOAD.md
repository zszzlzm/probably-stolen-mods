# 工坊上传步骤（小营养果）

> **当前状态（2026-12-05 18:59）**：**已发布，公开**。条目 **3851092529**，`visibility=0`，
> v1.0.0 内容 **101,194 字节**（5 文件，`Committing update...Success.`）；API 回查
> `file_size=101194`、描述 1,254 字符（整段写进 vdf，中英都在），工坊下载 5 个文件与本地逐字节一致。
> id 同时记在 **`packaging/workshop_id.txt`**（入库，权威）；`package.sh` 优先读 dist 里的 vdf，
> vdf 丢了就从那份文件恢复，避免重建时再新建一个重复条目。

## 1. 打包

```bash
bash NutrifruitSlim/scripts/package.sh
```

脚本依次做：Release 构建 → 重出封面（`scripts/make_cover.py`，按 `docs/RETROSPECTIVE.md` §4.3 版式）
→ 干净组装 → 校验 → 压 zip → sha256 → 写 vdf。

| 文件 | 用途 |
|---|---|
| `NutrifruitSlim-v1.0.0/` | 上传给 Steam 的 contentfolder（DLL / manifest / preview / README / `Textures/Items/nf_huge.png`） |
| `NutrifruitSlim-v1.0.0.zip` | 给不在工坊下载的人手动安装 |
| `SHA256SUMS.txt` | 每个文件 + zip 的校验和 |
| `harness.nutrifruit-slim.vdf` | SteamCMD 用的条目配置 |
| `workshop_description.txt` | 工坊描述全文（中文正文 + 英文附录） |

## 2. 校验拦了什么

| 检查 | 判据 |
|---|---|
| 封面 | 1280×720、< 1 MB（现在 90,158 B） |
| 物品贴图 | `nf_huge.png` 必须存在且是 **32×32 RGBA**（它就是 2×2 的来源：`BuildShapeFromSprite` 按 16 px 一格数） |
| manifest | 必须有 `<Capabilities>`、`<Assembly>NutrifruitSlimMod.dll</Assembly>`、ID 不变 |
| 必需文件 | README.txt / preview.png / DLL 都不能缺 |
| 违禁载荷 | 不含 exe/bat/cmd/ps1/js/vbs/lnk/zip/psd/aseprite/pdb，除本模组 DLL 外无其它 dll |

## 3. 上传

```bash
"C:/steamcmd/steamcmd.exe" +login zszzlzm +workshop_build_item \
  "C:/Users/zszzl/Documents/deepseek-harness/default-workspace/NutrifruitSlim/dist/harness.nutrifruit-slim.vdf" +quit
```

首次会新建条目、要求接受创意工坊协议，并把新 `publishedfileid` 写回 vdf。上传后回查：

```bash
curl -sS --noproxy "*" -X POST "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/" \
  -d "itemcount=1&publishedfileids[0]=<新 id>"
```

工坊标签要手动加（建议 Utilities / Gameplay，中英各一份）。内容 CDN 比元数据慢几分钟，
刚传完用 `workshop_download_item 4348910 <id>` 可能还是旧包。

## 4. 本地部署

```bash
bash NutrifruitSlim/scripts/build.sh      # 需先关游戏（DLL 被占用）
python tools/trust_local.py --folder "/f/SteamLibrary/steamapps/common/Probably Stolen/Mods/NutrifruitSlim" --id harness.nutrifruit-slim --dll NutrifruitSlimMod.dll
```

`trust_local.py` 在仓库根的 `tools/`。`build.sh` 会一起复制 `Textures/Items/nf_huge.png`。

## 5. 实机验收

1. 用**新档**或者先买一颗巨型营养果；把「巨型营养果」收进仓库，确认它占 **2×2**（和大型果一样），
   图标是那张缩小的紫色果子，悬停名字仍是「巨型营养果」、价值 32 cr。
2. 存档 → 退回主菜单 → 读档：果子图标不应变成问号/占位图（`useSpriteFromMod` 靠 `onLoaded` 补）。
3. 老存档里原本就有的 3×3 巨型果：保持 3×3，这是预期（不就地改小）。

## 6. 怎么实现的（给后来人）

- 形状不是存起来的字段：`GameItem.BuildShapeFromSprite` 按贴图像素 ÷ `UISettings.current.gridSize`
  （16 px）逐格数 alpha，48×48 → 3×3、32×32 → 2×2。所以「只改形状」不行——图标按贴图原始尺寸画，
  会盖到隔壁格子。
- `src/HugeNutrifruitPatch.cs`：`PreBuiltItemHelper.CreateNutrifruitHuge` 的 postfix 里
  `SetSpriteAndShapeFromMod(ModId, "nf_huge")`，形状随之变 2×2；价值/成分/卡路里由原版工厂写，没碰。
- `HydroponicDirectory.Nutrifruit` 的 postfix 只登记 `onLoaded`：读档时 `SaveManager` 只调
  `SetSprite(atlas, path)`，`useSpriteFromMod` 不写进存档，不补一次就会落到占位图。handler 里
  只处理 `spritePath == nf_huge` 的果子，老存档的原版巨型果（`nutrifruit_xl`）跳过。
- `mod/Textures/Items/nf_huge.png` 不是另画的图：32×32 的轮廓取自原版**大型果**（那张本来就是按 32 格手绘的，边线干净），配色与阴影按巨型果 48×48 原图的归一化坐标映射，再压一圈 1px 深色描边。直接 2/3 缩放会把 1px 手绘边线压成 2px 高的台阶（就是第一版那个「刺猬」），所以没有用缩放。
- 生成脚本 `scripts/make_sprite.py`：先从游戏资产导出两张原版图到 `refs/vanilla/`（命令见脚本 docstring），再跑一次即可复现；`refs/` 不进仓库，PNG 本身入库。
