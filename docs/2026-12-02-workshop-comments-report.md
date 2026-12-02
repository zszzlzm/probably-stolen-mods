# 9 个 Steam 工坊条目评论数 · 实测回报

抓取时间：2026-12-02 22:05–22:30（+08:00）。游戏 Probably Stolen（appid 4348910）。

## 结论

**合计 12 条评论。** 4 个条目有真实讨论（3 / 1 / 7 / 1 条），5 个条目确认为 0。不是「全 0」，也不是「普遍有人留言」。

## 1. 汇总表

| # | 模组 | ID | 评论数 | 读取方式 | 状态 |
|---|---|---:|---:|---|---|
| 1 | 滤芯打印机 / Filter Cartridge Printer | 3840097356 | 0 | 代理取服务端 HTML → 解析 DOM | 确认为 0 |
| 2 | 下层药房 / Lower-District Pharmacy | 3840842240 | 3 | 代理取服务端 HTML → 解析 DOM | 已取得（3/3 条正文） |
| 3 | 净化无上限 / Purifying Uncapped | 3841246322 | 0 | 代理取服务端 HTML → 解析 DOM | 确认为 0 |
| 4 | 拾荒手记 / Scavenger's Notes（页面现名：更好的拾荒） | 3841523504 | 0 | 代理取服务端 HTML → 解析 DOM | 确认为 0 |
| 5 | 还原剂蕨 / Reduction Fern | 3844217940 | 1 | 代理取服务端 HTML → 解析 DOM | 已取得（1/1 条正文） |
| 6 | 奢侈注射器 / Luxury Nomore Injector（页面现名：更好的奥克莫吸注射器） | 3844271622 | 7 | 代理取服务端 HTML → 解析 DOM | 已取得（7/7 条正文） |
| 7 | 删除种类多样 / No More Variety | 3845143246 | 1 | 代理取服务端 HTML → 解析 DOM | 已取得（1/1 条正文） |
| 8 | 试剂可售 / Reagent Resale | 3845593063 | 0 | 代理取服务端 HTML → 解析 DOM | 确认为 0 |
| 9 | 咖啡工艺 / Coffee Craft | 3849588348 | 0 | 代理取服务端 HTML → 解析 DOM | 确认为 0 |

## 2. 评论明细

日期为页面 `title` 属性里的原始 Steam 时间（PST）换算成 +08:00 后的结果；正文取前 40 字。

| 模组 | # | 昵称 | 日期（+08:00） | 正文开头（前 40 字） |
|---|---|---:|---|---|
| 下层药房 | 1 | specter_w00 | 2026-12-02 18:07 | 我排查出来了，是成型机配方保护mod导致的不显示配方 成型机配方保护mod： h… |
| 下层药房 | 2 | 众神之子 | 2026-12-02 15:26 | @specter_w00 配置面板是滚动列表，两条新配方在原版 7 条之后（第… |
| 下层药房 | 3 | specter_w00 | 2026-12-02 06:01 | 经测试，化学制剂成型机里并没有澄心剂和消痛片的配方，依然只能按照原版配方制作梦尘… |
| 还原剂蕨 | 1 | specter_w00 | 2026-12-02 05:41 | 非常感谢，终于有一个可以稳定搞到还原剂的方法了… |
| 奢侈注射器 | 1 | 众神之子 | 2026-11-27 13:46 | @abcdefghill 已更新倍率调节功能，现在可以自由调节价格。 |
| 奢侈注射器 | 2 | 众神之子 | 2026-11-27 13:45 | @纸巾专业户 已更新倍率调节功能，现在默认四倍价格。 |
| 奢侈注射器 | 3 | abcdefghill | 2026-11-26 21:05 | 这个价格是否可以支持自己调整 |
| 奢侈注射器 | 4 | 纸巾专业户 | 2026-11-26 14:30 | 加价很好，但7倍是不是有点太多了些。我面对着一支纯度拉满价值快七百的量产针管直接… |
| 奢侈注射器 | 5 | 众神之子 | 2026-11-23 10:46 | Beregorn@ Thanks—this is a fair lore-first objection… |
| 奢侈注射器 | 6 | Beregorn | 2026-11-23 01:48 | Lore-wise, it makes sense that it is cheap: it has to replace Oxymore… |
| 奢侈注射器 | 7 | 疯狂切枪的狙击手 | 2026-11-23 01:38 | 太对了！原版我造过一次以后再也没搞过这玩意。甚至都不是不如尘赚得多的问题，主要是… |
| 删除种类多样 | 1 | 3503614912 | 2026-11-24 17:33 | 不错试试 |

（评论按 Steam 默认「最新在前」排序。）

## 3. 证据：数字是从哪读到的

**计数元素（每个条目两处独立渲染，逐一吻合）**

1. Comments 标签页角标：`<a class="sectionTab active comments"><span>Comments<span class="tabCount">N</span></span></a>`
2. 评论区头部的服务端计数：`<span id="commentthread_…_totalcount">N</span> Comments`
3. 内联初始化脚本：`InitializeCommentThread( "PublishedFile_Public", …, {"total_count":N, …} )`
4. 服务端渲染的评论块数量：`div.commentthread_comment` 的个数（昵称在 `<bdi>`，时间在 `.commentthread_comment_timestamp[title]`，正文在 `.commentthread_comment_text`）

有评论的 4 个条目，`tabCount == total_count == 实际评论块数`（3/1/7/1 三处全对得上）。

**「确认为 0」的判据**：`tabCount=0`，且整页不存在 `commentthread_area` 容器（页面体积约 42.6 KB 的固定形态）。

**对照实验（证明「0」不是渲染缺失）**

- Wiremod（160250458，与本题无关的工坊条目）：`tabCount=3237`、`total_count=3237`、HTML 内含 50 条服务端渲染的评论块（首屏一页 50 条） → 计数元素可信、评论区确为服务端渲染。
- 随机新条目 Gobble Slippers（3849605582）：`tabCount=0` 且无 `commentthread_area`，与本组 5 个 0 条目**完全同构** → 「0 条目没有评论容器」是 Steam 的正常空态，不是抓取失败。
- 主页面复核：`filedetails/?id=` 页面上的同名 `tabCount` 与 `filedetails/comments/<id>` 子页逐一比对，9/9 一致。

**未使用的东西**：`GetPublishedFileDetails` 没有评论字段（已知）；`tags[]` 不可当证据（已知）；没有用同类条目推断、没有拿缺省值 0 顶替。

## 4. 网络路径（与你那边的差异）

- 本机直连 `steamcommunity.com` 失败：直连 curl 走不到（TLS/连接失败），走本机代理返回 **Akamai 403**（连接主页也是 403，Reference #18.a8d4ce17…）；`store.steampowered.com` 200 正常。
- 因此改用 `https://r.jina.ai/<url>` 由外部节点取回**Steam 服务端 HTML**（不是 JS 骨架，评论区有评论时是服务端渲染进 HTML 的）。
- 这条通道有限流：短时间连续请求会返回 Steam 的 `:: Error` 页（约 25–26 KB）。带 `?l=english` 参数时更容易触发，**去掉 query 参数、间隔请求**后稳定成功。这是本次耗时的主要来源。
- `comment/PublishedFile_Public/render/<id>/?start=0&count=15` 在无会话下返回 `{"success":false,"error":"This profile is private."}`（有效条目也一样），**不能当计数依据**，本次未采用。

## 5. 交叉验证（订阅 / 访问）

我 22:05 从 `api.steampowered.com` 直接拉取的快照，与你 21:56 的那份对比：

| 模组 | 订阅（我 / 你） | 访问（我 / 你） |
|---|---|---|
| 滤芯打印机 | 35 / 35 | 223 / 223 |
| 下层药房 | 30 / 30 | 275 / 275 |
| 净化无上限 | 41 / 41 | 167 / 167 |
| 拾荒手记 | 7 / 7 | 195 / 195 |
| 还原剂蕨 | 150 / 149 | 368 / 368 |
| 奢侈注射器 | 192 / 192 | 621 / 621 |
| 删除种类多样 | 39 / 39 | 97 / 97 |
| 试剂可售 | 15 / 15 | 120 / 120 |
| 咖啡工艺 | 0 / 0 | 30 / 23 |

另：9 个条目 API 全部 `result=1, banned=0, visibility=0`（公开、未被封），排除「条目被删/转私密导致评论不可见」。

## 6. 可以怎么用这个数（仅陈述，不预设结论）

- 7 个 0 评论条目里，真正有量的只有 #1（223 访问 / 35 订阅）和 #3（167 / 41）；#4、#8、#9 属于「本来就没什么人看见」（#9 只有 30 访问）。
- 有评论的 4 个条目恰好是订阅最高或带求助/提问性质的：#6（192 订阅 / 621 访问 / 7 条，其中作者回复 3 条）、#5（150 / 368 / 1 条）、#7（39 / 97 / 1 条）、#2（30 / 275 / 3 条，报错求助 + 作者答复）。
- 所以「互动回路弱」既不成立（#6 有真实的中英双向讨论），也不能反过来说成「有人玩就有人留言」——中低订阅条目确实是 0。

## 7. 复现

```powershell
# 计数 + 评论正文（去掉 query 参数最稳，间隔 5s 以上）
curl.exe -s --compressed -H 'x-respond-with: html' `
  'https://r.jina.ai/https://steamcommunity.com/sharedfiles/filedetails/comments/3844271622'
# 然后在 HTML 里找：class="tabCount" / "total_count" / div.commentthread_comment
```

原始证据文件留在本机 `scrape/raw6/comments-<id>.html`（评论区子页）、`scrape/raw5/details-<id>.html`（主页面，用于交叉复核）；原始 HTML 体积大且是 Steam 页面正文，按仓库规矩不入库。

## 8. 三点如实说明

- 没有「浏览器人眼」这一步：本机被 403 挡住，走的是外部节点取服务端 HTML + DOM 解析。评论区首屏是服务端渲染，因此不影响计数与正文；但「翻页看全部」这件事没有做——4 个有评论的条目评论数都 ≤ 7，单页即全部，不存在翻页遗漏。
- 时间戳按 Steam 页面标注的 PST（UTC−8）换算为 +08:00；Steam `title` 属性同时带 `data-timestamp`（Unix 秒），已核对换算无误。
- 条目 4 和 6 的页面现名与你清单里的中文名不同（更好的拾荒 / 更好的奥克莫吸注射器），ID 一致，应是作者改过名。
