# 工坊上传步骤（自动滤水机）

> **当前状态（2026-12-12）**：已发布工坊，条目 id **3854413862**，`visibility 0`（公开），
> 首发回执「Committing update...Success.」（steamcmd 缓存凭证登录，2026-12-12，14 条目同批）。
> 回执 id 已写回 `dist/harness.auto-filter.vdf`；下次 `package.sh` 自动继承，changenote 自动变「更新。」。
> 包：`dist/AutoFilter-v0.1.7.zip`（8 文件，含 preview.png）；SHA256 见 `dist/SHA256SUMS.txt`。

## 1. 打包

```bash
bash AutoFilter/scripts/package.sh
```

产出 `dist/AutoFilter-v<版本>/`、同名 zip、`SHA256SUMS.txt`、`<MOD_ID>.vdf`。
vdf 的 `publishedfileid` / `visibility` 从既有 vdf 继承（首发时为 0 / 0）；
临时改可见性用 `VIS_OVERRIDE=0 bash scripts/package.sh`（0 公开 / 1 好友 / 2 隐藏）。
changenote 默认按 id 是否为 0 自动选「首次发布。」/「更新。」，可用 `CHANGENOTE=` 覆盖。

## 2. 首次上传

```bat
C:\steamcmd\steamcmd.exe +login <你的账号> +workshop_build_item "C:\Users\zszzl\Documents\deepseek-harness\default-workspace\AutoFilter\dist\harness.auto-filter.vdf" +quit
```

登录与 Steam Guard 按提示完成。上传成功后 steamcmd 会输出新的 `publishedfileid`。

## 3. 上传后（首发必做）

把回执 id 写回 `dist/harness.auto-filter.vdf` 的 `"publishedfileid" "0"`，
以后 `package.sh` 自动继承它（changenote 也会自动改回「更新。」）。
顺带在仓库根 `README.md` 的工坊表里补一行条目 id。

## 4. 描述与封面

- 描述：`packaging/workshop_description.txt` 全文（约 4,959 UTF-8 字节）已整段写进 vdf，
  上传即生效，无需手动粘贴。源文件禁止 ASCII 双引号（KeyValues 无转义），用中文引号「」或“ ”。
- 封面：vdf `previewfile` 指向 `mod/preview.png`（1280x720，约 91 KB，低于 1 MB 限制）；
  包内另含同图作模组列表缩略图。
- 可见性：本次按仓库约定直接公开（visibility 0）。若想先隐藏检查页面，
  首发时 `VIS_OVERRIDE=2` 打包上传，检查无误后再 `VIS_OVERRIDE=0` 重传一次。
