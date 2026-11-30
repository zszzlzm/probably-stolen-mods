# -*- coding: utf-8 -*-
"""2026-11-30 打磨：玩家可见文案里的「浆」全部改掉（K-85）。

原则（用户拍板）：
  * 物质名用「糊」——和原版 `coffee_mush`「咖啡豆糊」对齐；
  * 界面术语不再用「浆」：容器叫「原料瓶」，量叫「料」，比例叫「料占比」；
  * 英文 `pulp` → `mash`（pulp 在咖啡语境指果肉，语义错了）。

键名与标签 id 全都不动，只改文案值——旧存档不受影响。

用法：python scripts/rename_pulp.py
"""

import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'APPENDIX_C_localization.md')

# key -> (新中文, 新英文)
NEW = {
    # ── 4 种液体 ───────────────────────────────────────────────
    'cc.liquid.cc_light.name':  (u'浅烘咖啡糊', 'Light Roast Mash'),
    'cc.liquid.cc_medium.name': (u'中烘咖啡糊', 'Medium Roast Mash'),
    'cc.liquid.cc_dark.name':   (u'深烘咖啡糊', 'Dark Roast Mash'),
    'cc.liquid.cc_burnt.name':  (u'焦咖啡糊', 'Burnt Mash'),

    # ── 机器描述 ───────────────────────────────────────────────
    'cc.machine.cc_brewer.short': (u'按剂量取料、按水量萃取，压出一件成品。',
                                   'Draws mash by dose, brews with water, presses out one cup.'),
    'cc.machine.cc_brewer.desc':  (None,   # 中文本来没有「浆」，只改英文
                                   'Brews with water and presses the mash into a cup that can be sold or drunk.'),
    'cc.machine.cc_grinder.short': (u'按研磨度与剂量搬运糊料，并把参数写入标签。',
                                    'Moves mash at the selected grind and dose, and tags the bottle.'),
    'cc.machine.cc_roaster.short': (u'按时间轴烘焙咖啡糊，成品档位由结束时刻决定。',
                                    'Roasts mash on a timeline; the roast level follows the moment you stop.'),
    'cc.machine.cc_roaster.desc':  (u'按时间轴将咖啡糊烘焙至目标档位；依据指示灯与爆裂声判断结束时刻。',
                                    'Roasts coffee mash to the selected level. The indicator lights and the cracks show when to stop.'),

    # ── 面板 ───────────────────────────────────────────────────
    'cc.panel.brewer.pulp':      (u'料', 'Mash'),
    'cc.panel.brewer.pulp_slot': (u'原料瓶', 'Input'),
    'cc.panel.brewer.left':      (u'余量', 'Left'),
    'cc.panel.brewer.share':     (u'料占比', 'Mash share'),
    'cc.panel.grinder.conc':     (u'料占比', 'Mash share'),
    'cc.panel.grinder.left':     (u'余量', 'Left'),
    'cc.panel.grinder.dose_value': (u'{0} s → {1} ml（含料 {2} ml）', '{0} s → {1} ml ({2} ml mash)'),
    'cc.panel.roaster.bottle':   (u'原料瓶', 'Input'),

    # ── 状态行 ─────────────────────────────────────────────────
    'cc.status.brewer.mixed':     (u'瓶内混了两种烘焙度', 'Two roast levels in one bottle'),
    'cc.status.brewer.no_bottle': (u'原料瓶为空', 'No input bottle'),
    'cc.status.brewer.not_pulp':  (u'瓶内不是咖啡糊', 'That is not coffee mash'),
    'cc.status.brewer.too_little': (u'料不足一杯（至少 {0} ml）', 'Not enough mash for a cup (needs {0} ml)'),
    'cc.status.grinder.mixed':     (u'瓶内混了两种烘焙度', 'Two roast levels in one bottle'),
    'cc.status.grinder.moved':     (u'已搬 {0} ml · 含料 {1} ml', 'Moved {0} ml · {1} ml mash'),
    'cc.status.grinder.no_slot':   (u'槽内没有可研磨的料', 'Nothing to grind'),
    'cc.status.grinder.not_pulp':  (u'瓶内无咖啡糊', 'That is not mash'),
    'cc.status.roaster.already_burnt': (u'已焦，再烘也不会变', 'Already burnt; roasting will not change it'),
    'cc.status.roaster.no_pulp':   (u'原料瓶内无可用料', 'No usable mash in the bottle'),

    # ── 悬停 ───────────────────────────────────────────────────
    'cc.tooltip.brewer.not_pulp': (u'原料瓶内不是咖啡糊', 'The input slot does not hold coffee mash'),
    'cc.tooltip.roaster.no_pulp': (u'原料瓶内没有可烘焙的料', 'No mash to roast'),

    # ── 手册 ───────────────────────────────────────────────────
    'cc.manual.about.3': (u'先用搅拌机将豆打成糊，三台机器依次处理，最后由咖啡机压制成杯。',
                          'Beans are blended into a mash, the three machines run in order, and the brewer presses the result into a cup.'),
    'cc.manual.chain.3': (u'研磨后的糊倒入其他容器会清除研磨状态，恢复为未研磨。',
                          'Pouring ground mash into another container clears its grind state; it reverts to unground.'),
    'cc.manual.chain.4': (u'焦糊仍可出售，仅价格低廉，不建议丢弃。',
                          'Burnt mash still sells at a low price; discarding it is not advised.'),
    'cc.manual.score.3': (u'剂量：取料量越接近标准值，得分越高；偏差 2 ml 即显著失分。',
                          'Dose: the closer the drawn amount to the standard, the higher the score; a 2 ml deviation costs sharply.'),
}


def main():
    lines = io.open(SRC, encoding='utf-8').read().split('\n')
    hits = {}
    out = []
    row_re = re.compile(r'^\|\s*`([^`]+)`\s*\|(.*)$')
    for line in lines:
        m = row_re.match(line)
        if m and m.group(1) in NEW:
            key = m.group(1)
            zh, en = NEW[key]
            cells = [c.strip() for c in m.group(2).strip().strip('|').split('|')]
            old_zh = cells[0] if len(cells) > 0 else ''
            old_en = cells[1] if len(cells) > 1 else ''
            new_zh = zh if zh is not None else old_zh
            line = '| `%s` | %s | %s |' % (key, new_zh, en)
            hits[key] = (old_zh, old_en, new_zh, en)
        out.append(line)

    io.open(SRC, 'w', encoding='utf-8', newline='').write('\n'.join(out))

    missing = [k for k in NEW if k not in hits]
    print('replaced %d rows, %d keys not found in doc' % (len(hits), len(missing)))
    for k in missing:
        print('  MISSING', k)
    for k, (oz, oe, nz, ne) in sorted(hits.items()):
        if oz == nz and oe == ne:
            print('  unchanged', k)
    print('done')


if __name__ == '__main__':
    main()
