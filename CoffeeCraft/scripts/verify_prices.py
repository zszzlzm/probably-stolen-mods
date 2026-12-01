# -*- coding: utf-8 -*-
"""数字账：A§5 / A§5.2 / SPEC §4.3.1 / F§2.4 的分数与价格（全 MATCH 才算通过）。

三条规矩（借小说项目 `02_文档/工具与流程/审查规程.md` §7）：

1. **账本不重造测量**：分数与价格一律由 `src/Price.cs` + `src/Balance.cs` 经
   `tools/PriceTable` 编译执行得到——本文件只准备输入、读文档里的 claim，不写公式。
2. **表按列读、正文按句子读**：改列名、改写句子都会红；读不到也是 MISMATCH，不静默跳过。
3. **容差 = 半个末位**；价格是整数，必须完全相等。

口径（两处是文档约定，不是代码常量）：
- 标准杯的咖啡因 = 3.1502 ml / 18.5 ml 浆（F§2.4 自检那杯），按剂量等比缩放；
- 一杯总液量 = `d ÷ 0.45 + W`（A§5 注：浆只占 45 %，其余是继承的悬浮液）。

    python scripts\\verify_prices.py [--verbose]
"""
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(HERE, 'APPENDIX_A_balance.md')
F = os.path.join(HERE, 'APPENDIX_F_testing.md')
B = os.path.join(HERE, 'docs', 'implemented', 'SPEC_brewer.md')
SELF_TEST = os.path.join(HERE, 'src', 'BrewSelfTest.cs')
TOOL_PROJ = os.path.join(HERE, 'tools', 'PriceTable', 'PriceTable.csproj')
TOOL_DLL = os.path.join(HERE, 'tools', 'PriceTable', 'bin', 'Release', 'net8.0', 'PriceTable.dll')
TOOL_SRC = [os.path.join(HERE, 'src', 'Balance.cs'), os.path.join(HERE, 'src', 'Price.cs'),
            os.path.join(HERE, 'tools', 'PriceTable', 'Program.cs')]

CAF_PER_PULP = 3.1502 / 18.5
SHARE = 0.45

MINUS = u'\u2212'
VERBOSE = '--verbose' in sys.argv

RESULT = []


def claim(name, ok, detail=''):
    RESULT.append((name, bool(ok), detail))


def near(name, doc, code, tol):
    ok = doc is not None and abs(doc - code) <= tol
    claim(name, ok, '%s / %s' % (fmt(doc, 3), fmt(code, 3)))
    return ok


def exact(name, doc, code):
    ok = doc is not None and int(doc) == int(code)
    claim(name, ok, '%r / %r' % (doc, code))
    return ok


def fmt(value, digits):
    return u'—' if value is None else ('%.' + str(digits) + 'f') % value


# ── 测量：调 tools/PriceTable（同一份源码，不在这里写公式）─────────────

def ensure_built():
    if os.path.exists(TOOL_DLL) and os.path.getmtime(TOOL_DLL) >= max(
            os.path.getmtime(p) for p in TOOL_SRC):
        return True
    print(u'（首次或源码有变，编译 tools/PriceTable …）')
    done = subprocess.run(['dotnet', 'build', TOOL_PROJ, '-c', 'Release', '-v', 'q', '--nologo'],
                          cwd=HERE, capture_output=True, text=True,
                          encoding='utf-8', errors='replace')
    if done.returncode != 0:
        print(done.stdout[-2000:])
        print(done.stderr[-2000:])
        return False
    return os.path.exists(TOOL_DLL)


def measure(cases):
    payload = json.dumps(cases, ensure_ascii=False)
    done = subprocess.run(['dotnet', TOOL_DLL], cwd=HERE, input=payload,
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
    if done.returncode != 0:
        raise SystemExit(u'PriceTable 失败（退出码 %d）：%s' % (done.returncode, done.stderr[-800:]))
    return {row['id']: row for row in json.loads(done.stdout)}


def case(sid, roast, grind, grounded, dose, water, purity_pct, caf=None):
    return {'id': sid, 'roast': roast, 'grind': grind, 'grounded': grounded,
            'dose': dose, 'water': water, 'purityPct': purity_pct,
            'cafMl': CAF_PER_PULP * dose if caf is None else caf, 'share': SHARE}


# ── 读文档 ────────────────────────────────────────────────────────────

def read(path):
    return io.open(path, encoding='utf-8').read()


def num(text):
    """`**18.5**` / `98.4 %` / `−0.063` / `—` → float 或 None。"""
    if text is None:
        return None
    s = text.replace('**', '').replace('`', '').replace('%', '').replace(MINUS, '-').strip()
    if not s or s in (u'—', u'-', u'–'):
        return None
    m = re.search(r'-?\d+(?:\.\d+)?', s)
    return float(m.group(0)) if m else None


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def tables_after(lines, start_re):
    """`start_re` 标题之后的全部表格，止于下一个同级/更高级标题。"""
    start = next((i for i, line in enumerate(lines) if re.match(start_re, line)), None)
    if start is None:
        raise SystemExit(u'找不到小节：%s' % start_re)
    level = len(lines[start]) - len(lines[start].lstrip('#'))
    out, cur = [], None
    for line in lines[start + 1:]:
        m = re.match(r'^(#+)\s', line)
        if m and len(m.group(1)) <= level:
            break
        if line.startswith('|'):
            if cur is None:
                cur = []
                out.append(cur)
            cur.append(line)
        else:
            cur = None
    return [[cells(x) for x in t] for t in out]


def body(rows):
    return [r for r in rows[1:] if not all(set(c) <= set('-: ') for c in r)]


ROAST = [(u'浅', 0), (u'中', 1), (u'深', 2), (u'焦', 3)]
# 情形里没写烘焙档、但数值只对得上某一档的行：显式登记，免得新行被静默跳过。
ROAST_EXTRA = [(u'沟水', 0)]


def roast_of(text):
    for word, value in ROAST + ROAST_EXTRA:
        if word in text:
            return value
    raise SystemExit(u'认不出烘焙档：%r（新加的行要同步这张结算表）' % text)


# ── A§5 / A§5.2 的价格表 ──────────────────────────────────────────────

def check_price_table(label, text, start_re, extra):
    """`extra` = 1 表示表里多一列「档」（A§5.2 有，A§5 没有）。"""
    tables = tables_after(text.splitlines(), start_re)
    rows = body(tables[0])
    cases = []
    for i, row in enumerate(rows):
        situation = row[0].replace('**', '')
        roast = roast_of(row[1] if extra else situation)
        g = num(row[1 + extra])
        dose, water, purity = num(row[2 + extra]), num(row[3 + extra]), num(row[4 + extra])
        grounded = g is not None and u'未研磨' not in situation and roast != 3
        cases.append(case(u'%s-%d' % (label, i), roast, int(g) if g else 0, grounded,
                          dose, water, purity))
    got = measure(cases)
    for i, row in enumerate(rows):
        name = row[0].replace('**', '')
        r = got[u'%s-%d' % (label, i)]
        base = 5 + extra
        near(u'%s「%s」s1' % (label, name), num(row[base]), r['s1'], 0.0006)
        near(u'%s「%s」s2' % (label, name), num(row[base + 1]), r['s2'], 0.0006)
        near(u'%s「%s」s3' % (label, name), num(row[base + 2]), r['s3'], 0.0006)
        near(u'%s「%s」Q' % (label, name), num(row[base + 3]), r['q'], 0.05)
        exact(u'%s「%s」基础价' % (label, name), num(row[base + 4]), r['price'])


# ── SPEC §4.3.1 的两张浓度表 ──────────────────────────────────────────

def check_concentration(text):
    lines = text.splitlines()
    tables = tables_after(lines, r'^###\s*4\.3\.1')
    cases = []
    plan = []
    for table in tables:
        header = table[0][0]
        m = re.search(r'd = ([\d.]+)', header)
        if not m:
            continue
        dose = float(m.group(1))
        for i, row in enumerate(body(table)):
            water = num(row[0])
            sid = u'conc-%s-%d' % (m.group(1), i)
            cases.append(case(sid, 0, 3, True, dose, water, 100.0))
            plan.append((sid, dose, water, row))
    got = measure(cases)
    for sid, dose, water, row in plan:
        r = got[sid]
        near(u'SPEC 浓度表「d=%g / W=%g」一杯 ml' % (dose, water), num(row[1]), r['cupTotal'], 0.06)
        near(u'SPEC 浓度表「d=%g / W=%g」浓度 %%' % (dose, water), num(row[2]), r['conc'] * 100, 0.06)
        near(u'SPEC 浓度表「d=%g / W=%g」系数' % (dose, water), num(row[3]), r['c'], 0.006)


# ── SPEC §4.3.1 正文里的数 ────────────────────────────────────────────

def grab(text, pattern, label):
    m = re.search(pattern, text, re.S)
    if not m:
        claim(u'SPEC 正文找不到：%s' % label, False, u'句子被改写')
        return [None] * 9
    return [float(g) for g in m.groups()]


def check_spec_inline(text):
    ids = ['spec-base', 'spec-dry', 'spec-weak', 'rec-18.5', 'rec-17.5', 'rec-20']
    got = measure([case('spec-base', 0, 3, True, 18.5, 93, 100.0),
                   case('spec-dry', 0, 3, True, 18.5, 90, 100.0),
                   case('spec-weak', 0, 3, True, 18.5, 80, 100.0),
                   case('rec-18.5', 0, 3, True, 18.5, 80, 100.0),
                   case('rec-17.5', 0, 3, True, 17.5, 80, 100.0),
                   case('rec-20', 0, 3, True, 20.0, 80, 100.0)])

    e, s2, price = grab(text, r'只萃出 ([\d.]+) ml → 浆量分掉到 ([\d.]+)、价 \*{0,2}(\d+)', u'水 80 那一段')[:3]
    near(u'SPEC「水 80 → 萃出」', e, got[ids[2]]['e'], 0.06)
    near(u'SPEC「水 80 → s2」', s2, got[ids[2]]['s2'], 0.0006)
    exact(u'SPEC「水 80 → 价」', price, got[ids[2]]['price'])

    near(u'SPEC「18.5 浆要多少水」', grab(text, r'需要 \*\*([\d.]+) ml 水\*\*', u'需要 x ml 水')[0],
         5 * 18.5, 0.001)
    exact(u'SPEC「实际拨的水量」', grab(text, r'实际拨 \*\*(\d+)\*\*', u'实际拨 x')[0],
          got[ids[0]]['recommendedWater'])

    rec = grab(text, r'剂量 18\.5 → (\d+)；17\.5 → (\d+)；20 → (\d+)', u'推荐水量三个点')[:3]
    for dv, want, sid in zip((18.5, 17.5, 20.0), rec, ids[3:]):
        exact(u'SPEC「推荐水量 d=%g」' % dv, want, got[sid]['recommendedWater'])

    exact(u'SPEC「一杯液量」', grab(text, r'≈ \*\*(\d+) ml\*\*', u'一杯约 x ml')[0],
          round(got[ids[0]]['cupTotal']))
    price90, e90 = grab(text, r'标准杯是 \*\*(\d+) 分价\*\*（萃出 ([\d.]+)）', u'默认 90 ml 的分价')[:2]
    exact(u'SPEC「默认 90 的价」', price90, got[ids[1]]['price'])
    near(u'SPEC「默认 90 的萃出」', e90, got[ids[1]]['e'], 0.06)
    exact(u'SPEC「拨到 93 的价」', grab(text, r'拨到 93 才是 (\d+)', u'拨到 93 的价')[0],
          got[ids[0]]['price'])


# ── F§2.4 的期望值（并与 BrewSelfTest.cs 对账）─────────────────────────

def check_f(text):
    src = read(SELF_TEST)
    single = case('f-single', 0, 3, True, 18.5, 93, 100.0, caf=0.0)
    standard = case('f-standard', 0, 3, True, 18.5, 93, 100.0)
    got = measure([single, standard])

    v = grab(text, r'必须是 \*\*(\d+) / (\d+)\*\*', u'case single 的 100 / 205')
    near(u'F「case single 的 Q」', v[0], got['f-single']['q'], 0.05)
    exact(u'F「case single 的 value」', v[1], got['f-single']['price'])
    exact(u'F「带咖啡因的价」', grab(text, r'真杯才是 (\d+)', u'带咖啡因的真杯 222')[0],
          got['f-standard']['price'])

    # 正文的 40 / 100 / 93 与 "扣完必须正好剩 x / y" 的算式自洽
    m = re.search(r'浅烘 (\d+) ml', text)
    pulp_ml = float(m.group(1)) if m else None
    m = re.search(r'浆扣 \*\*([\d.]+)\*\*、水扣 \*\*([\d.]+)\*\*，扣完必须正好剩 ([\d.]+) / ([\d.]+)', text)
    if m:
        taken_pulp, taken_water, left_pulp, left_water = [float(x) for x in m.groups()]
        near(u'F「扣浆后剩下」', left_pulp, pulp_ml - taken_pulp, 0.01)
        near(u'F「扣水后剩下」', left_water, 100.0 - taken_water, 0.01)
        exact(u'F「扣的水 = 推荐水量」', taken_water, got['f-single']['recommendedWater'])
    else:
        claim(u'F「扣完剩多少」', False, u'句子被改写')

    # 自检源码里的期望值必须与 F 一致（F 是抄的，代码是根）
    m = re.search(r'PriceOf\(18\.5f, ([\d.]+)f, q\) == (\d+)', src)
    if m:
        exact(u'BrewSelfTest「case math 的价」', float(m.group(2)), got['f-standard']['price'])
        near(u'BrewSelfTest「标准杯咖啡因 ml」', float(m.group(1)),
             CAF_PER_PULP * 18.5, 0.00002)
    else:
        claim(u'BrewSelfTest「case math」', False, u'源码里找不到 PriceOf(18.5f, …) 断言')


# ── A§6 的算式自洽 ────────────────────────────────────────────────────

def check_economy(text):
    m = re.search(r'\| \*\*一颗豆能出\*\* \| \*\*([\d.]+) 件\*\* \| ([\d.]+) / ([\d.]+) \|', text)
    if m:
        near(u'A§6「一颗豆能出几件」', float(m.group(1)), float(m.group(2)) / float(m.group(3)), 0.01)
    else:
        claim(u'A§6「一颗豆能出几件」', False, u'行被改写')
    m = re.search(r'\| 材料成本/件 \| ≈ (\d+) \| 豆 (\d+) ÷ ([\d.]+) \|', text)
    if m:
        near(u'A§6「材料成本/件」', float(m.group(1)), float(m.group(2)) / float(m.group(3)), 0.6)
    else:
        claim(u'A§6「材料成本/件」', False, u'行被改写')


def main():
    if not ensure_built():
        print(u'账本无法测量：tools/PriceTable 编译失败')
        return 2
    text_a = read(A)
    text_b = read(B)
    text_f = read(F)

    check_price_table(u'A§5', text_a, r'^##\s*5\.\s*品质公式与算例', 0)
    check_price_table(u'A§5.2', text_a, r'^###\s*5\.2', 1)
    check_concentration(text_b)
    check_spec_inline(text_b)
    check_f(text_f)
    check_economy(text_a)

    bad = 0
    for name, ok, detail in RESULT:
        if ok:
            if VERBOSE:
                print(u'[MATCH] %s' % name)
        else:
            bad += 1
            print(u'[MISMATCH] %s  文档/代码=%s' % (name, detail))
    print(u'\n合计 %d MATCH / %d MISMATCH（共 %d 条）' % (len(RESULT) - bad, bad, len(RESULT)))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
