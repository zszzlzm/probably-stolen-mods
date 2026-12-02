# -*- coding: utf-8 -*-
"""数字账：A§7.4 / §7.5 的常量 ↔ `Balance.cs`（全 MATCH 才算通过）。

规矩同 `verify_prices.py`：文档给 claim、`Balance.cs` 给唯一实现、这里只做比对。
它同时守「只有一份副本」——`Scenario.cs` / `Upgrade.cs` 里再出现这些字面量就红。

    python scripts\\verify_scenario.py
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(HERE, 'APPENDIX_A_balance.md')
BALANCE = os.path.join(HERE, 'src', 'Balance.cs')
SCENARIO = os.path.join(HERE, 'src', 'Scenario.cs')
UPGRADE = os.path.join(HERE, 'src', 'Upgrade.cs')

MINUS = u'\u2212'
RESULT = []


def claim(name, ok, detail=''):
    RESULT.append((name, bool(ok), detail))


def read(path):
    return io.open(path, encoding='utf-8').read()


def num(text):
    s = text.replace('**', '').replace('%', '').replace(MINUS, '-').strip()
    m = re.search(r'[-+]?\d+(?:\.\d+)?', s)
    return float(m.group(0)) if m else None


def consts(path):
    """`internal const int Foo = 700;` → {Foo: 700}"""
    return {name: int(value) for name, value in
            re.findall(r'internal const int (\w+)\s*=\s*(-?\d+);', read(path))}


def a75_rows(text):
    """A§7.5 表格 → {项: 值}"""
    out = {}
    inside = False
    for line in text.splitlines():
        if re.match(r'^###\s*7\.5', line):
            inside = True
            continue
        if inside and re.match(r'^#{2,3}\s', line):
            break
        if not inside or not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 2 or cells[0] in (u'项', u'---') or set(cells[0]) <= set('-: '):
            continue
        out[cells[0]] = num(cells[1])
    return out


def a75_block(text):
    """A§7.5 整段原文（用来做表格之外的文字断言）"""
    out = []
    inside = False
    for line in text.splitlines():
        if re.match(r'^###\s*7\.5', line):
            inside = True
            continue
        if inside and re.match(r'^#{2,3}\s', line):
            break
        if inside:
            out.append(line)
    return u'\n'.join(out)


def main():
    text = read(A)
    rows = a75_rows(text)
    b = consts(BALANCE)

    plan = [
        (u'现金', u'ScenarioCashPenalty', 1.0),     # A 写的是扣减（负号），Balance 存正数
        (u'租金', u'ScenarioRentPenalty', 1.0),
        (u'预装电', u'ScenarioPowerPerMachine', 1.0),
        (u'生豆', u'ScenarioBeans', 1.0),
        (u'饮用水', u'ScenarioWaters', 1.0),
    ]
    for label, name, _ in plan:
        want = rows.get(label)
        got = b.get(name)
        ok = want is not None and got is not None and abs(abs(want) - got) < 1e-9
        claim(u'A§7.5「%s」= %s' % (label, name), ok, u'文档 %s / Balance %s' % (want, got))

    m = re.search(r'\|\s*上架\s*\|\s*套装\s*\*\*(\d+)\*\*', text)
    kit_doc = float(m.group(1)) if m else None
    claim(u'A§7.4「上架·套装」= KitCost', kit_doc is not None and b.get('KitCost') == kit_doc,
          u'文档 %s / Balance %s' % (kit_doc, b.get('KitCost')))

    # 唯一副本：使用点不许再写裸数字
    scenario_src = read(SCENARIO)
    claim(u'Scenario.cs 不再自带 int 常量', 'const int' not in scenario_src,
          u'发现 const int 字面量')
    used = re.findall(r'Balance\.(Scenario\w+)', scenario_src)
    claim(u'Scenario.cs 引用 Balance 的五个常量',
          set(used) == set(name for _, name, _ in plan),
          u'引用到 %s' % sorted(set(used)))
    claim(u'Upgrade.cs 不再自带 KitCost 字面量',
          not re.search(r'const int KitCost\s*=', read(UPGRADE)),
          u'Upgrade.cs 里还有 const int KitCost')

    # 2026-12-02：开局两瓶水必须是灌满的基础水（K-109），不能退回空瓶
    block = a75_block(text)
    water_line = next((l for l in block.splitlines()
                       if l.startswith('|') and u'饮用水' in l), u'')
    claim(u'A§7.5「饮用水」写明基础水 / 750 ml',
          u'基础水' in water_line and u'750' in water_line,
          water_line.strip() or u'没找到饮用水那行')
    claim(u'Scenario.cs 灌的是基础水（FillWithBaseWater）',
          'WaterHelper.FillWithBaseWater' in scenario_src,
          u'Scenario.cs 里没有 FillWithBaseWater')
    claim(u'Scenario.cs 不再用 GiveStock 发空瓶',
          'GiveStock("bottled_water"' not in scenario_src,
          u'Scenario.cs 还留着 GiveStock("bottled_water", …)')

    bad = 0
    for name, ok, detail in RESULT:
        if not ok:
            bad += 1
            print(u'[MISMATCH] %s  %s' % (name, detail))
    print(u'\n合计 %d MATCH / %d MISMATCH（共 %d 条）' % (len(RESULT) - bad, bad, len(RESULT)))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
