# 委托：给「下层药房」补一份 `packaging/UPLOAD.md`

> 立单：2026-12-03 · 委托原因：本机出网不通，查不到工坊条目的线上状态（文件大小、更新时间）。
> 本单只写文档，**不打包、不上传、不改代码**。做完把本文件删掉。

## 0. 可以直接粘贴给执行方的话

> 在 `C:/Users/zszzl/Documents/deepseek-harness/default-workspace/Pharmacy/` 里补一份 `packaging/UPLOAD.md`，
> 写法照 `ChemResale/packaging/UPLOAD.md` 与 `LuxuryNomoreInjector/packaging/UPLOAD.md` 的结构。
> 本地事实见 `Pharmacy/docs/HANDOFF_upload.md` §1，线上状态自己用 Steam 公开接口查（§2）。
> 只写文档，不要跑 `package.sh`，不要上传，不要改 `manifest.xml` / `.vdf` / `src/`。

## 1. 本地已经确定的事实（不用再查）

| 项 | 值 | 出处 |
|---|---|---|
| 模组 id | `harness.district-pharmacy` | `mod/manifest.xml` |
| 名称 | 下层药房 / Lower-District Pharmacy | 同上 |
| 版本 | **1.0.3** | 同上 |
| 工坊条目 | **3840842240** | `dist/harness.district-pharmacy.vdf`、根 `README.md` |
| vdf 里的可见性 | `0`（公开） | `dist/harness.district-pharmacy.vdf` |
| vdf 的 contentfolder | `dist/Pharmacy-v1.0.3` | 同上 |
| vdf 的 changenote | `v1.0.3 澄心剂贴图更新：新的 16×16 精灵，工坊封面同步换图。` | 同上 |
| 打包脚本 | `scripts/package.sh`（带 `VIS_OVERRIDE`，第 115 行） | 目录里 |
| 已有产物 | `dist/Pharmacy-v1.0.{1,2,3}/` + 三个 zip + `SHA256SUMS.txt` + `workshop_description.txt` | 目录里 |
| packaging 已有的文件 | `README.txt`（玩家安装说明）、`workshop_description.txt` | 目录里 |

内容概况（写进文档开头用）：化学精制机上的两条配方——澄心剂（0.8 ml 梦帽菇萃取液，价值 12）与消痛片（0.08 ml 芬太，价值 20），带医疗品/麻醉品/烟酒类标签，无违禁品标签。

## 2. 需要联网确认的四项

匿名 GET 即可（条目公开）：

```bash
curl -s -X POST "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/" \
  -d "itemcount=1&publishedfileids[0]=3840842240"
```

从返回里取：

| 字段 | 用来写什么 |
|---|---|
| `visibility` | 确认仍是 `0`；若不是，**如实写**，别照抄 vdf |
| `file_size` | 写进「已发布条目」表（对照本地 contentfolder 的文件总和） |
| `time_updated` | 换算成日期，写「最近一次更新」 |
| `short_description` / `description` 是否存在 | 确认长描述确实由 vdf 写进去了，不是空的 |

四项里有任何一项查不到，就在文档里写「未核实（原因）」，**不要猜**。

## 3. 文档要写哪几节

照 `ChemResale/packaging/UPLOAD.md` 的骨架，六节：

1. 开头状态块：条目 id、可见性、最新版本、上传时间（取自 §2）
2. §0 已发布条目表：publishedfileid / 页面链接 / 可见性 / file_size / 封面规格
3. §1 打包：`bash Pharmacy/scripts/package.sh`，产物表（目录名以实际为准）
4. §2 首次上传与后续更新：说明「已上传过的条目要带 `VIS_OVERRIDE=0`，否则会被改回隐藏」——**这条对本模组尤其重要，vdf 里现在是 0，但 `package.sh` 会沿用旧值，别让下一次打包把它改回去**
5. §3 上线前检查清单
6. §4 本地部署：`bash scripts/build.sh` + `tools/trust_local.py --folder ... --id harness.district-pharmacy --dll ...`

`tools/trust_local.py` 在**仓库根**的 `tools/`，不在模组目录里。

## 4. 禁止项

- 不跑 `package.sh`（会重写 `dist/` 与 vdf）
- 不上传、不登录 SteamCMD
- 不改 `manifest.xml`、`dist/*.vdf`、`src/`、`mod/`
- 不顺手改根 `README.md` 的模组表（版本与 id 已经是对的）
- 写完删掉本文件 `Pharmacy/docs/HANDOFF_upload.md`

## 5. 完成后自检

- [ ] `Pharmacy/packaging/UPLOAD.md` 存在，六节齐全
- [ ] 里面每个数字都能指回 §1 的本地文件或 §2 的接口返回
- [ ] 没有「剩余两步：改公开」这类已完成却还挂着的待办
- [ ] 本文件已删除
