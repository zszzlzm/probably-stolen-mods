# -*- coding: utf-8 -*-
"""从附录 C 生成 mod/Localization/{zh,en}.csv。

规则（对齐 ModLoader.LoadLocalization / ParseCsvValue）：
  * 每行 key,value；值一律加双引号，内部 `"` 写成 `""`
  * 键按字母序，diff 稳定
  * UTF-8 **不带 BOM**、LF 换行
  * `#` 开头是注释，可以写来源说明

    python scripts\\make_localization.py
"""
import io
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, 'APPENDIX_C_localization.md')
OUT_DIR = os.path.join(HERE, 'mod', 'Localization')

ROW = re.compile(r'^\|\s*`(cc\.[a-z0-9_.]+)`\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$')
GRIND_MARK = 'grind_1` … `_10'


def parse():
    """返回 {key: (zh, en)}。"""
    out = {}
    for line in io.open(SRC, encoding='utf-8').read().split('\n'):
        if GRIND_MARK in line:
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            zh = [x.strip() for x in cells[1].split(' / ')]
            en = [x.strip() for x in cells[2].split(' / ')]
            assert len(zh) == 10 and len(en) == 10, (zh, en)
            for i in range(10):
                out['cc.panel.grinder.grind_%d' % (i + 1)] = (zh[i], en[i])
            continue
        m = ROW.match(line)
        if not m:
            continue
        key, zh, en = m.group(1), m.group(2), m.group(3)
        if '…' in key:
            continue
        out[key] = (zh, en)
    return out


def esc(v):
    return '"%s"' % v.replace('"', '""')


def write_csv(path, pairs, header):
    lines = ['# %s' % header, '# 由 scripts/make_localization.py 从 APPENDIX_C_localization.md 生成，不要手改']
    for k, v in pairs:
        lines.append('%s,%s' % (k, esc(v)))
    io.open(path, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    return len(pairs)


def main():
    data = parse()
    keys = sorted(data)
    os.makedirs(OUT_DIR, exist_ok=True)
    nz = write_csv(os.path.join(OUT_DIR, 'zh.csv'), [(k, data[k][0]) for k in keys],
                   '玩家可见文案 · 中文')
    ne = write_csv(os.path.join(OUT_DIR, 'en.csv'), [(k, data[k][1]) for k in keys],
                   'Player-visible strings · English (fallback locale)')
    print('keys=%d  zh=%d  en=%d' % (len(keys), nz, ne))
    print('out:', OUT_DIR)


if __name__ == '__main__':
    main()
