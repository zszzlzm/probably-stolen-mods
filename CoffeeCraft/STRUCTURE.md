<!-- doc: level=L0 code=X authority="目录职责、命名、草稿与归档、改动流程" -->
# 结构规范

> **路径与命名的唯一标准**：新建目录 / 新建文件 / 挪文件之前先看这里。改结构 = 先改本文件，再动盘，最后跑 `scripts/check_layout.py`（`check_docs.py` 会自动带上它）。
> 2026-12-01 立。骨架照抄小说项目 `02_文档/工具与流程/文件与命名规范.md`，内容按本项目重写。

## 1. 一级目录（放什么 / 不许放什么）

| 目录 | 放什么 | 不许放什么 | 入库 |
|---|---|---|---|
| `src/` | 模组 C# 源码，一个文件一类 | 数据、图、脚本 | 是 |
| `mod/` | **真正发出去的东西**：`manifest.xml`、`Localization/`、`Textures/`、`Books/`、`Sounds/` | 中间产物、草稿图 | 是 |
| `scripts/` | 长期维护的脚本：构建、部署、守卫、生成器、账本 | 一次性试手、`.retired`、数据 | 是 |
| `tools/` | 不随模组发布的本机工具（`PriceTable`：把 `src/Price.cs` 编成控制台） | 任何要打进 mod 的东西 | 只入源码 |
| `docs/implemented/` | 已实现的机器规格（R / G / B）、`PLAN_implemented` | 未采用的方案 | 是 |
| `docs/archive/` | 被取代的文档与脚本，头部写 `status=superseded` 或一行说明 | 现行权威 | 是 |
| `prompts/` | 生图 / 生文提示词 | 成品图 | 是 |
| `delivery/` | 交付包（zip） | 源文件 | zip 忽略 |
| `art/` | 画图迭代稿、放大图、用户照片裁切 | 成品贴图（在 `mod/Textures/`） | 忽略 |
| `refs/` | 生图参考、候选图 | 成品 | 忽略 |
| `tmp/` | **草稿区**：报告、一次性探针、账本的中间产物；可随时清空 | 任何还要用的东西 | 忽略 |
| `build/` `obj/` | dotnet 产物 | 手写文件 | 忽略 |

根目录只放：`README.md`、`STRUCTURE.md`、`PLAN.md`、`IMPLEMENTED.md`、`RETROSPECTIVE.md`、`DECISIONS.md`、五份 `APPENDIX_*.md`、`SPRITE_PIPELINE.md`、两份美术需求单（`MANUAL_ART_BRIEF.md`、`SCENARIO_ICON_BRIEF.md`）、`MANUAL_TEXT.md`、`CoffeeCraft.csproj`。

## 2. 根目录 md 的两种身份

| 身份 | 判据 | 谁管 |
|---|---|---|
| 登记文档 | 在 `scripts/check_docs.py` 的 `DOCS` 里 | 必须有 banner、一个 H1、§ 引用不断链（R3–R5） |
| 生成物 | 文件头写明「由 `scripts/xxx.py` 生成」，只此一个：`MANUAL_TEXT.md` | 账本 `verify_strings_sync.py` 每次比对 |

不属于这两类的 md 不许放根目录——需求单也算登记文档（见 `MANUAL_ART_BRIEF.md`）。

## 3. 命名

- 文件名 ASCII、小写、下划线；中文只出现在文档正文里。
- 版本号写 `_v{N}`（`manual_art_v1.zip`）；**不许**带日期、带空格、带模型名。
- 一个脚本一个职责；`foo2.py`、`bar_v2.py` 这种迭代名不许留在 `scripts/`——要么并回去，要么进 `tmp/`（要留就改名）。
- `.retired` / `.bak` / `.orig` / `~` **一律不许留在仓库里**：要留就 `git mv` 进 `docs/archive/`，不要就删。

## 4. 草稿、长期、归档

| 区域 | 规则 |
|---|---|
| `tmp/` | 草稿，随便放，不入库 |
| `scripts/` | 只收**文档点了名**的长期脚本（构建、守卫、生成器、账本、画图管线） |
| `docs/archive/` | 被取代的方案与脚本；只增不改；头部写清为什么被取代 |
| `docs/archive/scripts/` | `scripts/` 里没人再引用的一次性脚本（裁图、放大对比、试配色）。冻结不改，要用先复制回 `scripts/` |

## 5. 改动流程

1. 先改本文件第 1 节的目录表（加目录、挪目录、加根目录 md 都要改）；
2. 再动文件系统；
3. `python scripts\check_layout.py` 与 `python scripts\check_docs.py` 全绿；
4. 文档里引用的路径跟着改（断链由 R3 抓）。

## 6. 校验脚本管什么

`scripts/check_layout.py` 检查：

- 必备一级目录在不在（`src` / `mod` / `scripts` / `docs`）；
- 根目录每份 md 是不是登记文档或生成物；
- 仓库里有没有 `.retired` / `.bak` / `.orig` / `~`；
- 文件名有没有空格、日期；
- `scripts/` 顶层的非 `.py` 是否在白名单（`build.ps1` / `test-m0.ps1` / `deploy-when-closed.sh` / `package.sh` / `README_gen.md`）；
- 根目录有没有裸脚本（`.py` / `.ps1`）；
- `docs/` 下有没有第三个子目录（只许 `implemented/` 与 `archive/`）。

它**不管** `art/` `refs/` `tmp/` `build/` `obj/` `bin/` 以及 `docs/archive/` 里的东西——那是草稿区、产物和存档区。
所以往 `docs/archive/scripts/` 里放脚本不需要改白名单；反过来，**留在 `scripts/` 的每个文件都得有出处**（被文档或构建流程点名）。
