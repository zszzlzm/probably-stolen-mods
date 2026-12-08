# 买垃圾 — 工坊发布清单

> 当前：本地 v1.0.1，**未发布**（`dist/harness.junk-order.vdf` 里 `publishedfileid 0`）。
> 发布前先确认游戏版本、封面、日志三项。

## 1. 构建 / 打包

```bash
cd JunkOrder
bash scripts/build.sh              # 编译 + 部署到 Mods/JunkOrder（先关游戏）
bash scripts/package.sh            # 生成 dist/JunkOrder-v1.0.1 和 .vdf
```

`package.sh` 会强制校验：

- 工坊封面 `mod/preview.png` 1280×720、<1 MB
- 包内 `preview.png` 640×360、<400 KB
- manifest 的 `<Name>` 以「买垃圾」开头、`<ModVersion>` 与目录名一致
- manifest 列出 `1.0.1.2` 和 `JunkOrderMod.dll`
- 中英 `order.title` 分别是「买垃圾」「Buy Junk」
- 包内没有 exe/bat/ps1/额外 dll/压缩包

## 2. 上传（首次）

```powershell
& "C:\steamcmd\steamcmd.exe" `
  +login zszzlzm `
  +workshop_build_item "C:\Users\zszzl\Documents\deepseek-harness\default-workspace\JunkOrder\dist\harness.junk-order.vdf" `
  +quit
```

首次建议 `VIS_OVERRIDE=2`（隐藏）上传，检查页面后再 `VIS_OVERRIDE=0` 重传公开：

```bash
VIS_OVERRIDE=2 CHANGENOTE="v1.0.1 首次发布。" bash scripts/package.sh
```

检查点：

- SteamCMD 输出 `Create new workshop item ( PublishFileID <id>)` 或 `Committing update...Success.`
- `publishedfileid` 写回 vdf；`visibility` 按预期保留
- 页面封面是 1280×720 新封面，标题「买垃圾 / Buy Junk」
- 下载工坊条目后，7 个文件 SHA256 与 `dist/JunkOrder-v1.0.1/` 一致

## 3. 发布后

- 用 `ISteamRemoteStorage/GetPublishedFileDetails/v1/` 确认 `visibility`、`file_size`、`title`
- 工坊标签为空是正常的：本游戏没有定义标签，不要手动加
- 更新根 `README.md` 的条目链接和版本
- 把工坊 ID 写进 `packaging/workshop_id.txt`（本文件暂未创建，首次发布后补）
