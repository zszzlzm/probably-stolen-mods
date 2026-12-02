# 咖啡工艺手册 · 文案总览

共 **9 页**、**41** 条文案。正文由 `flow` 自动排版，下表按页面段落顺序排列。

> 这份文件由 `scripts/dump_manual_text.py` 生成，读的是 `mod/Books/cc_manual.json` 与 `mod/Localization/zh.csv` / `en.csv`，不是手抄。改完文案重跑一次即可。

---

## 第 1 页 · 封面

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| serif_title | `cc.manual.about.1` | 咖啡工艺 | Coffee Craft |
| body | `cc.manual.about.2` | 从一粒生豆到一杯咖啡，要经过烘焙、研磨、萃取三道工序。 | Roasting, grinding and brewing: three processes between a bean and a cup. |
| body | `cc.manual.about.3` | 先将咖啡豆用搅拌机打成糊，再依次经过三台机器处理，最后由咖啡机萃取入杯。 | Beans are blended into coffee mush; the three machines run in order, and the espresso machine extracts a cup. |

---

## 第 2 页 · 操作流程：烘焙

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| title | `cc.manual.process.1` | 烘焙机 · 决定咖啡的烘焙度 | Roaster · sets the roast level |
| body | `cc.manual.process.2` | 装能量电池，把装有咖啡豆糊的瓶子放进原料瓶槽。 | Energy cell in, load the bottle of coffee mush. |
| body | `cc.manual.process.3` | 调整火力后按「开始」按钮；火力档位越高，烘焙全程越短。 | Set the heat, press Start; a higher level shortens the roast. |
| body | `cc.manual.process.4` | 灯按阶段变色；要哪种烘焙度，就在哪一段按「结束」按钮。 | The lights mark each stage; press Stop at the roast you want. |

---

## 第 3 页 · 操作流程：研磨

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| title | `cc.manual.process.5` | 研磨机 · 决定咖啡的研磨度 | Grinder · sets the grind size |
| body | `cc.manual.process.6` | 装能量电池，原料槽放装有烘焙过的咖啡豆的瓶子、成品槽放空瓶。 | Energy cell in; roasted coffee in the input slot, an empty bottle at the output. |
| body | `cc.manual.process.7` | 调整研磨度和剂量到你想要的之后按「研磨」按钮；成品瓶会由机器写明烘焙度与研磨度。 | Set grind and dose, press Grind; the machine labels the bottle with both. |

---

## 第 4 页 · 操作流程：萃取

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| title | `cc.manual.process.8` | 咖啡机 · 决定咖啡的杯量 | Espresso machine · sets the cup size |
| body | `cc.manual.process.9a` | 装能量电池，原料槽放装有烘焙过并且研磨过的咖啡豆的瓶子、水箱放入装着不低于 80 % 纯度水的瓶子，水的纯度低于 80 % 咖啡机无法工作。 | Energy cell in; ground coffee in the input slot, water of at least 80% purity in the tank. Below 80% the machine will not run. |
| body | `cc.manual.process.9b` | 化学模块分四级解锁：1 个解锁剂量调节，2 个解锁水量，3 个解锁面板信息，4 个解锁连续萃取。 | Chem modules unlock in four steps: 1 for dose, 2 for water, 3 for panel readouts, 4 for continuous brewing. |
| body | `cc.manual.process.10` | 调整剂量与水量到你想要的之后按「萃取」按钮，成品进入输出槽位。 | Set dose and water, press Brew; the cup drops into the output slot. |

---

## 第 5 页 · 烘焙时间轴

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| title | `cc.manual.roast.1` | 烘焙时间轴（1 档火力） | Roast timeline (heat level 1) |
| body | `cc.manual.roast.2` | 脱水：0–10 s，绿灯；此段结束不改变烘焙度。 | Drying: 0–10 s, green light. Ending here leaves the roast unchanged. |
| body | `cc.manual.roast.3` | 一爆：10–20 s，黄灯，爆裂声越来越密；此时结束为浅烘焙咖啡豆。 | First crack: 10–20 s, yellow light, cracks quicken. Ending here gives a light roast. |
| body | `cc.manual.roast.4` | 一爆末：20–30 s，橙灯；此时结束为中烘焙咖啡豆。 | End of first crack: 20–30 s, orange light. A medium roast. |
| body | `cc.manual.roast.5` | 二爆：30–40 s，红灯，发出的爆裂声比一爆更闷；此时结束为深烘焙咖啡豆。 | Second crack: 30–40 s, red light, the cracks fainter than the first. A dark roast. |
| body | `cc.manual.roast.6` | 超过 40 s 判定为焦咖啡豆；红灯闪烁，烘焙机自动结束烘焙。 | Past 40 s the batch is burnt: the light flashes red and the roaster stops. |

---

## 第 6 页 · 一杯的价值

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| title | `cc.manual.score.1` | 一杯的价值取决于三项指标 | A cup's value rests on three factors |
| body | `cc.manual.score.2` | 研磨度：越接近该档最佳值，得分越高。 | Grind: the closer to the mark for that roast, the higher the score. |
| body | `cc.manual.score.3` | 剂量：取料量越接近标准值，得分越高；偏差 2 ml 就会显著扣分。 | Dose: the closer to the standard dose, the higher the score; 2 ml off costs dearly. |
| body | `cc.manual.score.4` | 水质：高于 96 % 逐级加分；低于 96 % 逐级扣分。 | Water: above 96% adds points; below 96% takes them away. |

---

## 第 7 页 · 成品分级

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| title | `cc.manual.grade.1` | 成品分级 | Cup Grades |
| body | `cc.manual.grade.2` | Q 满分 100，越高越值钱；送到对的区还能多卖 30 %。 | Q runs 0–100; higher pays more, and the right Level adds 30%. |
| body | `cc.manual.grade.3` | 精品级 · Q 95–100 · 211–222 cr | Exceptional · Q 95–100 · 211–222 cr |
| body | `cc.manual.grade.4` | 上品级 · Q 85–94 · 189–209 cr | Premium · Q 85–94 · 189–209 cr |
| body | `cc.manual.grade.5` | 良品级 · Q 75–84 · 166–186 cr | Good · Q 75–84 · 166–186 cr |
| body | `cc.manual.grade.6` | 合格级 · Q 60–74 · 133–164 cr | Fair · Q 60–74 · 133–164 cr |
| body | `cc.manual.grade.7` | 次品级 · Q 40–59 · 89–131 cr | Poor · Q 40–59 · 89–131 cr |
| body | `cc.manual.grade.8` | 废品级 · Q 0–39 · 0–87 cr | Ruined · Q 0–39 · 0–87 cr |

---

## 第 8 页 · 区域

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| title | `cc.manual.grade.9` | 区域差异 | Where Cups Sell Best |
| body | `cc.manual.grade.10` | 浅烘送上层区 +30 %；送到下层 −30 %。 | Light roast: Upper Levels +30%, Lower Levels −30%. |
| body | `cc.manual.grade.11` | 深烘送下层区 +30 %；送到上层 −30 %。 | Dark roast: Lower Levels +30%, Upper Levels −30%. |
| body | `cc.manual.grade.12` | 中烘两区都不加不减；焦糊送哪都是 −50 %。 | Medium is neutral either way; burnt is −50% anywhere. |
| body | `cc.manual.score.5` | 上层区偏好浅烘，下层区偏好深烘；中烘在两区均无增减。 | The Upper Levels pay more for light roasts, the Lower Levels for dark; medium is neutral in both. |

---

## 第 9 页 · 注意事项

| 样式 | 键 | 中文 | 英文 |
|---|---|---|---|
| title | `cc.manual.chain.1` | 三项注意 | Three notes |
| body | `cc.manual.chain.2` | 搅拌阶段不加水；水在萃取阶段加入。 | Water is added at the brewing stage, not while blending. |
| body | `cc.manual.chain.3` | 研磨后的咖啡粉倒入其他容器会清除研磨状态，恢复为未研磨。 | Pouring ground coffee into another container resets it to unground. |
| body | `cc.manual.chain.4` | 焦咖啡粉研磨不会加分但是仍可萃取，只是赚得不多，不建议丢弃。 | Grinding burnt coffee earns no bonus, but it still brews; it just does not earn much, so do not discard it. |

---

## 排版

正文全部挂在 `flow` 下（`autoHeight`），段高由字体自己撑；`scripts/layout_manual.py` 只决定页序、标题与分几段。所以这份文档不需要「超框」检查——真要挤，指的是页数与段数安排。
