# -*- coding: utf-8 -*-
"""把玩家可见、含「浆」字的文案导成一份带归属标注的文本表。

数据源只有两处（都是玩家真正看得到的）：
  * mod/Localization/zh.csv + en.csv —— 本地化文案
  * mod/manifest.xml <Description> —— 模组菜单 / 工坊页描述

代码里的中文注释不算「玩家可见」，不收录；`src/*.cs` 目前也没有硬编码中文。

改完文案重跑一次即可：

    python scripts/dump_pulp_texts.py
"""

import io
import os
import re
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'PULP_TEXTS.txt')
NEEDLE = u'浆'

# 键 -> (类型, 归属, 显示位置)
# 没有单独列出的键走下面的前缀规则。
OVERRIDES = {
    'cc.panel.brewer.pulp':       (u'读数标签', u'咖啡机', u'右侧控制列「浆:」那一行的标签'),
    'cc.panel.brewer.pulp_slot':  (u'槽位标题', u'咖啡机', u'面板左上第二个槽位「浆瓶」'),
    'cc.panel.brewer.left':       (u'读数标签', u'咖啡机', u'右侧控制列「余浆」'),
    'cc.panel.brewer.share':      (u'读数标签', u'咖啡机', u'右侧控制列「浆占比」'),
    'cc.panel.grinder.conc':      (u'读数标签', u'研磨机', u'右侧控制列「浆占比」'),
    'cc.panel.grinder.dose_value':(u'读数模板', u'研磨机', u'右侧控制列剂量读数'),
    'cc.panel.grinder.left':      (u'读数标签', u'研磨机', u'右侧控制列「余浆」'),
    'cc.panel.roaster.bottle':    (u'槽位标题', u'烘焙机', u'面板槽位「浆瓶」'),
    'cc.manual.about.3':          (u'手册正文', u'咖啡工艺手册', u'第 1 页「关于」第三句'),
    'cc.manual.chain.3':          (u'手册正文', u'咖啡工艺手册', u'工艺流程页第 3 条'),
    'cc.manual.chain.4':          (u'手册正文', u'咖啡工艺手册', u'工艺流程页第 4 条'),
    'cc.manual.score.3':          (u'手册正文', u'咖啡工艺手册', u'评分页第 3 条（剂量）'),
}

PREFIX = [
    ('cc.liquid.',            u'液体名',   u'咖啡浆（4 种液体）', u'瓶内液体名、机器面板读数、物品 tooltip'),
    ('cc.machine.cc_brewer.', u'机器描述', u'咖啡机',            u'机器物品的 tooltip'),
    ('cc.machine.cc_grinder.',u'机器描述', u'研磨机',            u'机器物品的 tooltip'),
    ('cc.machine.cc_roaster.',u'机器描述', u'烘焙机',            u'机器物品的 tooltip'),
    ('cc.panel.brewer.',      u'面板文案', u'咖啡机',            u'面板右侧控制列'),
    ('cc.panel.grinder.',     u'面板文案', u'研磨机',            u'面板右侧控制列'),
    ('cc.panel.roaster.',     u'面板文案', u'烘焙机',            u'面板右侧控制列'),
    ('cc.status.brewer.',     u'状态提示', u'咖啡机',            u'面板底部状态行'),
    ('cc.status.grinder.',    u'状态提示', u'研磨机',            u'面板底部状态行'),
    ('cc.status.roaster.',    u'状态提示', u'烘焙机',            u'面板底部状态行'),
    ('cc.tooltip.brewer.',    u'悬停提示', u'咖啡机',            u'按钮 / 槽位的 tooltip'),
    ('cc.tooltip.grinder.',   u'悬停提示', u'研磨机',            u'按钮 / 槽位的 tooltip'),
    ('cc.tooltip.roaster.',   u'悬停提示', u'烘焙机',            u'按钮 / 槽位的 tooltip'),
    ('cc.manual.',            u'手册正文', u'咖啡工艺手册',      u'手册页'),
]

GROUPS = [
    u'咖啡浆（4 种液体）',
    u'咖啡机',
    u'研磨机',
    u'烘焙机',
    u'咖啡工艺手册',
    u'模组本体',
]


def load(path):
    rows = []
    for line in io.open(path, encoding='utf-8-sig'):
        line = line.rstrip('\n')
        if not line or line.startswith('#') or ',' not in line:
            continue
        key, value = line.split(',', 1)
        value = value.strip()
        if value.startswith('"') and value.endswith('"'):
            value = value[1:-1]
        rows.append((key, value))
    return dict(rows)


def classify(key):
    if key in OVERRIDES:
        return OVERRIDES[key]
    for pre, kind, owner, where in PREFIX:
        if key.startswith(pre):
            # 机器名 / 机器描述分一下
            if kind == u'机器描述':
                kind = u'机器短描述' if key.endswith('.short') else u'机器长描述'
            return kind, owner, where
    return u'其他', u'未分类', u''


def width(text):
    """全角算 2 列，用来对齐。"""
    total = 0
    for ch in text:
        total += 2 if ord(ch) > 0x2E7F else 1
    return total


def pad(text, cols):
    return text + ' ' * max(0, cols - width(text))


def cut(text, cols):
    """按显示宽度截断，超出留一个省略号。返回 (显示串, 是否截断)。"""
    if width(text) <= cols:
        return text, False
    out = ''
    used = 0
    for ch in text:
        w = 2 if ord(ch) > 0x2E7F else 1
        if used + w > cols - 2:
            break
        out += ch
        used += w
    return out + u'…', True


def main():
    zh = load(os.path.join(ROOT, 'mod', 'Localization', 'zh.csv'))
    en = load(os.path.join(ROOT, 'mod', 'Localization', 'en.csv'))

    entries = []
    for key, text in zh.items():
        if NEEDLE in text:
            kind, owner, where = classify(key)
            entries.append((key, text, en.get(key, ''), kind, owner, where))

    # manifest 描述
    manifest = os.path.join(ROOT, 'mod', 'manifest.xml')
    if os.path.exists(manifest):
        raw = io.open(manifest, encoding='utf-8-sig').read()
        m = re.search(r'<Description>(.*?)</Description>', raw, re.S)
        if m and NEEDLE in m.group(1):
            # 原文件是「中文一行 + 换行 + 英文一行」，拆开分别当 zh/en 用。
            body = m.group(1).strip()
            parts = [x.strip() for x in body.split('\n') if x.strip()]
            zh_part = u''
            en_part = u''
            for part in parts:
                if re.search(u'[\u4e00-\u9fff]', part):
                    zh_part = (zh_part + ' ' + part).strip()
                else:
                    en_part = (en_part + ' ' + part).strip()
            entries.append(('manifest.xml <Description>', zh_part, en_part,
                            u'模组描述', u'模组本体', u'游戏「模组」菜单、工坊页'))

    entries.sort(key=lambda e: (e[4], e[0]))

    order = list(GROUPS)
    stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')

    lines = []
    lines.append(u'咖啡工艺（CoffeeCraft）· 玩家可见的「浆」字文案')
    lines.append(u'')
    lines.append(u'生成时间：' + stamp)
    lines.append(u'来源：mod/Localization/zh.csv + en.csv、mod/manifest.xml（共 %d 条）' % len(entries))
    lines.append(u'不含：代码注释里的「浆」（玩家看不到）；src/*.cs 无硬编码中文。')
    lines.append(u'重新生成：python scripts/dump_pulp_texts.py')
    lines.append(u'')

    truncated = []
    col_key = max([width(e[0]) for e in entries] + [width(u'键')]) + 2
    col_type = max([width(e[3]) for e in entries] + [width(u'类型')]) + 2
    col_where = min(42, max([width(e[5]) for e in entries] + [width(u'显示位置')]) + 2)

    for group in order:
        rows = [e for e in entries if e[4] == group]
        if not rows:
            continue
        lines.append(u'=' * 100)
        lines.append(u'%s —— %d 条' % (group, len(rows)))
        lines.append(u'=' * 100)
        header = (pad(u'键', col_key) + pad(u'类型', col_type)
                  + pad(u'中文', 26) + pad(u'显示位置', col_where) + u'英文')
        lines.append(header)
        lines.append(u'-' * 110)
        for key, text, en_text, kind, owner, where in rows:
            zh_show, cut_zh = cut(text, 26)
            where_show, cut_where = cut(where, col_where)
            en_show, cut_en = cut(en_text, 46)
            if cut_zh:
                truncated.append((key, u'中文', text))
            if cut_en:
                truncated.append((key, u'英文', en_text))
            lines.append(pad(key, col_key) + pad(kind, col_type)
                         + pad(zh_show, 26) + pad(where_show, col_where) + en_show)
        lines.append(u'')

    # 汇总
    lines.append(u'=' * 100)
    lines.append(u'按类型汇总')
    lines.append(u'=' * 100)
    counts = {}
    for e in entries:
        counts[e[3]] = counts.get(e[3], 0) + 1
    for kind in sorted(counts, key=lambda k: -counts[k]):
        lines.append(u'  %s：%d 条' % (pad(kind, 14), counts[kind]))
    lines.append(u'')
    lines.append(u'按归属汇总')
    lines.append(u'-' * 100)
    owner_counts = {}
    for e in entries:
        owner_counts[e[4]] = owner_counts.get(e[4], 0) + 1
    for owner in order:
        if owner in owner_counts:
            lines.append(u'  %s：%d 条' % (pad(owner, 20), owner_counts[owner]))

    if truncated:
        lines.append(u'')
        lines.append(u'=' * 100)
        lines.append(u'被截断的原文（完整版本）')
        lines.append(u'=' * 100)
        seen = set()
        for key, field, full in truncated:
            tag = (key, field)
            if tag in seen:
                continue
            seen.add(tag)
            lines.append(u'%s [%s]' % (key, field))
            lines.append(u'    ' + full)
            lines.append(u'')

    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('wrote %s (%d entries)' % (OUT, len(entries)))


if __name__ == '__main__':
    main()
