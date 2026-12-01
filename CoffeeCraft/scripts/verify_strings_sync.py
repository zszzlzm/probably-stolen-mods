# -*- coding: utf-8 -*-
"""数字账：附录 C §3 的正文与 CSV、MANUAL_TEXT.md 与生成器（全 MATCH 才算通过）。

两条规矩同 `verify_prices.py`：

1. **不重造测量**：CSV 的读法直接 `import dump_manual_text.load_csv`（生成手册文案用的是
   同一个函数）；手动文案的「正确内容」由**生成器现在跑出来的输出**定义，不是这里抄一遍。
2. **读不到也算红**：C§3 的表格按列读（`键 | zh | en`），列名或表头变了就红。

    python scripts\\verify_strings_sync.py
"""
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, 'scripts'))

import dump_manual_text as gen  # noqa: E402  CSV 的读法与生成器保持一致

C = os.path.join(HERE, 'APPENDIX_C_localization.md')
MANUAL = os.path.join(HERE, 'MANUAL_TEXT.md')
CHECK = os.path.join(HERE, 'tmp', 'MANUAL_TEXT.check.md')

RESULT = []


def claim(name, ok, detail=''):
    RESULT.append((name, bool(ok), detail))


def read(path):
    return io.open(path, encoding='utf-8').read()


def split_row(line):
    """按未转义的竖线切单元格。"""
    return [c.replace('\\|', '|').strip()
            for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]


def c_section_rows(text):
    """返回 [(小节标题, [行])]，行是 (键, zh, en)；只认表头恰好是 键 | zh | en 的表。"""
    out, heading, take = [], '', False
    for line in text.splitlines():
        if re.match(r'^##\s*4\.', line):
            break
        if re.match(r'^###\s', line):
            heading, take = line.lstrip('# ').strip(), False
            continue
        if not line.startswith('|'):
            take = False
            continue
        cells = split_row(line)
        if [c.replace('`', '') for c in cells] == ['键', 'zh', 'en']:
            take = True
            out.append((heading, []))
            continue
        if not take or len(cells) != 3:
            continue
        if all(set(c) <= set('-: ') for c in cells):
            continue
        key = cells[0].strip('`')
        if not key:
            continue
        shorthand = re.match(r'^`([\w.]+?)_(\d+)`\s*…\s*`_(\d+)`$', cells[0].strip())
        if shorthand:
            # `x_1` … `_10` 这种压缩行：文案按 " / " 拆开对号入座
            base, first, last = shorthand.group(1), int(shorthand.group(2)), int(shorthand.group(3))
            zh_parts = [p.strip() for p in cells[1].split(' / ')]
            en_parts = [p.strip() for p in cells[2].split(' / ')]
            span = last - first + 1
            if len(zh_parts) == span and len(en_parts) == span:
                for offset in range(span):
                    out[-1][1].append((u'%s_%d' % (base, first + offset),
                                       zh_parts[offset], en_parts[offset]))
            else:
                out[-1][1].append((cells[0], cells[1], cells[2]))
            continue
        out[-1][1].append((key, cells[1], cells[2]))
    # 只留下真的有行的表
    return [(h, rows) for h, rows in out if rows]


def check_c(text, zh, en):
    rows = c_section_rows(text)
    if not rows:
        claim(u'C§3 里认到 键 | zh | en 的表', False, u'一张都没认到')
        return
    for heading, items in rows:
        bad = []
        for key, want_zh, want_en in items:
            for label, want, table in ((u'zh', want_zh, zh), (u'en', want_en, en)):
                got = table.get(key)
                if got is None:
                    bad.append(u'%s %s 不在 CSV 里' % (key, label))
                elif got != want:
                    bad.append(u'%s %s：文档「%s」≠ CSV「%s」' % (key, label, want, got))
        claim(u'C「%s」%d 行与 CSV 逐字一致' % (heading, len(items)), not bad,
              u'；'.join(bad[:3]))


def check_manual():
    if not os.path.exists(MANUAL):
        claim(u'MANUAL_TEXT.md 存在', False, u'文件不存在')
        return
    done = subprocess.run([sys.executable, os.path.join(HERE, 'scripts', 'dump_manual_text.py'), CHECK],
                          cwd=HERE, capture_output=True, text=True,
                          encoding='utf-8', errors='replace')
    if done.returncode != 0:
        claim(u'MANUAL_TEXT.md 与生成器输出一致', False, (done.stderr or '').strip()[-200:])
        return
    want = read(CHECK).split('\n')
    got = read(MANUAL).split('\n')
    if want == got:
        claim(u'MANUAL_TEXT.md 与生成器输出一致（%d 行）' % len(want), True)
        return
    diff = next((i for i, (a, b) in enumerate(zip(want, got)) if a != b),
                min(len(want), len(got)))
    detail = u'第 %d 行：文件「%s」/ 生成「%s」' % (
        diff + 1, got[diff] if diff < len(got) else u'<缺>',
        want[diff] if diff < len(want) else u'<缺>')
    claim(u'MANUAL_TEXT.md 与生成器输出一致', False, detail)


def main():
    text = read(C)
    zh = gen.load_csv(os.path.join(HERE, 'mod', 'Localization', 'zh.csv'))
    en = gen.load_csv(os.path.join(HERE, 'mod', 'Localization', 'en.csv'))
    check_c(text, zh, en)
    check_manual()

    bad = 0
    for name, ok, detail in RESULT:
        if not ok:
            bad += 1
            print(u'[MISMATCH] %s  %s' % (name, detail))
    print(u'\n合计 %d MATCH / %d MISMATCH（共 %d 条）' % (len(RESULT) - bad, bad, len(RESULT)))
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
