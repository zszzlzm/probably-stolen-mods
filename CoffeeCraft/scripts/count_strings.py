# -*- coding: utf-8 -*-
"""按组统计本地化词条数，并生成附录 C 的「数量（本版）」表。

为什么要有这个脚本（2026-12-01）：附录 C 那张条数表一直是手写的，行加起来
**198**、实际 **214**——差 16 条也没人发现，因为没有任何守卫把表和 CSV 对上。
同一天 R4 也被发现只打印前 8 条（实际缺 24 条）。结论：**凡是「数量」都必须由代码算**。

用法：
    python scripts/count_strings.py             # 只打印
    python scripts/count_strings.py --check     # 与附录 C 里的表比对（check_strings 的 R7 调它）
    python scripts/count_strings.py --write     # 重写附录 C 里 <!-- count:begin --> … <!-- count:end -->

分组规则是**有序、互斥**的（第一条命中即归属），所以每组加起来正好等于总条数；
任何键没被规则覆盖都会报错，不会静默漏掉。
"""

import io
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOC = os.path.join(HERE, 'mod', 'Localization')
C = os.path.join(HERE, 'APPENDIX_C_localization.md')

BEGIN = '<!-- count:begin -->'
END = '<!-- count:end -->'

# (组名, 判定函数)。**顺序即优先级**，第一条命中即归属，保证互斥。
RULES = [
    ('液体',             lambda k: k.startswith('cc.liquid.')),
    ('机器',             lambda k: k.startswith('cc.machine.')),
    ('物品与名称',       lambda k: k.startswith('cc.item.')
                                  or k == 'cc.coffee.region'
                                  or k == 'cc.name.pulp'),
    ('手册',             lambda k: k.startswith('cc.manual.')),
    ('弹窗',             lambda k: k.startswith('cc.dialog.')),
    ('上架（套装）',     lambda k: k.startswith('cc.upgrade.')),
    ('起始专精',         lambda k: k.startswith('cc.scenario.')),
    ('机器能力行',       lambda k: k.startswith('cc.tooltip.machine.')),
    ('按钮说明',         lambda k: k.startswith('cc.tooltip.')),
    ('面板·烘焙',        lambda k: k.startswith('cc.panel.roaster.')),
    ('面板·研磨',        lambda k: k.startswith('cc.panel.grinder.')),
    ('面板·萃取',        lambda k: k.startswith('cc.panel.brewer.')),
    ('调试机',           lambda k: k.startswith('cc.panel.probe.')
                                  or k.startswith('cc.status.probe.')
                                  or k.startswith('cc.probe.')
                                  or k.endswith('.selftest')),
    ('面板·通用',        lambda k: k.startswith('cc.panel.')),
    ('状态·烘焙',        lambda k: k.startswith('cc.status.roaster.')),
    ('状态·研磨',        lambda k: k.startswith('cc.status.grinder.')),
    ('状态·萃取',        lambda k: k.startswith('cc.status.brewer.')),
]


def load_keys(path):
    keys = []
    for line in io.open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.lstrip().startswith('#'):
            continue
        k = line.split(',', 1)[0].strip()
        if k:
            keys.append(k)
    return keys


def count(keys):
    """→ [(组名, 代表键, 条数)]，顺序同 RULES；顺带返回没归类的键。"""
    buckets = dict((label, []) for label, _ in RULES)
    orphans = []
    for k in keys:
        for label, match in RULES:
            if match(k):
                buckets[label].append(k)
                break
        else:
            orphans.append(k)
    rows = []
    for label, _ in RULES:
        got = sorted(buckets[label])
        if got:
            rows.append((label, got[0], len(got)))
    return rows, orphans


def render(keys):
    rows, orphans = count(keys)
    if orphans:
        raise SystemExit('有 %d 条键没被分组规则覆盖（先补 RULES）：%s'
                         % (len(orphans), orphans))
    out = ['| 组 | 键形如 | 数量（本版） |', '|---|---|---|']
    for label, sample, n in rows:
        out.append('| %s | `%s` | %d |' % (label, sample, n))
    out.append('| **合计** | | **%d** |' % len(keys))
    return '\n'.join(out)


def read_block(text):
    at = text.find(BEGIN)
    if at < 0:
        return None
    b = text.find(END, at)
    if b < 0:
        return None
    return text[at + len(BEGIN):b].strip()


def norm(block):
    return '\n'.join(line.strip() for line in block.strip().split('\n') if line.strip())


def main(argv):
    keys = load_keys(os.path.join(LOC, 'zh.csv'))
    table = render(keys)
    if '--write' in argv:
        text = io.open(C, encoding='utf-8').read()
        at = text.find(BEGIN)
        b = text.find(END, at)
        if at < 0 or b < 0:
            raise SystemExit('附录 C 里找不到 %s … %s 标记' % (BEGIN, END))
        text = text[:at + len(BEGIN)] + '\n' + table + '\n' + text[b:]
        io.open(C, 'w', encoding='utf-8', newline='\n').write(text)
        print('已重写附录 C 的条数表（%d 条）' % len(keys))
        return 0
    if '--check' in argv:
        block = read_block(io.open(C, encoding='utf-8').read())
        if block is None:
            print('附录 C 里没有条数表标记，跳过')
            return 0
        if norm(block) != norm(table):
            print('条数表与 CSV 实际分布不一致：')
            print('--- 文档里 ---')
            print(block)
            print('--- 实际 ---')
            print(table)
            return 1
        print('条数表一致（%d 条）' % len(keys))
        return 0
    print(table)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
