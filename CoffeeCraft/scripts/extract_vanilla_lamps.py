# -*- coding: utf-8 -*-
"""把原版 12 张灯 + 边框从游戏本体里切出来，量尺寸与颜色。

用途：APPENDIX_D §4.2 那张表就是这张脚本的输出。**只读游戏、只写 art/**，
导出的图不随 mod 分发（art/ 已 gitignore）。

依赖 UnityPy（不是项目的构建依赖，只在需要重新量灯色时装一次）：

    python -m pip install UnityPy
    python scripts\\extract_vanilla_lamps.py [游戏目录]

游戏目录默认从环境变量 PROBABLY_STOLEN_DIR 读，再退回常见 Steam 库路径。
"""
import os
import shutil
import sys

GAME_DEFAULT = r'F:\SteamLibrary\steamapps\common\Probably Stolen'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'art', 'vanilla_lamps')

COLORS = ('red', 'orange', 'yellow', 'green', 'cyan', 'purple')
WANT = ['light_' + c for c in COLORS] + ['dark_' + c for c in COLORS] + ['indicator_frame']


def find_resources(game):
    data = os.path.join(game, os.path.basename(game) + '_Data')
    res = os.path.join(data, 'resources.assets')
    if not os.path.exists(res):
        raise SystemExit('找不到 %s' % res)
    return res


def main():
    try:
        import UnityPy
    except ImportError:
        raise SystemExit('需要 UnityPy：python -m pip install UnityPy')

    game = sys.argv[1] if len(sys.argv) > 1 else os.environ.get('PROBABLY_STOLEN_DIR', GAME_DEFAULT)
    env = UnityPy.load(find_resources(game))

    found = {}
    for obj in env.objects:
        if obj.type.name != 'Sprite':
            continue
        d = obj.read()
        n = str(d.m_Name)
        if n in WANT:
            found[n] = d

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    for n in WANT:
        d = found.get(n)
        if d is None:
            print('MISSING', n)
            continue
        im = d.image.convert('RGBA')
        im.save(os.path.join(OUT, n + '.png'))
        cols = sorted(im.getcolors(65536) or [], reverse=True)
        parts = ['#%02X%02X%02X:%.0f%%' % (c[0], c[1], c[2], 100.0 * cnt / (im.size[0] * im.size[1]))
                 for cnt, c in cols]
        print('%-15s %dx%d  %s' % (n, im.size[0], im.size[1], '  '.join(parts)))

    print('OUT', OUT)


if __name__ == '__main__':
    main()
