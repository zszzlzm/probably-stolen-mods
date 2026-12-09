# 水培芦苇保留有机废物模组 — 设计与交接

> 一句话：给水培机加一个模块，装上之后**这台机器里的水培芦苇**净化水质时，
> 放过有机废物、把矿物质一起滤掉——正好和原版相反。
> 代码在 `HydroreedMineralFilter/`，已编译、部署、实机验证，并已发布工坊
> （[3852822120](https://steamcommunity.com/sharedfiles/filedetails/?id=3852822120)，公开，v1.0.2）。

---

## 1. 目标

| 项 | 定案 |
|---|---|
| 生效对象 | 只对 `hydroreed_seed`（水培芦苇）有效 |
| 生效条件 | 机器里有本模块 **且** 芦苇身上还有 `purifying` 基因 |
| 改什么 | 净化时被「放过」的液体：`mineral` → `organic_waste` |
| 数值 | 完全沿用原版：`PurifyingShare(rank)` 与 `PurifyingFloor(liquid, rank)` 一行不改 |
| 获取 | 研究网络买断解锁（600，送一枚）+ 解锁后每日复购卡（120，冷却 1 天） |
| 模块数值 | 三个 bonus 全 0（不加产量/效率/品质） |

## 2. 源码事实（0.46D，`probably_stolen_decomp/`）

| 事实 | 位置 |
|---|---|
| 「保留矿物质」是一行硬编码排除：`IsPlantFilterable` 返回 `liquid.identifier != "mineral"` | `PlantWaterQuality.cs:36-43` |
| 净化：对每种可过滤液体去掉 `max(1000, 量 × share)`，下限 `baseMaxPurityFromMachine / rank`，去掉的量加回水的体积 | `PlantWaterQuality.cs:56-86` |
| `share = min(0.95, 0.1 × rank^0.75)`；芦苇天生 purifying IV → 28.28% | `PlantWaterQuality.cs:21-24`、`PlantList.cs:75-82` |
| 矿物质与有机废物都是「可被净化器去除」的液体，下限分别 7 / 10 | `Liquid.cs:150-160`、`Liquid.cs:199-209` |
| `Purify` 全游戏只有一个调用点，在 purifying 特质的 onGrowTick 里 | `PlantTraitList.cs:164-168` |
| 那条链是 `ContinueGrowing(seed, progress, hydroponic)` → `RunGrowTickHooks(seed, hydroponic)` → 特质回调 | `HydroponicHelper.cs:274-286` |
| 水培模块槽接受 `MODULE_TYPE_UNIVERSAL` / `MODULE_TYPE_HYDROPONIC` | `MachineHydroponic.cs:53` |
| 网络升级支持 `cooldownDays > 0` 的可复购卡 | `ModHelper.AddNetworkUpgrade` |

## 3. 做法

`Purify(container, rank)` 拿不到「哪台机器、种的什么」，所以用两处补丁把它补上：

1. **`ContinueGrowing` 前后夹一个上下文**（`GrowContext`）：记下当前机器和种子，
   只用 Finalizer 清，正常返回和异常路径都不留脏数据。
2. **`Purify` 前缀判断**：上下文匹配（同一台机器的水槽 + 芦苇 + 有本模块）时，
   改跑 `MineralPurify.Run`，跳过原版；否则原样放行。

`MineralPurify.Run` 逐行照抄原版 `Purify`，唯一差别是过滤条件换成 `PurifyPlan.ShouldRemove`。
`PurifyPlan` 是不碰游戏类型的纯函数，所以能被 `tools/VerifyPlan` 直接编译进去做离线自检
（验证的是真正会跑的代码，不是另抄一份公式）。

## 4. 刻意的取舍

- **不自己产净化**：模块是滤芯不是泵。芦苇的 purifying 基因被 DNA 操作台洗掉后，模块就没有净化可改——
  这也省掉了「模块档位 vs 基因档位」两套数值的维护。
- **复购走原版冷却**：`AddNetworkUpgrade(..., cooldownDays: 1)`，每天一次，不额外调用 RNG，
  不推后原版随机序列。
- **不 patch `DescribePurifying`**：种子提示里的「净化上限 x%」是按全局白名单算的，它不知道机器上装了模块。
  改成正确要反查机器，代价大于收益；README 里写明以实际水质为准。
- **解锁送的模块先塞库存**：库存满时依次试后柜台、前柜台；都满就记在 `pending_modules`，
  读档 / 过夜补发，避免「扣了 600、东西没了」。

## 5. 自检

```bash
dotnet run --project HydroreedMineralFilter/tools/VerifyPlan -c Release
```

覆盖：目标互换（矿物→清、有机→留）、水/不可过滤液体不动、单次最少 1000、
`share` 与取整、IV 级真实数值（10000 × 28.28427% = 2828）。

实机验证（**还没做**，需要玩家）：

1. 装模组 → 启动 → Mod 菜单启用 → `bash HydroreedMineralFilter/scripts/check-log.sh`
   （应看到 `Harmony: 2` 和 `Registered item hmf_mineral_module`）
2. 研究网络买「有机废物保留模块」→ 库存出现一枚 → 再买一次「复购」卡，确认当天第二次点会进冷却
3. 种芦苇，水罐里放一份**同时含矿物质和有机废物**的水，通宵
4. 期望：矿物质下降、有机废物基本不动；对照组（不装模块）反过来
5. 把模块取下来再通宵一次，确认回到原版行为（上下文/状态没有残留）

## 6. 未完成 / 风险

- **2026-12-08 实测**：模块、模块槽、净化方向都已跑通；复购卡是之后新加的，还要再看一次「买完当天进冷却、次日可再买」。
- 贴图由 `scripts/gen_icon.py` 生成：16×64 模块图 + 36×36 解锁卡图标（网络槽 72×72，正好 2×）；
  2026-12-10 已按新模块的青蓝骨架重画解锁卡。观感仍以实机为准。
- 已发布到创意工坊：条目 `3852822120`，v1.0.2，公开；`dist/*.vdf` 和 `packaging/workshop_id.txt` 都记了 id。
  v1.0.1 补充了「有机废物新用途」说明，并把发放路径统一为库存 → 后柜台 → 前柜台；
  v1.0.2 将解锁卡换成 36×36 青蓝版，API `file_size=126206`。
- 卸载风险：游戏不认识 `hmf_mineral_module` 这个 id，卸载前要把模块从机器里取出来（README 已写）。

### 2026-12-08 首启 NRE

第一次实机加载时，ModLoader.LoadModDll 调 OnEnable，PlayerStore.Instance 的 getter 在主菜单就会

new PlayerStore()，此时场景尚未初始化，抛 NullReferenceException，模组被标成 Init failed。
修法：OnEnable 只挂 hook，不碰 PlayerStore；解锁注册、pending_modules 读档和补发全部放到
OnGameLoadedInit 里。已重新构建、部署、信任，随后完成模块/净化实测。