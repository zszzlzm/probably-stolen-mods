# -*- coding: utf-8 -*-
"""生成 `mod/Books/cc_manual.json` 的 9 页。

正文用 **flow** 自动排版（`PaperUI.BuildFlow` 就是 VerticalLayoutGroup，子元素 `w=0 h=0 autoHeight`
由 TMP 自己撑高），所以这里只决定四件事：页序、每页标题、正文分几段、插图多大放哪。

版式（2026-11-30 玩家定）：**标题 → 手绘横线 → 插图 → 正文**。插图在上、文字在下，
所以有图的页正文框从 y≈184 起，没图的页从 y≈76 起。

坐标空间：纸底 `cc_manual_page` 是 314 × 402（1:1 进屏幕），正文框下沿停在 `PAPER_BOTTOM`，
给 y≈374 起的页码与 380 的翻页键让位。文案在 `mod/Localization/*.csv`，改文案不用动这个脚本。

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

MOD_ID = 'harness.coffee-craft'
BACKGROUND = MOD_ID + ':cc_manual_page'

SPACING = 8         # 段间距（设计单位）
BODY_X, BODY_W = 30, 254

# 字号：原版 `PaperTextStyle.body` 只有 7.5，那是便条/小抄的体例；原版手册（走 prefab 的那种）
# 正文明显更大。这里用元素级 `fontSize` 盖掉样式默认值，标题同步放大保持层级。
BODY_SIZE = 11
TITLE_SIZE = 15
SERIF_TITLE_SIZE = 21
PAGE_SIZE = 15.5    # 页码；17.5 会顶到右边那颗翻页键

PAPER_BOTTOM = 344
TITLE_X, TITLE_W, TITLE_H, TITLE_Y = 26, 262, 26, 34
SERIF_TITLE_Y, SERIF_TITLE_H = 44, 34
RULE_GAP = 4        # 标题底 → 横线
ART_GAP = 8         # 横线 → 插图、插图 → 正文
RULE_H = 4

# 插图：页名 → (sprite 键, 宽)。用**物品图标那套像素图**（玩家 2026-11-30：「像素图标那版还行」），
# 高度统一 96、宽度按各自长宽比。像素图按整数倍放大才不糊：烘焙机/咖啡机 48→72 是 1.5×，
# 研磨机/书本 32→64 是 2×；`Textures/Items` 用 Point 过滤，倍率不整会出现 1/2 px 相间的条纹。
ART_H = 96
ART = {
    'cover': ('cc_book', 64),
    'process_roast': ('cc_roaster', 72),
    'process_grind': ('cc_grinder', 64),
    'process_brew': ('cc_brewer', 72),
}

# chrome：坐标照 `DefaultChrome(314×402, 2)`，sprite 用交付的 14×15 那套。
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

STAMP = {'type': 'image', 'id': 'cover_stamp', 'sprite': MOD_ID + ':cc_manual_stamp',
         'x': 236, 'y': 88, 'w': 64, 'h': 64, 'fit': 'fit'}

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


def geometry(name):
    """返回 (标题 y, 标题 h, 横线 y, 正文框 y)。"""
    cover = name == 'cover'
    ty = SERIF_TITLE_Y if cover else TITLE_Y
    th = SERIF_TITLE_H if cover else TITLE_H
    rule_y = ty + th + RULE_GAP
    if name in ART:
        flow_y = rule_y + RULE_H + ART_GAP + ART_H + ART_GAP
    else:
        flow_y = rule_y + RULE_H + ART_GAP
    return ty, th, rule_y, flow_y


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
    """粗估正文块高度，用来兜住「字号或插图改完压到页码」这一种翻车。

    全角按 1.02 em、半角按 0.55 em 估宽（保守），行高按 1.47 em，每段取中英较长的那一个。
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


def build_page(name, title_key, body_keys):
    cover = name == 'cover'
    title_y, title_h, rule_y, flow_y = geometry(name)

    title = {'type': 'text', 'id': name + '_title', 'loc': title_key,
             'style': 'serif_title' if cover else 'title',
             'x': TITLE_X, 'y': title_y, 'w': TITLE_W, 'h': title_h, 'wrap': False,
             'fontSize': SERIF_TITLE_SIZE if cover else TITLE_SIZE}
    if cover:
        title['align'] = 'center'

    elements = [title,
                {'type': 'image', 'id': name + '_rule', 'sprite': MOD_ID + ':cc_manual_rule',
                 'x': BODY_X, 'y': rule_y, 'w': BODY_W, 'h': RULE_H, 'fit': 'stretch'}]

    if name in ART:
        sprite, w = ART[name]
        elements.append({'type': 'image', 'id': name + '_art', 'sprite': MOD_ID + ':' + sprite,
                         'x': round(157 - w / 2.0, 1), 'y': rule_y + RULE_H + ART_GAP,
                         'w': w, 'h': ART_H, 'fit': 'fit'})
    if cover:
        elements.append(dict(STAMP))

    flow = {'type': 'flow', 'id': name + '_flow', 'x': BODY_X, 'y': flow_y,
            'w': BODY_W, 'h': PAPER_BOTTOM - flow_y, 'spacing': SPACING}
    elements.append(flow)
    for i, key in enumerate(body_keys, start=1):
        elements.append({
            'type': 'text', 'id': '%s_p%d' % (name, i), 'flow': flow['id'],
            'loc': key, 'style': 'body', 'fontSize': BODY_SIZE,
            'autoHeight': True, 'w': 0, 'h': 0, 'wrap': True,
        })
    return {'name': name, 'elements': elements}


def main():
    book = json.load(io.open(BOOK, encoding='utf-8-sig'))
    pages = [build_page(name, title_key, body_keys) for name, title_key, body_keys in PAGES]
    book['pages'] = pages
    book['chrome'] = CHROME
    book['background'] = BACKGROUND
    io.open(BOOK, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(book, ensure_ascii=False, indent=1) + '\n')

    zh, en = load_csv(ZH), load_csv(EN)
    print('pages=%d elements=%d  background=%s'
          % (len(pages), sum(len(p['elements']) for p in pages), book['background']))
    over = []
    for name, _, body_keys in PAGES:
        _, _, _, flow_y = geometry(name)
        room = PAPER_BOTTOM - flow_y
        need = estimate_height(body_keys, zh, en)
        flag = ''
        if need > room:
            over.append(name)
            flag = '  <-- 超出 %d' % (need - room)
        print('  %-13s %s 起 y=%3d  正文约 %3d / %d%s'
              % (name, '插图' if name in ART else '纯文字', flow_y, need, room, flag))
    if over:
        print('WARNING: 以下页按估算会压到页码区：%s' % ', '.join(over))


if __name__ == '__main__':
    main()
