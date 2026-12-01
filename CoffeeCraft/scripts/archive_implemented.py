#!/usr/bin/env python3
"""把已实现的机器规格从项目根归档到 docs/implemented/。

用法：
    python scripts/archive_implemented.py

做四件事：
1. 把 MOVES 里的规格文件移到 docs/implemented/（优先 git mv，保留历史）；
2. 改写根目录 md 里指向这些规格的链接；
3. 改写 docs/implemented/ 内部指向根目录文档的链接（加 ../../）；
4. 生成 IMPLEMENTED.md 索引（已存在则跳过，不覆盖手改）。

幂等：重复运行不会重复移动，也不会重复加路径前缀。

注意两件事：
- 本脚本只搬**整份文件**（MOVES）。按**章节内容**归档是另一回事：2026-12-01 把 PLAN 的
  §1/§3/§4/§5 正文手工搬进 docs/implemented/PLAN_implemented.md，PLAN 留标题+摘要+指针，
  这是为了让 `P§N` 的旧引用不断，不能再把 PLAN 整个搬走。
- 新加的 md 若要被守卫检查，得同时在 scripts/check_docs.py 的 DOCS 里登记代号。
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMPL_DIR = ROOT / "docs" / "implemented"

# 已实现的规格 -> 归档位置。三台机器都已落地（2026-11-30）。
MOVES = {
    "SPEC_roaster.md": "docs/implemented/SPEC_roaster.md",
    "SPEC_grinder.md": "docs/implemented/SPEC_grinder.md",
    "SPEC_brewer.md": "docs/implemented/SPEC_brewer.md",
}

# 根目录的文档（不碰 refs/ art/ tmp/ 里的素材说明）
ROOT_DOCS = [
    "PLAN.md",
    "README.md",
    "SPEC_brewer.md",
    "SPRITE_PIPELINE.md",
    "APPENDIX_A_balance.md",
    "APPENDIX_C_localization.md",
    "APPENDIX_D_art_audio.md",
    "APPENDIX_E_tech.md",
    "APPENDIX_F_testing.md",
    "DECISIONS.md",
]

INDEX = """<!-- doc: level=L1 code=I authority="已实现的机器、对应规格与代码、验证状态" -->
# 咖啡工艺 · 已实现部分

> **L1 ·「已经做完什么」** — 只列已落地的机器、对应规格与验证状态；未实现的部分仍在 [PLAN](PLAN.md)。
> 本文件由 `scripts/archive_implemented.py` 生成。

## 已实现

| 里程碑 | 机器 | 规格（已归档） | 代码 | 关键提交 | 验证 |
|---|---|---|---|---|---|
| M1 | 烘焙机 `cc_roaster` | [R](docs/implemented/SPEC_roaster.md) | `src/Roaster.cs`、`RoastAudio.cs`、`RoastSelfTest.cs` | `fcfb04e` M1 落地；`3b933f6` 焦浆规则；`9534da0` 转化方向 | 自检十炉；F§1 第 3–6、20 条 |
| M2 | 研磨机 `cc_grinder` | [G](docs/implemented/SPEC_grinder.md) | `src/Grinder.cs`、`GrindAudio.cs`、`GrindSelfTest.cs` | `fa8ba03` M2 落地；`c829909`/`fa0ba69`/`41a30b4` 连续研磨修正；`1bc6755` 自定义名称显示、删 `CC_DOSE` | 2026-11-30 16:24 游戏内自检 **PASS**（23 项）；F§1 第 7–8、15、17 条 |
| M3 | 咖啡机 `cc_brewer` | [B](docs/implemented/SPEC_brewer.md) | `src/Brewer.cs`、`BrewAudio.cs`、`BrewSelfTest.cs`、`Coffee.cs` | `208efd4` 之后的 M3 落地提交 | 自检（评分 / 结算 / 连续 / 水太脏） |
| M4 | 区域加价 + 手册 | [B](docs/implemented/SPEC_brewer.md) §4.4；[D](APPENDIX_D_art_audio.md) §1.2 | `src/Coffee.cs`（`ItemFeature` 写区域加成）、`mod/Books/cc_manual.json`、`scripts/layout_manual.py` | `a80c1ff` 改挂 `OnAddedToWeightedArea`；`7ae2cd3` 实测记录；`9ec264f` 套件上架；`4fe0580`→`d99bbe1` 手册九页 | 2026-11-30 18:10 区域加价 **PASS**（179 → 上层 286 / 下层 152）；手册九页玩家实机翻页核对 |
| M0 | 技术验证机 `cc_probe` | — | `src/ProbeMachine.cs`、`ProbeSelfTest.cs` | 早期骨架 | F§2 八步冒烟 + §2.1 一键自检 |

三台机器共用的骨架仍留在根目录的实现里：`Liquids.cs`、`Modules.cs`、`Tags.cs`、`Tick.cs`、`Text.cs`、`Balance.cs`、`CoffeeCraftMod.cs`。

## 验证记录

| 日期 | 机器 | 结果 | 备注 |
|---|---|---|---|
| 2026-11-30 16:24 | 研磨机 `cc_grinder` | **PASS**，23 项 case 全 ok | 报告 `ModData/harness_coffee-craft/grindselftest.txt`；名称通道实测 `name=中烘咖啡浆 · 研磨 5`；`case topup` 目标瓶是混浆（cc_dark 6 + cc_light 5）→ `name=-`，符合「混浆不写名」，但该用例因此没有覆盖「续磨后名字刷新」 |
| 2026-11-30 17:09 | 咖啡机 `cc_brewer` | **PASS**，13 行用例全 ok | 报告 `ModData/harness_coffee-craft/brewselftest.txt`；`case math` s1/s2/s3 全 1.00、Q=100 / 价 222；`case single drain` 浆 21.5 / 水 70.0 精确；**输出格真实路径跑通**（`cups=2 in output=2`，两杯 1×2 成品都放进了 4×4 输出格）；`case dirty` 水占 50 % 时 `Problem()`=「水质过低（50 %）」。尚未实测：区域加价、面板高度、退出重进后的存档表现 |

## 未实现（仍在计划）

- M5 美术 + 打包发布：工坊缩略图与长描述、清单 `<ModVersion>` 还是 `0.1.0`、`cc_probe` 去留、音效终版

## 归档说明

三台机器的规格都已从项目根移到 `docs/implemented/`，根目录不再保留规格文件。计划书 [PLAN](PLAN.md) 与其它文档里的链接已同步改到新路径。
"""


def move_files() -> None:
    IMPL_DIR.mkdir(parents=True, exist_ok=True)
    for src, dst in MOVES.items():
        s, d = ROOT / src, ROOT / dst
        if s.exists():
            r = subprocess.run(
                ["git", "mv", str(s), str(d)], cwd=ROOT, capture_output=True, text=True
            )
            if r.returncode != 0:
                shutil.move(str(s), str(d))
            print("moved   %s -> %s" % (src, dst))
        elif d.exists():
            print("already %s" % dst)
        else:
            print("missing %s" % src, file=sys.stderr)


def rewrite_root(text: str) -> str:
    for src, dst in MOVES.items():
        tag = src.replace(".md", "")
        ph = "@@%s@@" % tag
        # 先保护已经带正确前缀的，避免二次加前缀
        text = text.replace("](%s" % dst, "](%s" % ph)
        text = text.replace("`%s`" % dst, "`%s`" % ph)
        text = text.replace("](%s" % src, "](%s" % dst)
        text = text.replace("`%s`" % src, "`%s`" % dst)
        text = text.replace("](%s" % ph, "](%s" % dst)
        text = text.replace("`%s`" % ph, "`%s`" % dst)
    return text


def rewrite_impl(text: str) -> str:
    moved_names = {Path(p).name for p in MOVES.values()}
    # 归档目录内部互引：docs/implemented/X.md -> X.md
    for name in moved_names:
        text = text.replace("](docs/implemented/%s" % name, "](%s" % name)
        text = text.replace("`docs/implemented/%s`" % name, "`%s`" % name)
    for name in ROOT_DOCS + ["IMPLEMENTED.md"]:
        if name in moved_names:
            continue
        ph = "@@%s@@" % name
        text = text.replace("](../../%s" % name, "](%s" % ph)
        text = text.replace("`../../%s`" % name, "`%s`" % ph)
        text = text.replace("](%s" % name, "](../../%s" % name)
        text = text.replace("`%s`" % name, "`../../%s`" % name)
        text = text.replace("](%s" % ph, "](../../%s" % name)
        text = text.replace("`%s`" % ph, "`../../%s`" % name)
    return text


def rewrite_docs() -> None:
    for name in ROOT_DOCS:
        p = ROOT / name
        if not p.exists():
            continue
        old = p.read_text(encoding="utf-8")
        new = rewrite_root(old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            print("links   %s" % name)

    for p in IMPL_DIR.glob("*.md"):
        old = p.read_text(encoding="utf-8")
        new = rewrite_impl(old)
        if new != old:
            p.write_text(new, encoding="utf-8")
            print("links   %s" % p.relative_to(ROOT))


def write_index() -> None:
    p = ROOT / "IMPLEMENTED.md"
    if p.exists():
        print("index   IMPLEMENTED.md 已存在，跳过")
        return
    p.write_text(INDEX, encoding="utf-8")
    print("index   IMPLEMENTED.md")


PLAN_NOTE_MARK = "M0–M4 已实现"
PLAN_NOTE = (
    "> **M0–M4 已实现**：三台机器、区域加价（A§7.3）、手册九页（D§1.2）都已落地，"
    "规格归档在 [docs/implemented/](docs/implemented/)，完成情况见 [IMPLEMENTED.md](IMPLEMENTED.md)。\n\n"
)


def note_plan() -> None:
    """在 PLAN 的里程碑小节后插一句已完成说明（幂等）。

    守卫必须与本函数写入的标记串一致：早先写的是 "M0–M3 已实现"，守卫却查
    "M0–M2 已实现"，于是每跑一次就多贴一句，PLAN 里攒了三份。
    """
    p = ROOT / "PLAN.md"
    text = p.read_text(encoding="utf-8")
    if PLAN_NOTE_MARK in text:
        return
    anchor = "合计约 **8.5 个工作日**"
    if anchor in text:
        p.write_text(text.replace(anchor, PLAN_NOTE + anchor, 1), encoding="utf-8")
        print("note    PLAN.md §9")


def check_links() -> int:
    bad = 0
    files = [ROOT / n for n in ROOT_DOCS if (ROOT / n).exists()]
    files += list(IMPL_DIR.glob("*.md"))
    files.append(ROOT / "IMPLEMENTED.md")
    for p in files:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        for m in re.finditer(r"\]\(([^)\s]+)", text):
            target = m.group(1)
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            path = target.split("#", 1)[0]
            if not path:
                continue
            if not (p.parent / path).exists():
                print("BROKEN  %s -> %s" % (p.relative_to(ROOT), target), file=sys.stderr)
                bad += 1
    return bad


def main() -> int:
    move_files()
    rewrite_docs()
    write_index()
    note_plan()
    bad = check_links()
    print("broken links: %d" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
