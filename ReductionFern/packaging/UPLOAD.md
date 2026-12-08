# 工坊上传步骤（还原剂蕨）

> **当前状态（2026-12-08 19:39 +08）**：已上架，条目 **3844217940**，`visibility 0`（公开），**v0.1.5 已上传**。
> 内容 11 文件 **262,260 字节**，`Committing update...Success.`，API 回查 `file_size=262260`。
> 描述已改为 `packaging/workshop_description.txt` 全文（6,453 UTF-8 字节，中英双语），不再用 220 字符短摘要。
> v0.1.5：孢子发放顺序统一为「库存 → 后柜台 → 前柜台」；展示柜 / 夜间地面不再作为兜底。
> `dist/harness.reduction-fern.vdf` 里的 `publishedfileid` / `visibility` 会由 `package.sh` 沿用，更新时不会新建条目。
> 链接：https://steamcommunity.com/sharedfiles/filedetails/?id=3844217940

## 0. 已发布条目

| 项 | 值 |
|---|---|
| publishedfileid | `3844217940` |
| 可见性 | `0` 公开（API 回查） |
| 版本 | 0.1.5（`mod/manifest.xml`） |
| file_size | `262260` = `dist/ReductionFern-v0.1.5/` 11 个文件之和 |
| 封面 | 1280×720 `mod/preview.png`（711,508 B，sha256 `2578e9f2…`）；包内 640×360 缩略图（227,938 B） |
| 描述 | `packaging/workshop_description.txt`，6,453 UTF-8 字节，整段写进 vdf |
| 标签 | 本游戏没有定义工坊标签；API `tags` 为空是正常的 |

发布后回查：

```bash
curl -sS --noproxy "*" -X POST "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/" \
  -d "itemcount=1&publishedfileids[0]=3844217940"
```

## 1. 打包

```bash
bash ReductionFern/scripts/package.sh
```

产物在 `dist/`：

| 文件 | 用途 |
|---|---|
| `ReductionFern-v0.1.5/` | 上传给 Steam 的 contentfolder（11 文件 / 262,260 B） |
| `ReductionFern-v0.1.5.zip` | 给不在工坊下载的人手动安装（247,980 B） |
| `SHA256SUMS.txt` | 每个文件的校验和 |
| `harness.reduction-fern.vdf` | SteamCMD 用的条目配置 |
| `workshop_description.txt` | 工坊描述长文（现在整段进 vdf） |

脚本会自己跑：构建、重新生成封面（1280 全画质 + 640 小图）、语言包一致性检查、干净组装、校验（5 张精灵 / 2 个语言包 / 包内 preview 必须是 640×360 / manifest 列了 DLL / 无禁用载荷）、压 zip、算 sha256、写 vdf。

**关键一点**：工坊的 `file_size` 只统计 contentfolder，所以包内只放 640×360 的 `preview.png`；1280×720 全画质封面放在 `mod/preview.png`，只通过 VDF 的 `previewfile` 上传，不进包。

## 2. 上传

```bat
C:\steamcmd\steamcmd.exe +login <账号> +workshop_build_item "C:\Users\zszzl\Documents\deepseek-harness\default-workspace\ReductionFern\dist\harness.reduction-fern.vdf" +quit
```

成功标志：`Committing update...Success.`。vdf 里的 `publishedfileid` 已固定为 `3844217940`，`visibility` 固定为 `0`，更新不会新建条目。

## 3. 回查

- [x] API `file_size=262260` = 本地 contentfolder 之和
- [x] `visibility=0`，标题「还原剂蕨 / Reduction Fern」
- [x] API 描述为全文（4,857 字符），不再是短摘要
- [x] 包内 `manifest.xml` 的 `<ModVersion>` 为 `0.1.5`
- [ ] CDN 重新下载整包后 11 个文件 SHA256 与 `dist/` 一致（刚上传后仍可能拿到 v0.1.4 旧包，等几分钟再验）
- [ ] 页面封面人眼确认：本机直连 `images.steamusercontent.com` 超时；上传日志显示 `Uploading preview image...Success.`

## 4. 更新流程（以后）

1. 改完代码/文案 → 改 `manifest.xml` 的 `ModVersion` → `CHANGENOTE="v0.1.6 ..." bash scripts/package.sh`。
2. 传同一个 vdf（id 已固定）。
3. 别把 `.bak` 留在 `Mods/` 里，加载器会扫描重复 id。

## 5. 安全

- `C:\steamcmd\logs\console_log.txt` 会把 `+login<账号><密码>` 明文写进日志，事后要脱敏并考虑改密码。
- 上传前把 `dist/` 之外的东西都当草稿；只有 `ReductionFern-v0.1.5/` 里的内容会进包。
