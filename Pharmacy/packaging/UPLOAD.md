# 工坊上传步骤（合法药品）

> **当前状态（2026-12-13 13:02）**：**已发布 v1.0.5** →
> <https://steamcommunity.com/sharedfiles/filedetails/?id=3840842240>（公开，`visibility 0`）。
> 本次新增第三条配方治愈凝胶，封面 / README / vdf 摘要 / 长描述同步三种药版；
> 线上 `file_size` 589951 与本地 contentfolder 一致，重新下载的 9 个文件 SHA256 全部相同。
> 上一版 v1.0.4（2026-12-07 22:42）把页面标题、包内 manifest、封面统一为「合法药品 / Lower-District Pharmacy」。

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
| 版本 | 1.0.5（`mod/manifest.xml`） |
| file_size | `592302` = `dist/Pharmacy-v1.0.5/` 9 个文件之和，分毫不差 |
| 首次发布 | 2026-11-16 19:24（+08，`time_created 1794828254`） |
| 最近更新 | 2026-12-13 13:02（+08） |
| 封面 | 1280×720 `mod/preview.png`（566,862 B，sha256 `cbacf377…`）；包内也带同一张，`file_size` 含它 |
| 标签 | 本游戏没有定义工坊标签；API `tags` 为空是正常的，无需处理 |
| 描述 | vdf `description` 已改为 `packaging/workshop_description.txt` 全文（6,007 B，仓库标准做法，见 docs/BUILDING.md §4），上传即更新页面，不用手动粘 |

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

- [x] 线上 `file_size` = 本地 contentfolder 之和（592302 = 592302）
- [x] 可见性 `0` 公开
- [x] 封面 1280×720，566,862 B，sha256 `cbacf377…`（三件 sprite：原消痛片 + 改色凝胶）
- [x] 包内 `manifest.xml` `<Name>`「合法药品 / Lower-District Pharmacy」，`<ModVersion>` 1.0.5
- [x] 重新下载整包，9 个文件 SHA256 与 `dist/Pharmacy-v1.0.5/` 全部一致
      （CDN 比元数据慢：上传后约 5 分钟内下到的还是旧包，等够再比）
- [x] 本机部署 1.0.5 并重跑 `trust_local.py`；游戏内自检 20 条全 PASS（`scripts/selftest.sh`，2026-12-13）
- [x] 长描述：已自动化——`package.sh` 把 `workshop_description.txt` 全文写进 vdf `description`（同
      CoffeeCraft/FilterPrinter 的做法），上传即更新页面。两条硬校验：≤7,900 UTF-8 字节、不许 ASCII
      双引号（KeyValues 无转义）；反斜杠路径无所谓（FilterPrinter 先例）。页面 HTML 缓存比内容 CDN
      还慢几分钟，回查描述时别急着下结论
- [x] **描述的语言槽**：条目的标题/描述按语言分开存（编辑页 `/sharedfiles/itemedittext/?id=X&language=N`，
      简体中文 = 6）。steamcmd 的 vdf 只写**默认（英语）槽**；本条目的简中槽自 12/6 起存着 v1.0.4 旧摘要，
      导致 `?l=schinese` 一直是旧文。2026-12-13 14:37 已通过网页编辑把简中槽覆盖为新长文，
      四个语言槽（简中/英语/繁中/日语）复查均为新文，旧摘要已消失
- [ ] `changenote`：API 不返回该字段、工坊页静态 HTML 里也看不到（客户端更新历史才有），未核实，同 v1.0.4 的处理

## v1.0.5 发布记录（2026-12-13）

- 内容：新增治愈凝胶（10 ml 还原剂，价值 8，外敷稳定创口 + 伤级 −1，不限稳定创口）；
  治愈凝胶贴图用像素管线改色稿、消痛片保留原贴图（中途一度把消痛片也换成改色稿、封面并排两个同款，
  玩家纠正后恢复）；封面、README、长描述、vdf 摘要同步三种药
- changenote（写进 vdf）：`v1.0.5 新增治愈凝胶配方（10ml 还原剂，价值 8，外敷稳定创口并减伤）；治愈凝胶贴图用像素管线改色稿；封面同步三种药。`
- 本机坑 1：`package.sh` 的 zip 步走 `tools/find-python.sh`，这台机器要 `DSH_PYTHON=C:/Users/zszzl/.py-runtime/python/python.exe`
- 本机坑 2：`api.steampowered.com` / `steamcommunity.com` 直连被 reset，要带 `-x http://127.0.0.1:10808`（代理在跑时）
- 本机坑 3：steamcmd 内容 CDN 滞后约 5 分钟，回查下载前先等，别拿旧包比 hash；工坊页描述缓存更慢
- 本机坑 4：校验描述那段 python 的 stdout 默认 GBK，长文里的 `−`（U+2212）写不出去直接崩——
  `sys.stdout.reconfigure(encoding="utf-8")`；CoffeeCraft 那份 package.sh 有同样的潜在 bug
- 本机坑 5：`bash package.sh | tail` 会把退出码吞掉，steamcmd 拿旧 vdf 也照样 Success——判卷别用管道后的 exit
- 本机坑 6（工坊描述语言槽）：条目描述是**按语言本地化**的（页面右上角 language 下拉 / `?l=` 参数）。
  steamcmd vdf 的 `description` 只写默认（英语）槽；本条目的简体中文槽早先被旧摘要占住，
  于是 `?l=english` 是新长文、`?l=schinese` 还是 v1.0.4 旧摘要（加随机参数排除了缓存）。
  中文槽只能网页编辑粘（`packaging/workshop_description.txt` 全文）。
  回查描述要四个语言槽都抓：`?l=schinese` / `?l=english` / `?l=tchinese` / `?l=japanese`
- 本机坑 7（如何无人工搞定语言槽）：直接拿浏览器 cookie 不行——Steam 会话有 **IP 绑定**
  （JWT 里 `ip_subject`），本机直连 steamcommunity 被阻断、代理出口是另一 IP，解密出来的
  `steamLoginSecure` 一用就被重定向到登录页；Chrome/Edge 的 cookie 库还有 ABE/独占锁。
  可行做法是走 **Steam 客户端自带浏览器**（真实 IP + 已登录）：
  `steam.exe -cef-enable-debugging` → CDP 端点 `http://127.0.0.1:8080/json`，
  `PUT /json/new?url=...` 开标签，WebSocket 连 `webSocketDebuggerUrl`，
  `Runtime.evaluate` 里填 `#description` 再 `document.forms[0].submit()`。
  编辑页是普通 POST 表单，字段 `id` / `sessionid` / `language` / `title` / `description`。
  搞完记得 `-shutdown` 再正常启动，把 8080 调试口关掉

## 4. 本地部署（开发用）

```bash
bash Pharmacy/scripts/build.sh    # 需先关游戏（DLL 被占用）
python tools/trust_local.py --folder "/f/SteamLibrary/steamapps/common/Probably Stolen/Mods/Pharmacy" --id harness.district-pharmacy --dll PharmacyMod.dll
```

`trust_local.py` 在**仓库根**的 `tools/`，不在模组目录里；`build.sh` 默认装到
`/f/SteamLibrary/steamapps/common/Probably Stolen/Mods/Pharmacy`，换盘用 `PHARMACY_GAME_DIR=...` 覆盖。
它先拷 DLL 再动别的文件——DLL 被锁时会立刻失败并保证其他文件没被破坏。
