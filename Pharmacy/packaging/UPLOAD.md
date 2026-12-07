# 工坊上传步骤（合法药品）

> **当前状态（2026-12-07 22:50）**：**已发布 v1.0.4** →
> <https://steamcommunity.com/sharedfiles/filedetails/?id=3840842240>（公开，`visibility 0`）。
> 本次把页面标题、包内 `manifest.xml`、封面统一为「合法药品 / Lower-District Pharmacy」，
> 线上 `file_size` 582244 与本地 contentfolder 逐字节一致，重新下载的 8 个文件 SHA256 全部相同。

> **2026-12-06 12:55 改名**：工坊页面标题先手动从「下层药房」改为「合法药品 / Lower-District Pharmacy」
> （起因：同类模组「合法药物拓展」更直观）。当时包内 manifest、封面、长描述仍是旧名，没有重传。
> **2026-12-07 22:42 的 v1.0.4 上传补齐了 manifest 与封面**，vdf 标题也随之固定为新名。
> 页面描述正文仍是 vdf 里的两句摘要：`packaging/workshop_description.txt`（5 KB 全文）
> **不会**自动写进页面，需要时只能手动粘（§3 最后一项）。

## 0. 已发布条目

| 项 | 值 |
|---|---|
| publishedfileid | `3840842240` |
| 页面 | <https://steamcommunity.com/sharedfiles/filedetails/?id=3840842240> |
| 可见性 | `0` 公开（API 回查，与 `dist/*.vdf` 一致） |
| 版本 | 1.0.4（`mod/manifest.xml`） |
| file_size | `582244` = `dist/Pharmacy-v1.0.4/` 8 个文件之和，分毫不差 |
| 首次发布 | 2026-11-16 19:24（+08，`time_created 1794828254`） |
| 最近更新 | 2026-12-07 22:42（+08，`time_updated 1796654565`） |
| 封面 | 1280×720 `mod/preview.png`（565,307 B，sha256 `B9744667…`）；包内也带同一张，`file_size` 含它 |
| 标签 | 本游戏没有定义工坊标签；API `tags` 为空是正常的，无需处理 |
| 描述 | 线上 `description` 就是 vdf 里那两句摘要；`packaging/workshop_description.txt`（5,024 B 长文）**没有**写进页面 |

发布后回查（匿名 GET 即可，公开条目）：

```bash
curl -sS --noproxy "*" -X POST "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/" \
  -d "itemcount=1&publishedfileids[0]=3840842240"
```

> 环境坑：壳里常驻 `http_proxy=http://127.0.0.1:10808`，代理没起时 curl 会直接
> `Failed to connect ... over proxy`，加 `--noproxy "*"` 走直连即可。

## 1. 打包

```bash
bash Pharmacy/scripts/package.sh
```

产物在 `dist/`：

| 文件 | 用途 |
|---|---|
| `Pharmacy-v1.0.4/` | 上传给 Steam 的 contentfolder（8 个文件 / 582,244 B：DLL、manifest、1280×720 preview、README、两份语言包、两张 16×16 贴图） |
| `Pharmacy-v1.0.4.zip` | 给不在工坊下载的人手动安装（575,748 B） |
| `SHA256SUMS.txt` | contentfolder 每个文件 + zip 的校验和 |
| `harness.district-pharmacy.vdf` | SteamCMD 用的条目配置 |
| `workshop_description.txt` | 工坊长描述副本（见 §3，需手动粘贴） |

脚本自己跑：构建（`dotnet build -c Release -o build`）→ 干净组装 → 校验 → 压 zip → 算 sha256 → 写 vdf。
校验项：preview 必须 <1 MB、至少 2 份语言包且非空、至少 2 张物品贴图、manifest 必须列出 `PharmacyMod.dll` 且有 `<Capabilities>`、包内禁止 exe/bat/cmd/ps1/js/vbs/lnk/zip/7z/rar/psd/aseprite/pdb 以及除 `PharmacyMod.dll` 以外的 dll。

封面不会由 `package.sh` 重绘。改名或换版本号后要单独跑一次：

```bash
python Pharmacy/scripts/make_cover.py Pharmacy/refs/gen/keyart.png
```

脚本从 `mod/manifest.xml` 读版本号画在封面左下角，标题汉字也写死在脚本里（`make_cover.py:84`）。

## 2. 首次上传与后续更新

**首次**（新条目才有这一步）：

1. `.vdf` 里 `publishedfileid` 保持 `"0"`、`visibility` 先 `"2"`（隐藏），传完在页面检查。
2. `C:\steamcmd\steamcmd.exe +login <账号> +workshop_build_item "C:\Users\zszzl\Documents\deepseek-harness\default-workspace\Pharmacy\dist\harness.district-pharmacy.vdf" +quit`
3. 首次发布要在浏览器里接受创意工坊协议。成功标志 `Committing update...Success.`、退出码 0。
4. SteamCMD 会把新 id 直接写回 `.vdf`；`package.sh` 之后沿用。

**后续更新**（本模组已经是这种状态）：

`package.sh:92-97` 会先读旧 vdf，**沿用其中的 `publishedfileid` 和 `visibility`**，所以条目已公开时直接打包仍是 `0`，不会被改回隐藏；只有 vdf 丢失或读不到时才回落到 `publishedfileid 0` / `visibility 2`。

- 想强制指定可见性：`VIS_OVERRIDE=0 bash Pharmacy/scripts/package.sh`
- 想写更新说明：`CHANGENOTE="v1.0.4 …" bash Pharmacy/scripts/package.sh`，默认是 `v$VER 更新。`
- vdf 的 `description` 是 `package.sh` 里**写死的两句摘要**（第 110 行），不是从 `workshop_description.txt` 读的；改摘要得改脚本。

> 上传后内容 CDN 比元数据慢几分钟：刚传完用 `workshop_download_item 4348910 3840842240`
> 可能还下到旧包（v1.0.4 这次等了约 5 分钟才换成 582,244 B），等几分钟再验。

## 3. 上线前检查

- [x] 线上 `file_size` = 本地 contentfolder 之和（582244 = 582244）
- [x] 可见性 `0` 公开
- [x] 封面 1280×720，565,307 B，sha256 `B9744667…`；从 CDN 下载的预览图同 hash
- [x] 工坊标签：本游戏未定义标签，API `tags` 为空属正常，无需处理
- [x] 包内 `manifest.xml` 的 `<Name>` 已是「合法药品 / Lower-District Pharmacy」，`<ModVersion>` 1.0.4
- [x] 重新下载整包，8 个文件 SHA256 与 `dist/Pharmacy-v1.0.4/` 全部一致
- [ ] 长描述：页面现在只有 vdf 的两句摘要；`packaging/workshop_description.txt`（5,024 B，中文正文 + 英文附录）要手动粘进页面。它不走 vdf，所以文中的 ASCII 引号无妨；真正写进 vdf `description` 的文本才不能有 ASCII 双引号（会截断 KeyValues）
- [ ] `changenote` 是否已显示为 v1.0.4：API 不返回该字段，未核实
- [x] 本机部署 1.0.4 并重跑 `trust_local.py`（combined `8f9d8cf4…`）；游戏内实测两条配方正常（2026-12-07）

## 4. 本地部署（开发用）

```bash
bash Pharmacy/scripts/build.sh    # 需先关游戏（DLL 被占用）
python tools/trust_local.py --folder "/f/SteamLibrary/steamapps/common/Probably Stolen/Mods/Pharmacy" --id harness.district-pharmacy --dll PharmacyMod.dll
```

`trust_local.py` 在**仓库根**的 `tools/`，不在模组目录里；`build.sh` 默认装到
`/f/SteamLibrary/steamapps/common/Probably Stolen/Mods/Pharmacy`，换盘用 `PHARMACY_GAME_DIR=...` 覆盖。
它先拷 DLL 再动别的文件——DLL 被锁时会立刻失败并保证其他文件没被破坏。
