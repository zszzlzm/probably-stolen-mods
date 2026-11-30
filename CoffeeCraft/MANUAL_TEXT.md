# 咖啡工艺手册 · 文案总览

共 **9 页**、**41** 个文字元素。下表按页面在游戏里从上到下的顺序排列，`y` / `h` 是元素在书页设计坐标里的位置与高度。

> 这份文件由 `scripts/dump_manual_text.py` 生成，读的是 `mod/Books/cc_manual.json` 与 `mod/Localization/zh.csv` / `en.csv`，不是手抄。改完文案重跑一次即可。

---

## 第 1 页 · 封面

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 44 | 34 | 52 | 84 | `cc.manual.about.1` | 咖啡工艺 | Coffee Craft |
| 92 | 66 | 351 | 511 | `cc.manual.about.2` | 从一粒生豆到一杯咖啡，要经过烘焙、研磨、萃取三道工序。 | Roasting, grinding and brewing: three processes between a bean and a cup. |
| 164 | 88 | 468 | 763 | `cc.manual.about.3` | 先将咖啡豆用搅拌机打成糊，再依次经过三台机器处理，最后由咖啡机萃取入杯。 | Beans are blended into coffee mush; the three machines run in order, and the espresso machine extracts a cup. |

---

## 第 2 页 · 操作流程：烘焙

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 26 | 164 | 210 | `cc.manual.process.1` | 烘焙机 · 决定咖啡的烘焙度 | Roaster · sets the roast level |
| 74 | 44 | 299 | 329 | `cc.manual.process.2` | 装能量电池，把装有咖啡豆糊的瓶子放进原料瓶槽。 | Energy cell in, load the bottle of coffee mush. |
| 124 | 44 | 351 | 427 | `cc.manual.process.3` | 调整火力后按「开始」按钮；火力档位越高，烘焙全程越短。 | Set the heat, press Start; a higher level shortens the roast. |
| 174 | 44 | 351 | 427 | `cc.manual.process.4` | 灯按阶段变色；要哪种烘焙度，就在哪一段按「结束」按钮。 | The lights mark each stage; press Stop at the roast you want. |

---

## 第 3 页 · 操作流程：研磨

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 26 | 164 | 203 | `cc.manual.process.5` | 研磨机 · 决定咖啡的研磨度 | Grinder · sets the grind size |
| 74 | 66 | 390 | 560 | `cc.manual.process.6` | 装能量电池，原料槽放装有烘焙过的咖啡豆的瓶子、成品槽放空瓶。 | Energy cell in; roasted coffee in the input slot, an empty bottle at the output. |
| 146 | 66 | 520 | 511 | `cc.manual.process.7` | 调整研磨度和剂量到你想要的之后按「研磨」按钮；成品瓶会由机器写明烘焙度与研磨度。 | Set grind and dose, press Grind; the machine labels the bottle with both. |

---

## 第 4 页 · 操作流程：萃取

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 26 | 151 | 252 | `cc.manual.process.8` | 咖啡机 · 决定咖啡的杯量 | Espresso machine · sets the cup size |
| 74 | 88 | 838 | 882 | `cc.manual.process.9a` | 装能量电池，原料槽放装有烘焙过并且研磨过的咖啡豆的瓶子、水箱放入装着不低于 80 % 纯度水的瓶子，水的纯度低于 80 % 咖啡机无法工作。 | Energy cell in; ground coffee in the input slot, water of at least 80% purity in the tank. Below 80% the machine will not run. |
| 168 | 44 | 340 | 483 | `cc.manual.process.9b` | 1 个化学模块解锁水量调整功能，2 个解锁连续萃取功能。 | 1 chem module unlocks the water setting, 2 unlock continuous brewing. |
| 218 | 44 | 403 | 469 | `cc.manual.process.10` | 调整剂量与水量到你想要的之后按「萃取」按钮，成品进入输出槽位。 | Set dose and water, press Brew; the cup drops into the output slot. |

---

## 第 5 页 · 烘焙时间轴

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 26 | 144 | 203 | `cc.manual.roast.1` | 烘焙时间轴（1 档火力） | Roast timeline (heat level 1) |
| 74 | 44 | 276 | 476 | `cc.manual.roast.2` | 脱水：0–10 s，绿灯；此段结束不改变烘焙度。 | Drying: 0–10 s, green light. Ending here leaves the roast unchanged. |
| 124 | 66 | 400 | 588 | `cc.manual.roast.3` | 一爆：10–20 s，黄灯，爆裂声越来越密；此时结束为浅烘焙咖啡豆。 | First crack: 10–20 s, yellow light, cracks quicken. Ending here gives a light roast. |
| 196 | 44 | 309 | 406 | `cc.manual.roast.4` | 一爆末：20–30 s，橙灯；此时结束为中烘焙咖啡豆。 | End of first crack: 20–30 s, orange light. A medium roast. |
| 246 | 66 | 452 | 574 | `cc.manual.roast.5` | 二爆：30–40 s，红灯，发出的爆裂声比一爆更闷；此时结束为深烘焙咖啡豆。 | Second crack: 30–40 s, red light, the cracks fainter than the first. A dark roast. |
| 318 | 66 | 367 | 518 | `cc.manual.roast.6` | 超过 40 s 判定为焦咖啡豆；红灯闪烁，烘焙机自动结束烘焙。 | Past 40 s the batch is burnt: the light flashes red and the roaster stops. |

---

## 第 6 页 · 一杯的价值

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 26 | 156 | 252 | `cc.manual.score.1` | 一杯的价值取决于三项指标 | A cup's value rests on three factors |
| 74 | 44 | 234 | 469 | `cc.manual.score.2` | 研磨度：越接近该档最佳值，得分越高。 | Grind: the closer to the mark for that roast, the higher the score. |
| 124 | 66 | 393 | 581 | `cc.manual.score.3` | 剂量：取料量越接近标准值，得分越高；偏差 2 ml 就会显著扣分。 | Dose: the closer to the standard dose, the higher the score; 2 ml off costs dearly. |
| 196 | 44 | 305 | 392 | `cc.manual.score.4` | 水质：高于 96 % 逐级加分；低于 96 % 逐级扣分。 | Water: above 96% adds points; below 96% takes them away. |

---

## 第 7 页 · 成品分级

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 26 | 52 | 70 | `cc.manual.grade.1` | 成品分级 | Cup Grades |
| 74 | 44 | 324 | 427 | `cc.manual.grade.2` | Q 满分 100，越高越值钱；送到对的区还能多卖 30 %。 | Q runs 0–100; higher pays more, and the right Level adds 30%. |
| 124 | 22 | 207 | 245 | `cc.manual.grade.3` | 精品级 · Q 95–100 · 212–222 cr | Exceptional · Q 95–100 · 212–222 cr |
| 152 | 22 | 200 | 210 | `cc.manual.grade.4` | 上品级 · Q 85–94 · 192–210 cr | Premium · Q 85–94 · 192–210 cr |
| 180 | 22 | 200 | 189 | `cc.manual.grade.5` | 良品级 · Q 75–84 · 172–190 cr | Good · Q 75–84 · 172–190 cr |
| 208 | 22 | 200 | 189 | `cc.manual.grade.6` | 合格级 · Q 60–74 · 142–170 cr | Fair · Q 60–74 · 142–170 cr |
| 236 | 22 | 200 | 189 | `cc.manual.grade.7` | 次品级 · Q 40–59 · 102–140 cr | Poor · Q 40–59 · 102–140 cr |
| 264 | 22 | 186 | 189 | `cc.manual.grade.8` | 废品级 · Q 0–39 · 22–100 cr | Ruined · Q 0–39 · 22–100 cr |

---

## 第 8 页 · 区域

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 26 | 52 | 140 | `cc.manual.grade.9` | 区域差异 | Where Cups Sell Best |
| 74 | 44 | 240 | 350 | `cc.manual.grade.10` | 浅烘送上层区 +30 %；送到下层 −30 %。 | Light roast: Upper Levels +30%, Lower Levels −30%. |
| 124 | 44 | 240 | 343 | `cc.manual.grade.11` | 深烘送下层区 +30 %；送到上层 −30 %。 | Dark roast: Lower Levels +30%, Upper Levels −30%. |
| 174 | 44 | 263 | 371 | `cc.manual.grade.12` | 中烘两区都不加不减；焦糊送哪都是 −50 %。 | Medium is neutral either way; burnt is −50% anywhere. |
| 224 | 66 | 338 | 679 | `cc.manual.score.5` | 上层区偏好浅烘，下层区偏好深烘；中烘在两区均无增减。 | The Upper Levels pay more for light roasts, the Lower Levels for dark; medium is neutral in both. |

---

## 第 9 页 · 注意事项

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 26 | 52 | 77 | `cc.manual.chain.1` | 三项注意 | Three notes |
| 74 | 44 | 221 | 392 | `cc.manual.chain.2` | 搅拌阶段不加水；水在萃取阶段加入。 | Water is added at the brewing stage, not while blending. |
| 124 | 44 | 364 | 469 | `cc.manual.chain.3` | 研磨后的咖啡粉倒入其他容器会清除研磨状态，恢复为未研磨。 | Pouring ground coffee into another container resets it to unground. |
| 174 | 66 | 390 | 749 | `cc.manual.chain.4` | 焦咖啡粉研磨不会加分但是仍可萃取，只是赚得不多，不建议丢弃。 | Grinding burnt coffee earns no bonus, but it still brews; it just does not earn much, so do not discard it. |

---

## 排版检查

按全角 13 px / 半角 7 px、每行 254 px、行高 22 px 估算，没有元素超出所在的高度。
