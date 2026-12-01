# -*- coding: utf-8 -*-
"""把 9 页手册的文案导成一份审阅用文档（MANUAL_TEXT.md）。

数据全部现读：`mod/Books/cc_manual.json` 决定页序与坐标，`mod/Localization/*.csv`
决定文字。所以这份文件不会和实际游戏里显示的内容脱节——改完文案重跑一次即可。

    python scripts\\dump_manual_text.py [输出路径]

正文是 `flow` 自动排版的（引擎里的 VerticalLayoutGroup），所以这里不再估行数、不再报「超框」——
段高由 TMP 自己撑，只有段落数量与页序值得核对。
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(HERE, 'mod', 'Books', 'cc_manual.json')
ZH = os.path.join(HERE, 'mod', 'Localization', 'zh.csv')
EN = os.path.join(HERE, 'mod', 'Localization', 'en.csv')
OUT = os.path.join(HERE, 'MANUAL_TEXT.md')

PAGE_TITLES = {
    'cover': u'封面',
    'process_roast': u'操作流程：烘焙',
    'process_grind': u'操作流程：研磨',
    'process_brew': u'操作流程：萃取',
    'roast': u'烘焙时间轴',
    'score': u'一杯的价值',
    'grade': u'成品分级',
    'region': u'区域',
    'notes': u'注意事项',
}

def load_csv(path):
    out = {}
    for line in io.open(path, encoding='utf-8-sig'):
        line = line.rstrip('\n')
        if not line or line.startswith('#') or ',' not in line:
            continue
        key, value = line.split(',', 1)
        out[key] = value.strip().strip('"')
    return out


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT
    book = json.load(io.open(BOOK, encoding='utf-8-sig'))
    zh = load_csv(ZH)
    en = load_csv(EN)

    lines = []
    lines.append(u'# 咖啡工艺手册 · 文案总览')
    lines.append(u'')
    total = sum(1 for p in book['pages'] for e in p['elements'] if e.get('loc'))
    lines.append(u'共 **%d 页**、**%d** 条文案。正文由 `flow` 自动排版，下表按页面段落顺序排列。'
                 % (len(book['pages']), total))
    lines.append(u'')
    lines.append(u'> 这份文件由 `scripts/dump_manual_text.py` 生成，读的是 `mod/Books/cc_manual.json`'
                 u' 与 `mod/Localization/zh.csv` / `en.csv`，不是手抄。改完文案重跑一次即可。')
    lines.append(u'')

    for index, page in enumerate(book['pages'], start=1):
        name = page['name']
        title = PAGE_TITLES.get(name, name)
        lines.append(u'---')
        lines.append(u'')
        lines.append(u'## 第 %d 页 · %s' % (index, title))
        lines.append(u'')
        lines.append(u'| 样式 | 键 | 中文 | 英文 |')
        lines.append(u'|---|---|---|---|')
        for el in page['elements']:
            key = el.get('loc')
            if not key:
                continue
            zh_text = zh.get(key, u'（缺）')
            en_text = en.get(key, u'（缺）')
            lines.append(u'| %s | `%s` | %s | %s |'
                         % (el.get('style', 'body'), key,
                            zh_text.replace('|', '\\|'),
                            en_text.replace('|', '\\|')))
        lines.append(u'')

    lines.append(u'---')
    lines.append(u'')
    lines.append(u'## 排版')
    lines.append(u'')
    lines.append(u'正文全部挂在 `flow` 下（`autoHeight`），段高由字体自己撑；'
                 u'`scripts/layout_manual.py` 只决定页序、标题与分几段。'
                 u'所以这份文档不需要「超框」检查——真要挤，指的是页数与段数安排。')
    lines.append(u'')

    io.open(out, 'w', encoding='utf-8', newline='\n').write(u'\n'.join(lines))
    print('wrote %s (%d lines, %d pages, %d strings)'
          % (out, len(lines), len(book['pages']), total))


if __name__ == '__main__':
    main()
