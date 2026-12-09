# 工坊上传步骤（水培芦苇保留有机废物模组）

> **当前状态（2026-12-10 02:04 +08）**：**已发布，公开**。
> 条目 **3852822120**，<https://steamcommunity.com/sharedfiles/filedetails/?id=3852822120>，
> `visibility=0`，版本 **1.0.2**。
> 本次上传输出 `Committing update...Success.`；API 回查 `file_size=126206`，与
> `dist/HydroreedMineralFilter-v1.0.2/` 8 个文件之和一致；解锁卡已换成 36×36 青蓝版。
> 已从 SteamCMD 重新下载核验：8 个文件 / 126,206 B，SHA256 全部与 `dist/HydroreedMineralFilter-v1.0.2/` 一致。

## 0. 已发布条目

| 项 | 值 |
|---|---|
| publishedfileid | `3852822120` |
| 页面 | <https://steamcommunity.com/sharedfiles/filedetails/?id=3852822120> |
| 可见性 | `0` 公开（API 回查） |
| 版本 | 1.0.2（`mod/manifest.xml`） |
| file_size | `126206` = `dist/HydroreedMineralFilter-v1.0.2/` 8 个文件之和 |
| 首次发布 | 2026-12-08 18:10（+08，`time_created 1796724613`） |
| 封面 | 1280×720 `mod/preview.png`（114,916 B，sha256 `81c0e4e1…`）；包内 640×360 缩略图 |
| 描述 | `packaging/workshop_description.txt`，3,169 UTF-8 字节，整段写进 vdf |
| 标签 | 本游戏没有定义工坊标签；API `tags` 为空是正常的，无需处理 |

发布后回查：

```bash
curl -sS --noproxy "*" -X POST "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/" \
  -d "itemcount=1&publishedfileids[0]=3852822120"
```

## 1. 打包

```bash
bash HydroreedMineralFilter/scripts/package.sh
```

产物在 `dist/`：

| 文件 | 用途 |
|---|---|
| `HydroreedMineralFilter-v1.0.2/` | 上传内容（8 文件 / 126,206 B：DLL、manifest、640×360 preview、README、两份语言包、两张物品贴图） |
| `HydroreedMineralFilter-v1.0.2.zip` | 手动安装包（116,126 B） |
| `SHA256SUMS.txt` | contentfolder 每个文件 + zip 的校验和 |
| `harness.hydroreed-mineral-filter.vdf` | SteamCMD 配置；`publishedfileid` 已写回 `3852822120` |
| `workshop_description.txt` | 工坊长描述副本 |
| `preview.png`（包内） | 640×360 缩略图；工坊封面用 `mod/preview.png` 的 1280×720 |

`package.sh` 会重跑 `gen_icon.py` 与 `make_cover.py`，校验封面 1280×720、包内 preview 640×360、
两份语言包、DLL/manifest、禁止载荷，再生成 vdf。后续更新会沿用 vdf 里的 id / visibility。

## 2. 上传

```bash
"C:/steamcmd/steamcmd.exe" +login zszzlzm +workshop_build_item \
  "C:/Users/zszzl/Documents/deepseek-harness/default-workspace/HydroreedMineralFilter/dist/harness.hydroreed-mineral-filter.vdf" +quit
```

成功标志 `Committing update...Success.`。SteamCMD 已把 id 写回 vdf；`packaging/workshop_id.txt` 是第二份记录。

## 3. 回查

- [x] API `file_size=126206` = 本地 contentfolder 之和
- [x] `visibility=0`，标题/描述/封面为「水培芦苇保留有机废物模组」
- [x] API 描述包含新段落「为什么需要它」（`Why it matters`）
- [x] 包内 `manifest.xml` 的 `<Name>` 与 `<ModVersion>` 正确
- [x] CDN 重新下载整包后 8 个文件 SHA256 与 `dist/HydroreedMineralFilter-v1.0.2/` 全部一致（126,206 B）
- [ ] 页面封面人眼确认：本机直连 `images.steamusercontent.com` 超时（已知网络问题），上传日志显示 `Uploading preview image...Success.`；以页面为准

## 4. 本地部署（开发用）

```bash
bash HydroreedMineralFilter/scripts/build.sh    # 先关游戏
python tools/trust_local.py --folder "F:/SteamLibrary/steamapps/common/Probably Stolen/Mods/HydroreedMineralFilter" \
  --id harness.hydroreed-mineral-filter --dll HydroreedMineralFilterMod.dll
```

当前组合信任 `246b7345…`，folderHash `cc6b32a4…`。DLL 被锁时 `build.sh` 会先失败并保证其它文件不动。

## 5. 后续更新

1. 改 `mod/manifest.xml` 的 `ModVersion`；
2. `CHANGENOTE="v1.0.2 …" bash HydroreedMineralFilter/scripts/package.sh`；
3. 用同一个 vdf 上传，回查 `file_size` 并重新下载比对。

> CDN 比元数据慢几分钟：刚传完可能还下到旧包，等几分钟再验。

## 6. v1.0.2 解锁卡更新（2026-12-10）

- 解锁卡 `Textures/Items/hmf_card.png`：**36×36**、12 色、461 B，sha256 `33ea15b2…`
- 模块图 `hmf_module.png`：16×64、12 色、573 B，sha256 `76a4fbe4…`（本轮未改）
- 包内 8 文件 / **126,206 B**；`HydroreedMineralFilter-v1.0.2.zip` **116,126 B**，sha256 `3222a407…`
- 封面 1280×720 / 114,916 B，sha256 `81c0e4e1…`；包内 640×360 / 103,026 B
- `package.sh` 新增校验：`hmf_card` 必须 36×36 且 12–14 色
- 上传：`Committing update...Success.`；API `result=1`、`visibility=0`、`file_size=126206`
- 已从 SteamCMD 重新下载：8 个文件 / 126,206 B，SHA256 全部与 `dist/HydroreedMineralFilter-v1.0.2/` 一致
