# -*- coding: utf-8 -*-
"""文档守卫：渐进式披露的机器执行部分。

六条规则：
  R1 数值只出现在权威文件（A / D）——别处只能写符号或指针
  R2 代码行号（`Foo.cs:123`）只允许 A / D / E
  R3 每个 `X§N` / `K-N` 必须真的存在
  R4 每份文档有 banner，且层级/代号与登记一致
  R5 每份文档只有一个 H1
  R6 文档头部声明的数字账（`<!-- 数字账: scripts/xxx.py -->`）必须真的跑过、退出码 0

默认 WARN 也算失败；加 --lenient 只看 ERROR（清债时用）。
R6 会调 dotnet 编译 tools/PriceTable，第一次约 20 s；加 --no-ledger 跳过。

    python scripts\\check_docs.py [--lenient] [--no-ledger]
"""
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(HERE, 'tmp', 'docs_report.txt')

# (层, 代号, 文件名)
DOCS = [
    ('L0', 'L0', 'README.md'),
    ('L1', 'P', 'PLAN.md'),
    ('L2', 'R', 'docs/implemented/SPEC_roaster.md'),
    ('L2', 'G', 'docs/implemented/SPEC_grinder.md'),
    ('L2', 'B', 'docs/implemented/SPEC_brewer.md'),
    ('L2', 'PI', 'docs/implemented/PLAN_implemented.md'),
    ('L2', 'S', 'SPRITE_PIPELINE.md'),
    ('L3', 'A', 'APPENDIX_A_balance.md'),
    ('L3', 'C', 'APPENDIX_C_localization.md'),
    ('L3', 'D', 'APPENDIX_D_art_audio.md'),
    ('L3', 'F', 'APPENDIX_F_testing.md'),
    ('L3', 'K', 'DECISIONS.md'),
]

# 还没写的附录：登记了但文件可以不存在
PENDING = {'E': 'APPENDIX_E_tech.md', 'K': 'DECISIONS.md', 'F': 'APPENDIX_F_testing.md'}

CODE2FILE = {code: name for _, code, name in DOCS}

BANNER = re.compile(r'<!--\s*doc:\s*level=(L\d)\s+code=(\w+)\s+authority="([^"]*)"\s*-->')
HEADING = re.compile(r'^#{2,3}\s+(\d+(?:\.\d+)*)\.?\s')
H1 = re.compile(r'^#\s')

# R1：数值 -> 唯一权威代号
NUM_RULES = [
    ('2.50', 'A', r'(?<![\d.])2\.50(?![\d])'),
    ('40 秒', 'A', r'(?<![\d.])40\s*(?:s\b|秒)'),
    ('18.5 ml', 'A', r'(?<![\d.\-−])18\.5\s*ml'),
    ('1.62', 'A', r'(?<![\d.])1\.62(?![\d])'),
    ('8.00 ml', 'A', r'(?<![\d.])8\.00\s*ml'),
    ('55.00', 'A', r'(?<![\d.])55\.00(?![\d])'),
    ('8.20', 'A', r'(?<![\d.])8\.20(?![\d])'),
    ('22', 'A', r'(?<![\d.])22(?![\d.])'),
    ('198', 'A', r'(?<![\d.])198(?![\d.])'),
    ('45 %', 'A', r'(?<![\d.\u2013\-])45\s*%'),
    ('1200', 'A', r'(?<![\d.])1200(?![\d.])'),
    ('900', 'A', r'(?<![\d.])900(?![\d.])'),
    ('1.40', 'A', r'(?<![\d.])1\.40(?![\d.])'),
    ('16 px', 'D', r'(?<![\d.])16\s*px'),
    ('hex 色值', 'AD', r'#[0-9A-Fa-f]{6}(?![0-9A-Fa-f])'),
]
NUM_RULES = [(label, owner, re.compile(pat)) for label, owner, pat in NUM_RULES]

CODEFILE_RE = re.compile(r'[\w.]+\.cs:\d+')
SREF_RE = re.compile(r'([A-Z]{1,2})§(\d+(?:\.\d+)*)')
BARE_SREF_RE = re.compile(r'(?<![A-Z–\-/])§(\d+(?:\.\d+)*)')
KREF_RE = re.compile(r'\bK-(\d+)\b')
# 允许「照抄一段算例」的区块：<!-- example-of: A§4 -->
EXAMPLE_RE = re.compile(r'<!--\s*example-of:\s*([A-Z])§(\d+(?:\.\d+)*)\s*-->')
HEAD_ANY = re.compile(r'^#{2,3}\s')

LINE_CITE_OK = {'A', 'D', 'E'}


class Doc(object):
    def __init__(self, level, code, name, text):
        self.level, self.code, self.name, self.text = level, code, name, text
        self.lines = text.split('\n')
        self.sections = set()
        self.kids = set()
        for line in self.lines:
            m = HEADING.match(line)
            if m:
                self.sections.add(m.group(1))
            m = re.match(r'\|\s*(K-\d+)\s*\|', line)
            if m:
                self.kids.add(m.group(1))


def load_all(errors):
    docs = {}
    for level, code, name in DOCS:
        p = os.path.join(HERE, name)
        if not os.path.exists(p):
            errors.append((name, 0, 'R4', '登记的文档不存在'))
            continue
        docs[code] = Doc(level, code, name, io.open(p, encoding='utf-8').read())
    return docs


def in_fence_flags(lines):
    """标出每一行是否在 ``` 代码块里（R1 跳过代码块，那里是命令/样例）。"""
    flags = []
    fence = False
    for line in lines:
        if line.lstrip().startswith('```'):
            flags.append(True)
            fence = not fence
            continue
        flags.append(fence)
    return flags


def example_spans(d, docs, errors):
    """返回 [(from_line, to_line)]：标了 example-of 的行区间（R1 放行）。"""
    spans = []
    lines = d.lines
    for i, line in enumerate(lines):
        m = EXAMPLE_RE.search(line)
        if not m:
            continue
        code, sec = m.group(1), m.group(2)
        if code not in docs or sec not in docs[code].sections:
            errors.append((d.name, i + 1, 'R3', 'example-of 指向不存在的 %s§%s' % (code, sec)))
        end = len(lines)
        for j in range(i + 1, len(lines)):
            if HEAD_ANY.match(lines[j]):
                end = j
                break
        spans.append((i + 1, end))
    return spans


def check(docs, allow_pending):
    errors, warns = [], []
    for code, d in docs.items():
        fence = in_fence_flags(d.lines)
        spans = example_spans(d, docs, errors)
        # R4 banner
        first = d.lines[0] if d.lines else ''
        m = BANNER.match(first)
        if not m:
            errors.append((d.name, 1, 'R4', '第 1 行没有 <!-- doc: level=.. code=.. authority=".." -->'))
        elif m.group(1) != d.level or m.group(2) != d.code:
            errors.append((d.name, 1, 'R4', 'banner 写的是 %s/%s，登记是 %s/%s'
                           % (m.group(1), m.group(2), d.level, d.code)))
        # R5 H1
        h1 = [i + 1 for i, line in enumerate(d.lines) if H1.match(line)]
        if len(h1) != 1:
            errors.append((d.name, h1[0] if h1 else 1, 'R5', 'H1 有 %d 个' % len(h1)))

        for i, line in enumerate(d.lines, 1):
            if fence[i - 1]:
                continue
            # K 是历史台账：数字是当时的记录，现值以 A 为准，不做 R1 检查
            skip_r1 = d.code == 'K' or any(a <= i <= b for a, b in spans)
            # R1
            if not skip_r1:
                for label, owner, pat in NUM_RULES:
                    if d.code in owner:
                        continue
                    if pat.search(line):
                        warns.append((d.name, i, 'R1', '「%s」是 %s 的权威内容，这里只该写符号或指针'
                                      % (label, ' / '.join(owner))))
            # R2
            if d.code not in LINE_CITE_OK:
                for m2 in CODEFILE_RE.finditer(line):
                    warns.append((d.name, i, 'R2', '行号引用 %s 只允许在 A / D / E' % m2.group(0)))
            # R3
            for m2 in SREF_RE.finditer(line):
                target, sec = m2.group(1), m2.group(2)
                if target in docs:
                    if sec not in docs[target].sections:
                        errors.append((d.name, i, 'R3', '%s§%s 不存在' % (target, sec)))
                elif target not in allow_pending:
                    errors.append((d.name, i, 'R3', '引用了未登记的代号 %s' % target))
            for m2 in BARE_SREF_RE.finditer(line):
                sec = m2.group(1)
                if sec not in d.sections:
                    errors.append((d.name, i, 'R3', '本文档没有 §%s' % sec))
            if 'K' in docs:
                for m2 in KREF_RE.finditer(line):
                    kid = 'K-%02d' % int(m2.group(1))
                    if kid not in docs['K'].kids:
                        errors.append((d.name, i, 'R3', '%s 不在决策台账里' % kid))
    return errors, warns


# R6：文档声明的数字账必须真跑（同一份账本只跑一次）

LEDGER = re.compile(r'<!--\s*数字账:\s*([^\s>]+\.py)\s*-->')


def run_ledger(path):
    """跑一遍账本；返回 (ok, 卡在哪一条)。"""
    try:
        done = subprocess.run([sys.executable, path], cwd=HERE, capture_output=True,
                              text=True, encoding='utf-8', errors='replace', timeout=600)
    except subprocess.TimeoutExpired:
        return False, '超时（600 s）'
    if done.returncode == 0:
        return True, ''
    bad = [line.strip() for line in (done.stdout or '').splitlines()
           if line.startswith('[MISMATCH]')]
    if bad:
        return False, bad[0]
    tail = (done.stderr or done.stdout or '').strip().splitlines()
    return False, (tail[-1] if tail else '退出码 %d' % done.returncode)


def check_ledgers(docs):
    """每份账本只跑一次、只报一条（声明它的文档可以有多个）。"""
    errors = []
    first = {}
    for _, d in docs.items():
        for i, line in enumerate(d.lines, 1):
            m = LEDGER.search(line)
            if not m:
                continue
            rel = m.group(1).replace('\\', '/')
            first.setdefault(rel, (d.name, i))
    for rel, (name, line) in first.items():
        path = os.path.normpath(os.path.join(HERE, rel))
        if not os.path.exists(path):
            errors.append((name, line, 'R6', '数字账不存在：%s' % rel))
            continue
        ok, detail = run_ledger(path)
        if not ok:
            errors.append((name, line, 'R6', '数字账没通过（%s）：%s' % (rel, detail)))
    return errors


def main():
    strict = '--lenient' not in sys.argv
    errors = []
    docs = load_all(errors)
    allow_pending = set(PENDING.keys())
    errors2, warns = check(docs, allow_pending)
    errors += errors2
    if '--no-ledger' not in sys.argv:
        errors += check_ledgers(docs)

    report = []
    for tag, items in (('ERROR', errors), ('WARN', warns)):
        for name, line, rule, msg in items:
            report.append('%s %s:%d %s %s\n' % (tag, name, line, rule, msg))
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    io.open(REPORT, 'w', encoding='utf-8').write(''.join(report))

    by_rule = {}
    for _, _, rule, _ in errors:
        by_rule['E' + rule] = by_rule.get('E' + rule, 0) + 1
    for _, _, rule, _ in warns:
        by_rule['W' + rule] = by_rule.get('W' + rule, 0) + 1
    print('docs=%d errors=%d warns=%d  %s' % (
        len(docs), len(errors), len(warns),
        ' '.join('%s:%d' % kv for kv in sorted(by_rule.items()))))
    print('report: %s' % REPORT)
    if errors or (strict and warns):
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
