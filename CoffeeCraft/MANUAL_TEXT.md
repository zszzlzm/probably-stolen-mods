# 咖啡工艺手册 · 文案总览

共 **8 页**、**40** 个文字元素。下表按页面在游戏里从上到下的顺序排列，`y` / `h` 是元素在书页设计坐标里的位置与高度。

> 这份文件由 `scripts/dump_manual_text.py` 生成，读的是 `mod/Books/cc_manual.json` 与 `mod/Localization/zh.csv` / `en.csv`，不是手抄。改完文案重跑一次即可。

---

## 第 1 页 · 封面

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 44 | 34 | 52 | 84 | `cc.manual.about.1` | 咖啡工艺 | Coffee Craft |
| 104 | 40 | 351 | 511 | `cc.manual.about.2` | 自一颗生豆至一杯咖啡，其间为烘焙、研磨、萃取三道工序。 | Roasting, grinding and brewing: three processes between a bean and a cup. |
| 152 | 72 | 403 | 714 | `cc.manual.about.3` | 先用搅拌机将豆打成糊，三台机器依次处理，最后由咖啡机萃取成杯。 | Beans are blended into a mash, the three machines run in order, and the brewer extracts it into a cup. |

---

## 第 2 页 · 操作流程：烘焙

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 24 | 112 | 168 | `cc.manual.process.1` | 烘焙机 · 定烘焙度 | Roaster · sets the roast |
| 62 | 44 | 286 | 259 | `cc.manual.process.2` | 装能量电池，把装咖啡豆糊的瓶子放进原料瓶槽。 | Energy cell in, load the mash bottle. |
| 112 | 44 | 260 | 322 | `cc.manual.process.3` | 调火力后按「开始」；档位越高，全程越短。 | Set heat and press Start; higher runs shorter. |
| 162 | 44 | 299 | 378 | `cc.manual.process.4` | 灯按阶段变色；要哪一档，就在那一段按「结束」。 | Lamps mark each stage; press Stop in the one you want. |

---

## 第 3 页 · 操作流程：研磨与萃取

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 24 | 112 | 168 | `cc.manual.process.5` | 研磨机 · 定研磨度 | Grinder · sets the grind |
| 62 | 44 | 234 | 371 | `cc.manual.process.6` | 原料瓶、成品瓶各放一个，装能量电池。 | One input and one output bottle, plus an energy cell. |
| 112 | 44 | 351 | 434 | `cc.manual.process.7` | 调研磨度和剂量后按「研磨」；成品瓶写明烘焙度与研磨度。 | Set grind and dose, press Grind; the output bottle is labeled. |
| 162 | 24 | 138 | 217 | `cc.manual.process.8` | 咖啡机 · 定杯量与水质 | Brewer · sets the cup and water |
| 190 | 44 | 444 | 455 | `cc.manual.process.9` | 原料瓶、水箱各就位，装能量电池；1 个化学模块解锁水量，2 个解锁连续。 | Input, water tank, cell; 1 chemistry unlocks water, 2 continuous. |
| 240 | 44 | 406 | 476 | `cc.manual.process.10` | 调剂量与水量后按「萃取」，成品进输出；水质低于 80 % 按钮锁死。 | Set dose and water, press Brew. Cups fill output; water <80 % locks. |

---

## 第 4 页 · 烘焙时间轴

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 36 | 26 | 118 | 168 | `cc.manual.roast.1` | 烘焙时间轴（1 档） | Roast timeline (level 1) |
| 74 | 26 | 263 | 399 | `cc.manual.roast.2` | 脱水：0–10 s，绿灯；此段结束不改变档位。 | Drying: 0–10 s, green light. Ending here changes nothing. |
| 106 | 44 | 322 | 595 | `cc.manual.roast.3` | 一爆：10–20 s，黄灯，爆裂声趋密；此时结束为浅烘。 | First crack: 10–20 s, yellow light, cracks quicken. Ending here yields a light roast. |
| 156 | 32 | 270 | 399 | `cc.manual.roast.4` | 一爆尾声：20–30 s，橙灯；此时结束为中烘。 | Tailing first crack: 20–30 s, orange light. Medium roast. |
| 194 | 44 | 322 | 441 | `cc.manual.roast.5` | 二爆：30–40 s，红灯，爆裂声转钝；此时结束为深烘。 | Second crack: 30–40 s, red light, cracks grow dull. Dark roast. |
| 244 | 44 | 289 | 595 | `cc.manual.roast.6` | 超过 40 s 判定为焦；红灯闪烁，机器自动结束。 | Past 40 s the batch burns: the light flashes red and the machine stops automatically. |

---

## 第 5 页 · 一杯的价值

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 36 | 26 | 156 | 252 | `cc.manual.score.1` | 一杯的价值取决于三项指标 | A cup's value rests on three factors |
| 74 | 32 | 234 | 469 | `cc.manual.score.2` | 研磨度：越接近该档最佳值，得分越高。 | Grind: the closer to the mark for that roast, the higher the score. |
| 112 | 44 | 380 | 728 | `cc.manual.score.3` | 剂量：取料量越接近标准值，得分越高；偏差 2 ml 即显著失分。 | Dose: the closer the drawn amount to the standard, the higher the score; a 2 ml deviation costs sharply. |
| 162 | 44 | 305 | 476 | `cc.manual.score.4` | 水质：低于 96 % 逐级扣分；低于 80 % 不予开工。 | Water: below 96 % costs points; below 80 % the machine will not run. |
| 212 | 44 | 338 | 714 | `cc.manual.score.5` | 上层区偏好浅烘，下层区偏好深烘；中烘在两区均无增减。 | The upper district pays more for light roasts, the lower district for dark; medium is neutral in both. |

---

## 第 6 页 · 成品分级

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 24 | 52 | 70 | `cc.manual.grade.1` | 成品分级 | Cup Grades |
| 62 | 44 | 315 | 476 | `cc.manual.grade.2` | Q 满分 100，越高越值钱；送到对的区还能多卖三成。 | Q runs 0–100; higher pays more, and the right district adds a third. |
| 112 | 24 | 207 | 245 | `cc.manual.grade.3` | 精品级 · Q 95–100 · 212–222 cr | Exceptional · Q 95–100 · 212–222 cr |
| 140 | 24 | 200 | 189 | `cc.manual.grade.4` | 上品级 · Q 85–94 · 192–210 cr | Fine · Q 85–94 · 192–210 cr |
| 168 | 24 | 200 | 189 | `cc.manual.grade.5` | 良品级 · Q 75–84 · 172–190 cr | Good · Q 75–84 · 172–190 cr |
| 196 | 24 | 200 | 189 | `cc.manual.grade.6` | 合格级 · Q 60–74 · 142–170 cr | Fair · Q 60–74 · 142–170 cr |
| 224 | 24 | 200 | 189 | `cc.manual.grade.7` | 次品级 · Q 40–59 · 102–140 cr | Poor · Q 40–59 · 102–140 cr |
| 252 | 24 | 186 | 189 | `cc.manual.grade.8` | 废品级 · Q 0–39 · 22–100 cr | Ruined · Q 0–39 · 22–100 cr |

---

## 第 7 页 · 区域

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 34 | 24 | 52 | 133 | `cc.manual.grade.9` | 区域差异 | Where the Cups Sell |
| 66 | 44 | 240 | 266 | `cc.manual.grade.10` | 浅烘送上层区 +30 %；送到下层 −30 %。 | Light roast: upper +30 %, lower −30 %. |
| 118 | 44 | 240 | 259 | `cc.manual.grade.11` | 深烘送下层区 +30 %；送到上层 −30 %。 | Dark roast: lower +30 %, upper −30 %. |
| 170 | 44 | 263 | 378 | `cc.manual.grade.12` | 中烘两区都不加不减；焦糊送哪都是 −50 %。 | Medium is neutral either way; burnt is −50 % anywhere. |

---

## 第 8 页 · 注意事项

| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |
|---|---|---|---|---|---|---|
| 36 | 26 | 52 | 77 | `cc.manual.chain.1` | 三项注意 | Three notes |
| 74 | 32 | 221 | 392 | `cc.manual.chain.2` | 搅拌阶段不加水；水在萃取阶段加入。 | Water is added at the brewing stage, not while blending. |
| 114 | 44 | 338 | 630 | `cc.manual.chain.3` | 研磨后的糊倒入其他容器会清除研磨状态，恢复为未研磨。 | Pouring ground mash into another container clears its grind state; it reverts to unground. |
| 164 | 44 | 247 | 476 | `cc.manual.chain.4` | 焦糊仍可出售，仅价格低廉，不建议丢弃。 | Burnt mash still sells at a low price; discarding it is not advised. |

---

## 可能超框的元素

按全角 13 px / 半角 7 px、每行 254 px、行高 22 px 估算，下面这些可能排不下：

- 第 1 页 `cc.manual.about.2`：中文 需 351 px / 这个高度只放得下 254 px（1 行）
- 第 1 页 `cc.manual.about.2`：英文 需 511 px / 这个高度只放得下 254 px（1 行）
- 第 4 页 `cc.manual.roast.2`：中文 需 263 px / 这个高度只放得下 254 px（1 行）
- 第 4 页 `cc.manual.roast.2`：英文 需 399 px / 这个高度只放得下 254 px（1 行）
- 第 4 页 `cc.manual.roast.3`：英文 需 595 px / 这个高度只放得下 508 px（2 行）
- 第 4 页 `cc.manual.roast.4`：中文 需 270 px / 这个高度只放得下 254 px（1 行）
- 第 4 页 `cc.manual.roast.4`：英文 需 399 px / 这个高度只放得下 254 px（1 行）
- 第 4 页 `cc.manual.roast.6`：英文 需 595 px / 这个高度只放得下 508 px（2 行）
- 第 5 页 `cc.manual.score.2`：英文 需 469 px / 这个高度只放得下 254 px（1 行）
- 第 5 页 `cc.manual.score.3`：英文 需 728 px / 这个高度只放得下 508 px（2 行）
- 第 5 页 `cc.manual.score.5`：英文 需 714 px / 这个高度只放得下 508 px（2 行）
- 第 8 页 `cc.manual.chain.2`：英文 需 392 px / 这个高度只放得下 254 px（1 行）
- 第 8 页 `cc.manual.chain.3`：英文 需 630 px / 这个高度只放得下 508 px（2 行）
