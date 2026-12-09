# 买垃圾 — 设计与交接

> 一句话：在人脉网络里加一张**可重复购买、冷却 1 天**的引荐卡，买一次送 16 份垃圾进**库存**。
> 代码在 `JunkOrder/`，v1.0.2 已编译、已部署到本机 `Mods/`，并已上传工坊
> **3852851841**（公开，API `file_size=100728`）。

---

## 1. 为什么是这张卡

玩家的判断（2026-12-08）：当前版本垃圾获取受限，基本只能靠自己去垃圾场翻；倒霉时一直受伤还什么都拿不到，
就算翻出东西，也可能在需要垃圾的时候一直不出。新更新的回收机又把垃圾拆成废金属、3D 打印耗材和玻璃料，
尤其是玻璃料，来源几乎只能靠垃圾。作者之后大概会用「雇拾荒者探险队」补这个缺口，但在那之前需要一个临时来源。

原版有两条路子能仿：

| 路子 | 实现 | 取舍 |
|---|---|---|
| 电话订购 + 供货商上门（`StorePhoneClient` + `StoreClientListSupplier`） | 新建电话库存、供货商客户端、一组对话 | 原版「订购矿石」就是这么做的，最贴，但要仿一整套系统 |
| **人脉网络的可重复解锁卡**（`NetworkUpgrade.cooldownDuration`） | `ModHelper.AddNetworkUpgrade(..., cooldownDays)` | **选了这条**：原版现成入口，UI 自带「冷却：N 天」，玩家点两下到手 |

## 2. 源码事实（0.46D / 1.0.1.2）

| 事实 | 位置 |
|---|---|
| 可重复解锁卡靠 `cooldownDuration` + `cooldownCurrent`，`IsReady()` 在有冷却时返回 false | `NetworkUpgrade.cs:844-859` |
| 每天开始 `OnDayStart` 把 `cooldownCurrent` 减 1 | `NetworkUpgrade.cs:861-871` |
| `Unlock()` 先跑 `onUnlock`，再把 `state` 打回 1（可再次购买）并重置冷却 | `NetworkUpgrade.cs:882-898` |
| 网络 UI 在有冷却时显示「冷却：N 天」 | `WildNetworkUI.cs:507-508` |
| `AddNetworkUpgrade(..., cooldownDays: n)` 内部就是 `isRepeatable = true` + `cooldownDuration = n` | `ModHelper.cs:274-302` |
| 卡片图标：`iconKey` 优先，找不到退到 `frame.FindIcon(id)`，再退到 `BUY_REFERAL` | `WildNetworkUI.cs:371-392` |
| 垃圾是单个物品 id `junk`，价值 3，精灵 `items_material/scrap_metal_2` | `MaterialDirectory.cs:264-284` |
| 熔炉垃圾模块：6 份垃圾 → 4 份废金属（价值 10） | `ModuleDirectory.cs:861-867`、`MaterialDirectory.cs:178-188` |
| 回收机 `Recycler` 把垃圾拆成废金属 / 3D 打印耗材 / 玻璃料（`Glass Cullet`） | `item_recycler_*`、`item_printer_plastic_*`、`item_glass_cullet_*` |
| **`GraphUtils.TryAcceptAll` 返回「剩余未接收数量」，0 才是全部接收** | `GraphUtils.cs:166-204` |
| 投递失败不能靠 `TryAcceptAll` 返回值判断；用 `item.parentInventory != null` 复核 | 本次修复 |
| 网络推荐卡会被 `NetworkUpgradeLayout.Build` 再放进本来的 subtitle 分组，推荐位和网格各出现一次 | `NetworkUpgradeLayout.cs:70-97`；原版推荐卡也如此 |

### 2.1 这些格子在本地说法里叫什么

| 代码字段 | 本地化 / UI 依据 | 中文叫法 |
|---|---|---|
| `EmporiumEntry.invElement` | `ui_tooltip_move_bought_to_inventory_info`：「购买或以物易物得到的物品会直接放进你的**库存**」 | **库存** |
| `EmporiumEntry.backInvinvElement` | 与 `frontInvinvElement` 相对；游戏里是店内侧后方那排柜台 | **后柜台** |
| `EmporiumEntry.frontInvinvElement` | `item_lou_locker_flavor`：「关店时把它留在你的**前柜台**上」 | **前柜台** |
| `EmporiumEntry.afterhourInventory` | `ui_afterhour_ground_title` = 「**地面**」；`SetupAfterhourInv` 把它挂在「地面 / 口袋 / 背包」面板 | **地面（夜间临时格）** |

> 所以旧文案里的「船仓」是错的：这个游戏是空间站店铺，不是飞船货舱；主库存的官方叫法就是「库存」。

**为什么不用 `afterhourInventory` 兜底**：它看起来像第三个仓库，实际是夜间外出的「地面」临时格。
`EmporiumEntry.TransferAfterhourToInv`（`EmporiumEntry.cs:1852-1874`）回店时只对里面的物品
`Expel`，并不会送回库存；把垃圾塞进去等于丢在夜外地面上。v1.0.1 已改成用**前柜台**兜底。

## 3. 定案

| 项 | 值 | 依据 |
|---|---|---|
| 一次数量 | 16 | 玩家指定 |
| 冷却 | 1 天 | 玩家指定「一天一次」 |
| 单价 | 一单 48（= 16 × 垃圾面值 3） | 玩家否决了「压到熔炼打平」的思路，理由：原版批发矿石也让人精炼赚差价，得给玩家留利润 |
| 到货 | 库存 → 后柜台 → 前柜台；三处都满进待补发队列 | 玩家要求不能吞货；不能用夜间「地面」当仓库 |
| 位置 | 人脉网络本页的「推荐」通栏（`recommended: true`） | 玩家反馈：卡埋在 3×N 网格里，每天要往下滚半天 |
| 图标 | 自绘 **36×36**「一箱垃圾」，铺 `(0,0,0,3)` 底 | 不传会退到原版「买家推荐」那张脸，和这张卡说的不是一回事。尺寸跟原版网络图标（`networkIcons` 图集实测全是 36×36，`BuildSlot` 的 icon rect 72×72 + `preserveAspect` → 36 整数 2 倍正好填满；48 会以 1.5 倍非整数放大发糊）。生成口：`scripts/gen_icon.py` |
| 名称 | 买垃圾 / Buy Junk | 玩家指定（2026-12-08） |

## 3.1 「推荐」是怎么排的（已知重复）

`NetworkUpgradeLayout.Build`（`NetworkUpgradeLayout.cs:43-99`）先把卡按 `tab + subtitle` 分组，
再把 `recommended = true` 的条目**另抽一张通栏卡**（10 列宽）插到本页最前面：
`item2.cards.Insert(0, card)`，标题用 UI 的「推荐」。
但抽出来的条目**不会**从原 subtitle 分组里移除，所以按源码它还会在「引荐」网格里再出现一次。

原版自己的推荐卡（BREWER 等）走同一段代码，所以这是原版行为。当前保留 `recommended: true`，
优先保证玩家每天不用滚；如果以后觉得重复碍眼，把它改成 `false` 就只留网格卡。

## 4. 行为细节

- 每次购买跑一次 `DeliverOrder(16)`：逐件 `SpawnItem("junk")` → 设所有权 →
  库存 `invElement` → 后柜台 `backInvinvElement` → 前柜台 `frontInvinvElement`。
- 每个去处用 `GraphUtils.TryAcceptAll` 尝试，再用 `item.parentInventory != null` 确认；
  三处都失败则 `DestroyIfUnplaced`，数量累加进 `pending_junk`。
- `pending_junk` 通过 `ModHelper.GetModDataInt/SetModDataInt` 存在存档里。
- `OnGameLoadedInit`、`OnGameLoadedLate` 和 `OnWakingUpLate` 调 `DeliverPending`；
  投递前先清零再重算，避免读档后重复发同一批货。
- 不调用 RNG、不改原版数值、不碰其它系统。
- 调试按钮「模拟下单」直接跑一遍投递，实机验证不用等一整天。

## 5. 自检 / 实机验证

1. 装模组 → 启动 → Mod 菜单启用 → `bash JunkOrder/scripts/check-log.sh`
   （应看到 `Network upgrade registered (price 48, cooldown 1d)`）
2. 打开人脉网络 → 找到「买垃圾」→ 点一次 → 库存应多 16 件垃圾
3. 卡片上应出现「冷却：1 天」，当天再点买不了
4. 睡一觉（或等一天）→ 卡片重新可买
5. 把库存塞满再下单 → 垃圾应落到后柜台；再把后柜台塞满 → 前柜台；
   三处都满 → `Player.log` 里出现 `kept for the next retry`，睡醒/读档后补发
6. 调试菜单里点「模拟下单」→ 同样应收到 16 件

**已实机看到（2026-12-08 18:50 日志）**：mod 加载、卡片注册、一次下单流程跑通。
旧日志 `order delivered: 0 to ship, 4 to back counter, 12 lost` 的分布本身就说明计数不可信
（`TryAcceptAll` 的返回值被当成了“接收数”）；修复后日志改为
`delivery (order): ... to stock, ... to back counter, ... to front counter, ... unplaced`，
并额外打印 `order settled: x/16 placed, y pending`。

## 6. 审查结论（2026-12-08）

| 项 | 结论 |
|---|---|
| 投递判断 | **严重 bug**：`TryAcceptAll` 返回剩余数量，0 才是成功；旧代码 `> 0` 当成功，后柜台回退永远走不到，满仓时还会假报成功。已修 |
| 到货兜底 | 旧代码只试船仓/后柜台；先补后夜仓，发现问题后改为**前柜台** |
| 夜间「地面」误用 | `afterhourInventory` 是夜间外出的「地面」临时格，回店时只 `Expel`，不是仓库；v1.0.1 已移除 |
| 吞货 | 旧代码三处满时只写日志、不补发；补 `pending_junk` 存档队列 |
| 本地化 | 「船仓」不是游戏用词；主库存叫「库存」，前柜台叫「前柜台」，夜间格叫「地面」 |
| 游戏版本 | manifest 只写 0.46D，但实机是 1.0.1.2；补 1.0.1.2 |
| 封面 | 旧封面不符合仓库 §4.3 统一版式，且没有 640×360 包内缩略图；已按版式重做 |
| 打包 | 旧 `package.sh` 把 1280 封面塞进包、vdf 标题写死；已改为 1280 工坊封面 + 640 包内缩略图、标题读 manifest |
| 名称 | 「垃圾订购」→「买垃圾 / Buy Junk」；内部 ID 保持不变，避免存档/工坊 ID 变化 |
| 推荐位重复 | 已知原版行为，见 §3.1；当前保留 |

## 7. 未完成 / 风险

- **尚未实机验证修复后的补发链路**：需要玩家把三处塞满跑一次，确认 `pending_junk`
  在睡醒/读档后到账。代码路径已按 `SetModDataInt/GetModDataInt` 写好。
- 推荐位与「引荐」网格会各出现一次（原版行为）。
- 已发布到创意工坊：条目 `3852851841`，v1.0.1，公开；`dist/*.vdf` 与 `packaging/workshop_id.txt` 都记了 id。
- v1.0.2 已上传：`dist/JunkOrder-v1.0.2`，`jo_scrap.png` 36×36 / 31 色；API `file_size=100728`、`visibility=0`。
- 封面不依赖 AI 或外部关键图：`scripts/make_cover.py` 用纯 PIL 画回收站场景、再排统一版式，
  1280×720 工坊封面和 640×360 包内缩略图都由它一次生成。和 `HydroreedMineralFilter`、
  `ChemResale` 是同一条纯代码路线。
- 还原蕨的封面是 2026-11-22 用 Qwen-Image 2.1 生成的关键图；2026-11-26 起仓库硬规则
  **禁止再用 Qwen 出发布图**（许可证不是 Apache-2.0），所以这里不照搬它的生图路线。
  如果要统一到同一种画面，得先换一个许可已核实的模型，或把还原蕨也改成纯代码封面。
- 与「以后如果真加了拾荒探险队」不冲突：这是每天 16 份的稳定小额来源，不是替代品。
