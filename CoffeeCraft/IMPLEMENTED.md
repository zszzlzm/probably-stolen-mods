<!-- doc: level=L1 code=I authority="已实现的机器、对应规格与代码、验证状态" -->
# 咖啡工艺 · 已实现部分

> **L1 ·「已经做完什么」** — 只列已落地的机器、对应规格与验证状态；未实现的部分仍在 [PLAN](PLAN.md)。
> 本文件由 `scripts/archive_implemented.py` 生成。

## 已实现

| 里程碑 | 机器 | 规格（已归档） | 代码 | 关键提交 | 验证 |
|---|---|---|---|---|---|
| M1 | 烘焙机 `cc_roaster` | [R](docs/implemented/SPEC_roaster.md) | `src/Roaster.cs`、`RoastAudio.cs`、`RoastSelfTest.cs` | `fcfb04e` M1 落地；`3b933f6` 焦浆规则；`9534da0` 转化方向 | 自检十炉；F§1 第 3–6、20 条 |
| M2 | 研磨机 `cc_grinder` | [G](docs/implemented/SPEC_grinder.md) | `src/Grinder.cs`、`GrindAudio.cs`、`GrindSelfTest.cs` | `fa8ba03` M2 落地；`c829909`/`fa0ba69`/`41a30b4` 连续研磨修正 | 自检；F§1 第 7–8、15、17 条 |
| M0 | 技术验证机 `cc_probe` | — | `src/ProbeMachine.cs`、`ProbeSelfTest.cs` | 早期骨架 | F§2 八步冒烟 + §2.1 一键自检 |

三台机器共用的骨架仍留在根目录的实现里：`Liquids.cs`、`Modules.cs`、`Tags.cs`、`Tick.cs`、`Text.cs`、`Balance.cs`、`CoffeeCraftMod.cs`。

## 未实现（仍在计划）

- M3 咖啡机 `cc_brewer`：[B](SPEC_brewer.md)
- M4 定价 + 手册
- M5 美术 + 打包发布

## 归档说明

`SPEC_roaster.md`、`SPEC_grinder.md` 已从项目根移到 `docs/implemented/`，因为对应机器已经落地；根目录只保留未实现的 `SPEC_brewer.md`。计划书 [PLAN](PLAN.md) 与其它文档里的链接已同步改到新路径。
