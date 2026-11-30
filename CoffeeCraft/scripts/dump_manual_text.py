# -*- coding: utf-8 -*-
"""把 9 页手册的文案导成一份审阅用文档（MANUAL_TEXT.md）。

数据全部现读：`mod/Books/cc_manual.json` 决定页序与坐标，`mod/Localization/*.csv`
决定文字。所以这份文件不会和实际游戏里显示的内容脱节——改完文案重跑一次即可。

    python scripts\\dump_manual_text.py

会顺带标出「可能超框」的行：按每个元素的高 `h` 估能放几行（22 设计单位/行），
再按 33 个汉字 / 60 个英文字符每行估容量（实测：254 宽的一行排得下 34 个汉字，
即 7.5 单位/全角；手册在屏幕上是整页 ×2 显示，所以看着像 15 px 的字）。
超了就是真机上可能压到下一行的。
"""
import io
import json
import os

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

LINE_PX = 22          # 一行大约占的高度（设计单位）
BOX_W = 254           # 正文元素的宽度
ZH_PX = 7.5           # 一个全角字的宽度（设计单位；屏幕上是 ×2，所以看着像 15 px）
ASCII_PX = 4.2        # 一个半角字符的宽度


def load_csv(path):
    out = {}
    for line in io.open(path, encoding='utf-8-sig'):
        line = line.rstrip('\n')
        if not line or line.startswith('#') or ',' not in line:
            continue
        key, value = line.split(',', 1)
        out[key] = value.strip().strip('"')
    return out


def capacity(h):
    # 这个高度大约能放几行
    return max(1, int(h // LINE_PX))


def width_of(text):
    # 按显示宽度估：全角 13 px，其余 7 px
    total = 0
    for ch in text:
        total += ZH_PX if ord(ch) > 0x2E7F else ASCII_PX
    return total


def main():
    book = json.load(io.open(BOOK, encoding='utf-8-sig'))
    zh = load_csv(ZH)
    en = load_csv(EN)

    lines = []
    lines.append(u'# 咖啡工艺手册 · 文案总览')
    lines.append(u'')
    total = sum(len(p['elements']) for p in book['pages'])
    lines.append(u'共 **%d 页**、**%d** 个文字元素。下表按页面在游戏里从上到下的顺序排列，'
                 u'`y` / `h` 是元素在书页设计坐标里的位置与高度。' % (len(book['pages']), total))
    lines.append(u'')
    lines.append(u'> 这份文件由 `scripts/dump_manual_text.py` 生成，读的是 `mod/Books/cc_manual.json`'
                 u' 与 `mod/Localization/zh.csv` / `en.csv`，不是手抄。改完文案重跑一次即可。')
    lines.append(u'')

    warnings = []

    for index, page in enumerate(book['pages'], start=1):
        name = page['name']
        title = PAGE_TITLES.get(name, name)
        lines.append(u'---')
        lines.append(u'')
        lines.append(u'## 第 %d 页 · %s' % (index, title))
        lines.append(u'')
        lines.append(u'| y | 高 | 中文宽 | 英文宽 | 键 | 中文 | 英文 |')
        lines.append(u'|---|---|---|---|---|---|---|')
        rows = sorted(page['elements'], key=lambda e: e['y'])
        for el in rows:
            key = el.get('loc', '')
            zh_text = zh.get(key, u'（缺）')
            en_text = en.get(key, u'（缺）')
            style = el.get('style', 'body')
            zh_w = width_of(zh_text)
            en_w = width_of(en_text)
            lines.append(u'| %d | %d | %d | %d | `%s` | %s | %s |'
                         % (el['y'], el.get('h', 30), zh_w, en_w, key,
                            zh_text.replace('|', '\\|'),
                            en_text.replace('|', '\\|')))

            cap = capacity(el.get('h', 30))
            room = cap * BOX_W
            for label, body in ((u'中文', zh_text), (u'英文', en_text)):
                need = width_of(body)
                if need > room:
                    warnings.append((index, key, u'%s 需 %d px / 这个高度只放得下 %d px（%d 行）'
                                     % (label, need, room, cap)))
        lines.append(u'')

    lines.append(u'---')
    lines.append(u'')
    if warnings:
        lines.append(u'## 可能超框的元素')
        lines.append(u'')
        lines.append(u'按全角 %.1f px / 半角 %.1f px、每行 %d px、行高 %d px 估算，下面这些可能排不下：'
                     % (ZH_PX, ASCII_PX, BOX_W, LINE_PX))
        lines.append(u'')
        for page_no, key, detail in warnings:
            lines.append(u'- 第 %d 页 `%s`：%s' % (page_no, key, detail))
    else:
        lines.append(u'## 排版检查')
        lines.append(u'')
        lines.append(u'按全角 %.1f px / 半角 %.1f px、每行 %d px、行高 %d px 估算，没有元素超出所在的高度。'
                     % (ZH_PX, ASCII_PX, BOX_W, LINE_PX))
    lines.append(u'')

    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(u'\n'.join(lines))
    print('wrote %s (%d lines, %d pages, %d elements, %d warnings)'
          % (OUT, len(lines), len(book['pages']), total, len(warnings)))


if __name__ == '__main__':
    main()
