# 买垃圾 — 工坊发布清单

> **当前状态（2026-12-10 02:03 +08）**：**已发布，公开**。
> 条目 **3852851841**，<https://steamcommunity.com/sharedfiles/filedetails/?id=3852851841>，
> `visibility=0`，版本 **1.0.2**。
> 本次上传输出 `Committing update...Success.`；API 回查 `file_size=100728`，与
> `dist/JunkOrder-v1.0.2/` 7 个文件之和一致；描述包含「为什么需要它」段落。
> v1.0.1 首次发布时先隐藏上传拿到条目 id，再改 `visibility 0` 重传；本次沿用同一 id。

## 0. 已发布条目

| 项 | 值 |
|---|---|
| publishedfileid | `3852851841` |
| 页面 | <https://steamcommunity.com/sharedfiles/filedetails/?id=3852851841> |
| 可见性 | `0` 公开（API 回查） |
| 版本 | 1.0.2（`mod/manifest.xml`） |
| file_size | `100728` = `dist/JunkOrder-v1.0.2/` 7 个文件之和 |
| 首次发布 | 2026-12-08 19:52（+08，`time_created 1796730743`） |
| 封面 | 1280×720 `mod/preview.png`（90,849 B，sha256 `46027ca7…`）；包内 640×360 缩略图 |
| 描述 | `packaging/workshop_description.txt`，2,509 UTF-8 字节，整段写进 vdf |
| 标签 | 本游戏没有定义工坊标签；API `tags` 为空是正常的 |

发布后回查：

```bash
curl -sS --noproxy "*" -X POST "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/" \
  -d "itemcount=1&publishedfileids[0]=3852851841"
```

## 1. 构建 / 打包

```bash
cd JunkOrder
bash scripts/build.sh              # 编译 + 部署到 Mods/JunkOrder（先关游戏）
bash scripts/package.sh            # 生成 dist/JunkOrder-v<版本> 和 .vdf
```

`package.sh` 会强制校验：

- 工坊封面 `mod/preview.png` 1280×720、<1 MB
- 包内 `preview.png` 640×360、<400 KB
- manifest 的 `<Name>` 以「买垃圾」开头、`<ModVersion>` 与目录名一致
- manifest 列出 `1.0.1.2` 和 `JunkOrderMod.dll`
- 中英 `order.title` 分别是「买垃圾」「Buy Junk」
- 包内没有 exe/bat/ps1/额外 dll/压缩包

## 2. 更新流程

`dist/harness.junk-order.vdf` 已经写回 `publishedfileid 3852851841` 和 `visibility 0`；
以后更新直接打包上传同一个 vdf：

```powershell
& "C:\steamcmd\steamcmd.exe" `
  +login zszzlzm `
  +workshop_build_item "C:\Users\zszzl\Documents\deepseek-harness\default-workspace\JunkOrder\dist\harness.junk-order.vdf" `
  +quit
```

`CHANGENOTE="v1.0.2 …"` 可覆盖 vdf 里的更新说明。

## 3. 回查

- [x] API `file_size=104963` = 本地 contentfolder 之和
- [x] `visibility=0`，标题「买垃圾 / Buy Junk」
- [x] API 描述包含「为什么需要它」段落
- [x] 包内 `manifest.xml` 的 `<ModVersion>` 为 `1.0.1`
- [x] 重新下载整包，7 个文件 SHA256 与 `dist/JunkOrder-v1.0.1/` 全部一致（104,963 B）
- [ ] 页面封面人眼确认：本机直连 `images.steamusercontent.com` 超时；上传日志显示 `Uploading preview image...Success.`

### v1.0.2

- [x] API `file_size=100728` = `dist/JunkOrder-v1.0.2/` 7 个文件之和
- [x] `visibility=0`，标题「买垃圾 / Buy Junk」，`<ModVersion>` 为 1.0.2
- [x] 包内 `jo_scrap.png` 36×36 / 31 色
- [x] CDN 重新下载整包后 7 个文件 SHA256 与 `dist/JunkOrder-v1.0.2/` 全部一致（100,728 B）

## 4. 本地部署

```bash
bash JunkOrder/scripts/build.sh    # 先关游戏
python tools/trust_local.py --folder "F:/SteamLibrary/steamapps/common/Probably Stolen/Mods/JunkOrder" \
  --id harness.junk-order --dll JunkOrderMod.dll
```

当前组合信任 `de86ff7e…`，folderHash `5928d668…`。

## 5. v1.0.2 新图标包（2026-12-10）

- 版本 `1.0.2`；`Textures/Items/jo_scrap.png` **36×36**、31 色、1,036 B，sha256 `1836f1ac…`
- 包内 7 个文件、合计 **100,728 B**；`JunkOrder-v1.0.2.zip` **94,033 B**，sha256 `e8853521…`
- 工坊封面 `mod/preview.png` 1280×720、90,849 B，sha256 `46027ca7…`；包内 640×360、83,900 B
- `dist/harness.junk-order.vdf` 已指向 `dist/JunkOrder-v1.0.2`，保留 `publishedfileid 3852851841`、`visibility 0`
- `package.sh` 新增校验：图标必须 36×36 且 ≤32 色
- **状态：已上传成功**（`Committing update...Success.`），API `file_size=100728`、`visibility=0`
- 已从 SteamCMD 重新下载：7 个文件 / 100,728 B，SHA256 全部与 `dist/JunkOrder-v1.0.2/` 一致
