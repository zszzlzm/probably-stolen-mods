# -*- coding: utf-8 -*-
"""生成 `mod/Books/cc_manual.json` 的 9 页（flow 自动排版版）。

**为什么从「算坐标」换成 flow**：原来自绘坐标要靠脚本估行数（字宽、行高、行数），估错就会压字；
而且每次改文案都得重算。`flow` 元素在引擎里就是一个 `VerticalLayoutGroup`
（`PaperUI.BuildFlow`：`childControlWidth/Height = true`），子元素 `w/h` 给 0、`autoHeight: true`
就由 TMP 自己撑高——压字和超框在这个结构下不可能发生。

这一版只决定三件事：页序、每页的标题、每页正文分成几段（段间距 `SPACING`）。
文案本身在 `mod/Localization/*.csv`，改文案不用动这个脚本；改页序/拆段才动。

坐标空间：`notebook_manual` 的设计尺寸 314 × 402（屏幕上整页 ×2）。正文框下沿停在
`PAPER_BOTTOM`，给 y≈346 起的页码框和翻页键让位。

chrome 的图标是自己画的（`scripts/make_manual_icons.py`）：原版 `paper_buttons_*` 靠
`PaperAssetCatalog` 查名字，本体运行时取不到，按钮会退化成蓝方块。

    python scripts\\layout_manual.py
"""
import io
import json
import math
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(HERE, 'mod', 'Books', 'cc_manual.json')
ZH = os.path.join(HERE, 'mod', 'Localization', 'zh.csv')
EN = os.path.join(HERE, 'mod', 'Localization', 'en.csv')

SPACING = 8         # 段间距（设计单位）
BODY_X, BODY_W = 30, 254

# 字号：原版 `PaperTextStyle` 的 body 只有 7.5，那是给「小纸条」用的；
# 原版手册（水培农业手册那种，走 MultiPageUIManager 的 prefab）正文明显更大。
# 这里用显式 `fontSize` 盖掉样式默认值，标题同步放大，保持层级。
BODY_SIZE = 11
TITLE_SIZE = 15
SERIF_TITLE_SIZE = 21
PAPER_BOTTOM = 344  # 正文框下沿；再往下是页码（374）与翻页键（380）
PAGE_SIZE = 15.5    # 页码字号；17.5 会让「第2/9页」顶到右边那颗翻页键

# 每页底部的插图（用模组自带的物品图标，`Textures/Items/<name>.png`）。
# 键是页名，值是 (sprite 键, 宽, 高)；居中摆在 ISSUE_Y 起。
ISSUE_Y = 286
ILLUSTRATIONS = {
    'cover': ('cc_book', 40, 60),
    'process_roast': ('cc_roaster', 42, 56),
    'process_grind': ('cc_grinder', 34, 51),
    'process_brew': ('cc_brewer', 42, 56),
}

TITLE_X, TITLE_W, TITLE_H, TITLE_Y = 26, 262, 26, 34
SERIF_TITLE_Y, SERIF_TITLE_H = 44, 34
LEAD = 14           # 标题与正文之间

MOD_ID = 'harness.coffee-craft'

# chrome：位置/尺寸照 PaperStarters.DefaultChrome(314×402, 2) 抄——也就是原版书的实际取值：
# close/zoom/flip_right 都是 14×15，flip_left 16×16，页码框 33×25 居中，翻页键在 112 / 188。
# 只有 sprite 是自己画的（键 = Textures/Paper/<文件名>，前面加模组 id），坐标一个不改。
CHROME = [
    {'type': 'button', 'action': 'close', 'id': 'close', 'x': 297, 'y': 2.5, 'w': 14, 'h': 15,
     'sprite': MOD_ID + ':cc_btn_close'},
    {'type': 'button', 'action': 'zoom', 'id': 'zoom', 'x': 273.5, 'y': 3.5, 'w': 14, 'h': 15,
     'sprite': MOD_ID + ':cc_btn_zoom'},
    {'type': 'button', 'action': 'flip_left', 'id': 'flip_left', 'x': 112, 'y': 380, 'w': 16, 'h': 16,
     'sprite': MOD_ID + ':cc_btn_left'},
    {'type': 'button', 'action': 'flip_right', 'id': 'flip_right', 'x': 188, 'y': 380.5, 'w': 14, 'h': 15,
     'sprite': MOD_ID + ':cc_btn_right'},
    {'type': 'text', 'action': 'page_indicator', 'id': 'page_indicator', 'style': 'page_number',
     'fontSize': PAGE_SIZE, 'align': 'center', 'valign': 'middle', 'wrap': False,
     'x': 140.5, 'y': 374, 'w': 33, 'h': 25},
]

# 9 页：封面 → 三台机器各一页 → 时间轴 → 一杯的价值 → 分级 → 区域 → 注意事项
PAGES = [
    ('cover', 'cc.manual.about.1', ['cc.manual.about.2', 'cc.manual.about.3']),
    ('process_roast', 'cc.manual.process.1',
     ['cc.manual.process.2', 'cc.manual.process.3', 'cc.manual.process.4']),
    ('process_grind', 'cc.manual.process.5',
     ['cc.manual.process.6', 'cc.manual.process.7']),
    ('process_brew', 'cc.manual.process.8',
     ['cc.manual.process.9a', 'cc.manual.process.9b', 'cc.manual.process.10']),
    ('roast', 'cc.manual.roast.1',
     ['cc.manual.roast.2', 'cc.manual.roast.3', 'cc.manual.roast.4',
      'cc.manual.roast.5', 'cc.manual.roast.6']),
    ('score', 'cc.manual.score.1',
     ['cc.manual.score.2', 'cc.manual.score.3', 'cc.manual.score.4']),
    ('grade', 'cc.manual.grade.1',
     ['cc.manual.grade.2', 'cc.manual.grade.3', 'cc.manual.grade.4', 'cc.manual.grade.5',
      'cc.manual.grade.6', 'cc.manual.grade.7', 'cc.manual.grade.8']),
    ('region', 'cc.manual.grade.9',
     ['cc.manual.grade.10', 'cc.manual.grade.11', 'cc.manual.grade.12', 'cc.manual.score.5']),
    ('notes', 'cc.manual.chain.1',
     ['cc.manual.chain.2', 'cc.manual.chain.3', 'cc.manual.chain.4']),
]


def load_csv(path):
    out = {}
    for line in io.open(path, encoding='utf-8-sig'):
        line = line.rstrip('\n')
        if not line or line.startswith('#') or ',' not in line:
            continue
        key, value = line.split(',', 1)
        out[key] = value.strip().strip('"')
    return out


def estimate_height(body_keys, zh, en, width=BODY_W, size=BODY_SIZE, spacing=SPACING):
    """粗估正文块高度，用来兜住「字号调大后压到页码」这一种翻车。

    全角按 1.02 em、半角按 0.55 em 估宽（保守），行高按 1.47 em（`PaperTextStyle` 的行距观感），
    每段取中英较长的那个来算——同一时刻只显示一种语言。
    """
    line_h = size * 1.47
    total = 0.0
    for key in body_keys:
        lines = 1
        for text in (zh.get(key, ''), en.get(key, '')):
            w = sum(size * 1.02 if ord(ch) > 0x2E7F else size * 0.55 for ch in text)
            lines = max(lines, int(math.ceil(w / width)))
        total += lines * line_h
    return total + spacing * max(0, len(body_keys) - 1)


def build_page(name, title_key, body_keys, cover):
    title_style = 'serif_title' if cover else 'title'
    title_y = SERIF_TITLE_Y if cover else TITLE_Y
    title_h = SERIF_TITLE_H if cover else TITLE_H

    title = {'type': 'text', 'id': name + '_title', 'loc': title_key, 'style': title_style,
             'x': TITLE_X, 'y': title_y, 'w': TITLE_W, 'h': title_h, 'wrap': False,
             'fontSize': SERIF_TITLE_SIZE if cover else TITLE_SIZE}
    if cover:
        title['align'] = 'center'

    flow_y = title_y + title_h + LEAD
    flow = {'type': 'flow', 'id': name + '_flow', 'x': BODY_X, 'y': flow_y,
            'w': BODY_W, 'h': PAPER_BOTTOM - flow_y, 'spacing': SPACING}

    # 标题下那道细线：原版书和工坊里那本都有一根，缺了就显得空
    rule_y = flow_y - 12
    elements = [title,
                {'type': 'line', 'id': name + '_rule',
                 'x': BODY_X, 'y': rule_y, 'x2': BODY_X + BODY_W, 'y2': rule_y,
                 'thickness': 1.0, 'color': '#3a332e', 'arrow': 'none'},
                flow]
    for i, key in enumerate(body_keys, start=1):
        elements.append({
            'type': 'text', 'id': '%s_p%d' % (name, i), 'flow': flow['id'],
            'loc': key, 'style': 'body', 'fontSize': BODY_SIZE,
            'autoHeight': True, 'w': 0, 'h': 0, 'wrap': True,
        })
    if name in ILLUSTRATIONS:
        sprite, w, h = ILLUSTRATIONS[name]
        elements.append({'type': 'image', 'id': name + '_art', 'sprite': sprite,
                         'x': round(157 - w / 2.0, 1), 'y': ISSUE_Y, 'w': w, 'h': h, 'fit': 'fit'})
    return {'name': name, 'elements': elements}


def main():
    book = json.load(io.open(BOOK, encoding='utf-8-sig'))
    pages = [build_page(name, title_key, body_keys, name == 'cover')
             for name, title_key, body_keys in PAGES]
    book['pages'] = pages
    book['chrome'] = CHROME
    io.open(BOOK, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(book, ensure_ascii=False, indent=1) + '\n')

    zh, en = load_csv(ZH), load_csv(EN)
    print('pages=%d elements=%d' % (len(pages), sum(len(p['elements']) for p in pages)))
    over = []
    for name, _, body_keys in PAGES:
        start = 92 if name == 'cover' else 74
        room = PAPER_BOTTOM - start
        need = estimate_height(body_keys, zh, en)
        flag = ''
        if need > room:
            over.append(name)
            flag = '  <-- 超出 %d' % (need - room)
        print('  %-13s title + %d 段   高约 %3d / %d%s'
              % (name, len(body_keys), need, room, flag))
    if over:
        print('WARNING: 以下页按估算会压到页码区：%s' % ', '.join(over))


if __name__ == '__main__':
    main()
