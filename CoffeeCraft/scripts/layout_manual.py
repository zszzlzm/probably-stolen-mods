# -*- coding: utf-8 -*-
"""按文案实际宽度重排 `mod/Books/cc_manual.json` 的 9 页。

为什么要它：手册的每个文字元素是**固定高**的 TMP 框（`PaperUI` 里
`overflowMode = TextOverflowModes.Overflow`、`enableAutoSizing = false`），文字比框高就会往下压到
下一段。文案一改（尤其英文比中文长一倍），旧坐标就靠不住了。

算法：
  * 每个元素的行数 = max(中文行数, 英文行数)，按 254 宽、全角 13 px / 半角 7 px、行高 22 px 估；
  * `h = 行数 × 22`（`title` 固定 26、`serif_title` 固定 34）；
  * 同页元素自上而下排，段间距 `GAP`，首页标题下留 `LEAD`。

坐标空间：`notebook_manual` 的设计尺寸是 **314 × 402**（`PaperStarters.DefaultChrome`），
纸面可写到 y ≈ 370，所以每页都还留了一百多单位的余量——**不需要为了放不下而拆页**。

    python scripts\\layout_manual.py
"""
import io
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(HERE, 'mod', 'Books', 'cc_manual.json')
ZH = os.path.join(HERE, 'mod', 'Localization', 'zh.csv')
EN = os.path.join(HERE, 'mod', 'Localization', 'en.csv')

LINE = 22        # 行高（原版 body = Noto Serif 7.5，实测行距约 20–22 设计单位）
GAP = 6          # 段间距
LEAD = 14        # 标题与正文之间额外留白
BOX_W = 254
# 实测：截图里一行排得下 34 个汉字 → 254 / 34 ≈ 7.5 单位/全角。
# 原来按 13 估，横向放大了 1.7 倍，会把两行的文案算成三行、把整页撑长。
ZH_PX = 7.5
ASCII_PX = 4.2   # 同字号下 Noto Serif 的拉丁字宽约为全角的 .48–.56，取偏大值以免少算行
BODY_X, BODY_W = 30, 254
TITLE_X, TITLE_W, TITLE_H = 26, 262, 26
SERIF_TITLE_Y, SERIF_TITLE_H = 44, 34
TITLE_Y = 34
# 正文下沿：纸面 402 高，y≈346 起是原版 chrome（页码框 + 翻页键），正文不能压上去
PAPER_BOTTOM = 344

# 原版 chrome（PaperStarters.DefaultChrome(design=314×402, scale=1)）：
# 缺了它这本书就没有翻页按钮、没有页码——JSON 建书不会自动补，只有代码建书才会。
# scale 取 1 而不是 2：页码框 66 宽才放得下「第 1/9 页」（≈45），取 2 只剩 33，页码会和翻页键撞上。
CHROME = [
    {'type': 'button', 'action': 'close', 'id': 'close', 'x': 280, 'y': 5, 'w': 28, 'h': 30},
    {'type': 'button', 'action': 'zoom', 'id': 'zoom', 'x': 233, 'y': 7, 'w': 28, 'h': 30},
    {'type': 'button', 'action': 'flip_left', 'id': 'flip_left', 'x': 91, 'y': 358, 'w': 32, 'h': 32},
    {'type': 'button', 'action': 'flip_right', 'id': 'flip_right', 'x': 195.5, 'y': 359, 'w': 28, 'h': 30},
    {'type': 'text', 'action': 'page_indicator', 'id': 'page_indicator', 'style': 'page_number',
     'align': 'center', 'valign': 'middle', 'wrap': False,
     'x': 124, 'y': 346.5, 'w': 66, 'h': 50},
]

# 9 页：封面 → 三台机器各一页操作 → 时间轴 → 一杯的价值 → 分级 → 区域 → 注意事项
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


def width(text):
    return sum(ZH_PX if ord(ch) > 0x2E7F else ASCII_PX for ch in text)


def lines(text):
    return max(1, -(-width(text) // BOX_W))


def main():
    book = json.load(io.open(BOOK, encoding='utf-8-sig'))
    zh, en = load_csv(ZH), load_csv(EN)
    old = {p['name']: p for p in book['pages']}

    pages, report = [], []
    for name, title_key, body_keys in PAGES:
        seq = []
        if name == 'cover':
            seq.append({'type': 'text', 'loc': title_key, 'style': 'serif_title',
                        'x': TITLE_X, 'y': SERIF_TITLE_Y, 'w': TITLE_W, 'h': SERIF_TITLE_H,
                        'align': 'center'})
            y = SERIF_TITLE_Y + SERIF_TITLE_H + LEAD
        else:
            seq.append({'type': 'text', 'loc': title_key, 'style': 'title',
                        'x': TITLE_X, 'y': TITLE_Y, 'w': TITLE_W, 'h': TITLE_H})
            y = TITLE_Y + TITLE_H + LEAD

        for key in body_keys:
            n = max(lines(zh.get(key, '')), lines(en.get(key, '')))
            h = n * LINE
            seq.append({'type': 'text', 'loc': key, 'style': 'body',
                        'x': BODY_X, 'y': y, 'w': BODY_W, 'h': h})
            report.append((name, key, width(zh.get(key, '')), width(en.get(key, '')), n, y, h))
            y += h + GAP

        bottom = seq[-1]['y'] + seq[-1]['h']
        if bottom > PAPER_BOTTOM:
            raise SystemExit('%s 排到 y=%d，超过纸面 %d' % (name, bottom, PAPER_BOTTOM))
        pages.append({'name': name, 'elements': seq})

    # 保留原来的页级字段（除 elements 外的其它键）
    for page in pages:
        for k, v in old.get(page['name'], {}).items():
            if k not in ('name', 'elements'):
                page[k] = v

    book['pages'] = pages
    book['chrome'] = CHROME
    io.open(BOOK, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(book, ensure_ascii=False, indent=1) + '\n')

    print('pages=%d elements=%d' % (len(pages), sum(len(p['elements']) for p in pages)))
    for name, key, wz, we, n, y, h in report:
        print('  %-13s %-22s zh=%3d en=%3d  %d 行  y=%3d h=%2d' % (name, key, wz, we, n, y, h))


if __name__ == '__main__':
    main()
