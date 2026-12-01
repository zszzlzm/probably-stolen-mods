# -*- coding: utf-8 -*-
"""文案守卫：检查 mod/Localization/{zh,en}.csv 与附录 C 的一致性。

检查项：
  R1 两个文件的键集合相同，且没有重复键
  R2 值非空（含纯空白）
  R3 占位符（{0} / {0:0.00}）在 zh 与 en 里数量、序号、格式一致
  R4 附录 C 里提到的键，CSV 里都有；反之亦然（防止改了一边忘另一边）
  R5 长度：按钮 ≤ 12 字、状态/悬停 ≤ 34 字、其余 ≤ 90 字（中文按字符数，英文按字符数）

    python scripts\\check_strings.py
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOC = os.path.join(HERE, 'mod', 'Localization')
C = os.path.join(HERE, 'APPENDIX_C_localization.md')

LINE = re.compile(r'^([^,#][^,]*),"(.*)"$')
PLACE = re.compile(r'\{(\d+)(?::([^}]*))?\}')
C_KEY = re.compile(r'`(cc\.[a-z0-9_.]+)`')
GRIND_MARK = 'grind_1` … `_10'

BTN_SUFFIX = ('_btn', '.start', '.stop', '.brew', '.grind', '.continuous', '.one', '.all', '.transfer')

# 键名撞上按钮后缀、但其实是**面板读数**的那几条：它们按「其余」的 90/180 算。
# `cc.panel.brewer.grind` 是「浅烘咖啡浆 · 研磨 3」这种状态行，不是按钮文字。
BTN_EXEMPT = ('cc.panel.brewer.grind',
              )

# 已经删掉、但版本记录里还会被提到的键（R4 不算它们）。
RETIRED_KEYS = ('cc.manual.process.9',   # v12 拆成 9a / 9b
                )


def brief(items, limit=40):
    """错误信息里列清单：**先报总数**再列内容，超过 limit 才截断。

    2026-12-01：原来 R4 写的是 `miss[:8]`，看着像「缺 8 个」，实际缺 24 个——
    整版的守卫都用同一个切片骗人。凡是「数量本身就是问题」的报文，一律走这里。
    """
    if len(items) <= limit:
        return '共 %d 条：%s' % (len(items), items)
    return '共 %d 条（先列 %d）：%s … 还有 %d 条' % (
        len(items), limit, items[:limit], len(items) - limit)


def limits_for(key):
    """按词条类型给长度上限（中文字符数, 英文字符数），数值取自附录 C §4.1。"""
    if key.endswith(BTN_SUFFIX) and key not in BTN_EXEMPT:
        return 6, 12
    if key.startswith('cc.status.'):
        return 28, 56
    if key.startswith('cc.tooltip.'):
        return 20, 40
    return 90, 180


def load(name):
    p = os.path.join(LOC, name)
    data, dup = {}, []
    for line in io.open(p, encoding='utf-8').read().split('\n'):
        if not line.strip() or line.startswith('#'):
            continue
        m = LINE.match(line)
        if not m:
            dup.append(('格式', line[:60]))
            continue
        k, v = m.group(1).strip(), m.group(2).replace('""', '"')
        if k in data:
            dup.append(('重复键', k))
        data[k] = v
    return data, dup


def main():
    errs, warns = [], []
    zh, zdup = load('zh.csv')
    en, edup = load('en.csv')
    for kind, k in zdup + edup:
        errs.append('R1 %s: %s' % (kind, k))

    if set(zh) != set(en):
        only_zh = sorted(set(zh) - set(en))
        only_en = sorted(set(en) - set(zh))
        # R1 同理：给总数，别只给前 5 个
        errs.append('R1 键集合不同：只有 zh %s；只有 en %s'
                    % (brief(only_zh, 5), brief(only_en, 5)))

    for k in sorted(set(zh) & set(en)):
        a, b = zh[k], en[k]
        if not a.strip() or not b.strip():
            errs.append('R2 %s: 有空值' % k)
        pa = sorted(PLACE.findall(a))
        pb = sorted(PLACE.findall(b))
        if pa != pb:
            errs.append('R3 %s: 占位符不一致 zh=%s en=%s' % (k, pa, pb))
        lim_zh, lim_en = limits_for(k)
        if len(a) > lim_zh:
            warns.append('R5 %s: 中文 %d 字 > %d（%s）' % (k, len(a), lim_zh, a[:20]))
        if len(b) > lim_en:
            warns.append('R5 %s: 英文 %d 字符 > %d' % (k, len(b), lim_en))

    # 与附录 C 对齐
    text = io.open(C, encoding='utf-8').read()
    ckeys = set(C_KEY.findall(text))
    if GRIND_MARK in text:
        ckeys.discard('cc.panel.grinder.grind_1')
        ckeys.update('cc.panel.grinder.grind_%d' % i for i in range(1, 11))
    # 附录 C 的「版本记录」里会**提到已删除的旧键**（否则读文档的人不知道它去哪了），
    # 那不是「C 里定义了但 CSV 忘了」，别算成 R4。
    ckeys -= set(RETIRED_KEYS)
    miss_in_csv = sorted(ckeys - set(zh))
    miss_in_c = sorted(set(zh) - ckeys)
    # 2026-12-01 修：原来只打前 8 条（`[:8]`），看着像「缺 8 个」，实际缺 24 个——被切片骗了整整几版。
    if miss_in_csv:
        errs.append('R4 C 里有、CSV 里没有：' + brief(miss_in_csv))
    if miss_in_c:
        errs.append('R4 CSV 里有、C 里没有：' + brief(miss_in_c))

    # R7 附录 C 的条数表必须与 CSV 实际分布一致。
    # 2026-12-01：那张表原来是手写的，行加起来 198、实际 214，差 16 条没人发现——
    # 现在由 scripts/count_strings.py 生成，这里每次比对。
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import count_strings
        block = count_strings.read_block(text)
        if block is None:
            warns.append('R7 附录 C 里没有条数表标记（%s … %s），跳过比对'
                         % (count_strings.BEGIN, count_strings.END))
        else:
            want = count_strings.render(sorted(zh))
            if count_strings.norm(block) != count_strings.norm(want):
                errs.append('R7 附录 C 的条数表与 CSV 不一致'
                            '（跑 `python scripts/count_strings.py --write`）')
            else:
                print('R7 条数表一致（%d 条）' % len(zh))
    except Exception as exc:
        errs.append('R7 条数表比对失败：%s: %s' % (exc.__class__.__name__, exc))

    # R6 手册 JSON：每个 loc 都必须在 CSV 里，样式与结构合法
    styles = {'header', 'title', 'section', 'body', 'caption', 'label', 'serif_title',
              'handwritten', 'page_number', 'stamp', 'button', 'meta_header', 'meta_body',
              'meta_warning'}
    books = os.path.join(HERE, 'mod', 'Books')
    book_count = 0
    if os.path.isdir(books):
        for name in sorted(os.listdir(books)):
            if not name.endswith('.json'):
                continue
            book_count += 1
            p = os.path.join(books, name)
            try:
                data = json.load(io.open(p, encoding='utf-8'))
            except Exception as exc:
                errs.append('R6 %s: JSON 解析失败 —— %s' % (name, exc))
                continue
            locs = []
            for page in data.get('pages', []):
                if not page.get('elements'):
                    warns.append('R6 %s: 页 %s 没有元素' % (name, page.get('name')))
                for e in page.get('elements', []):
                    if e.get('loc'):
                        locs.append(e['loc'])
                    if e.get('style') and e['style'] not in styles:
                        errs.append('R6 %s: 未知样式 %s' % (name, e['style']))
            item = data.get('item') or {}
            for field in ('nameLoc', 'descriptionLoc'):
                if item.get(field):
                    locs.append(item[field])
            for loc in locs:
                if loc not in zh:
                    errs.append('R6 %s: loc 不在 CSV 里 —— %s' % (name, loc))
            print('book %-18s pages=%d locs=%d' % (name, len(data.get('pages', [])), len(locs)))

    print('zh=%d en=%d  C 键=%d  book=%d  errors=%d warns=%d'
          % (len(zh), len(en), len(ckeys), book_count, len(errs), len(warns)))
    for e in errs:
        print('ERROR', e)
    for w in warns[:20]:
        print('WARN ', w)
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
