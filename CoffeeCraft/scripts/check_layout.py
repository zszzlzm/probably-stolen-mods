# -*- coding: utf-8 -*-
"""结构守卫：目录职责与命名卫生（规范见 STRUCTURE.md）。

七项检查：
  1. 必备一级目录在不在（src / mod / scripts / docs）
  2. 根目录每份 md 是不是登记文档或生成物
  3. 仓库里有没有 .retired / .bak / .orig / ~
  4. 文件名有没有空格、日期
  5. scripts/ 顶层的非 .py 是否在白名单
  6. 根目录有没有裸脚本（.py / .ps1）
  7. docs/ 下有没有第三个子目录

草稿区与产物（art / refs / tmp / build / obj / bin）和存档区（docs/archive）不查。

    python scripts\\check_layout.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_DIRS = ['src', 'mod', 'scripts', 'docs']
# 草稿区、产物、依赖：整棵跳过
SKIP_DIRS = {'build', 'obj', 'bin', 'art', 'refs', 'tmp', '__pycache__', '.git', 'node_modules'}
# 存档区：不查命名与后缀（只增不改的历史）
ARCHIVE = os.path.join(HERE, 'docs', 'archive')

GENERATED_MD = {'MANUAL_TEXT.md'}          # 生成物，不在 DOCS 里
SCRIPT_EXTRAS = {'build.ps1', 'test-m0.ps1', 'deploy-when-closed.sh', 'package.sh', 'README_gen.md'}
BAD_SUFFIX = re.compile(r'(\.retired|\.bak|\.orig|~)$')
DATED = re.compile(r'\d{4}-\d{2}-\d{2}')


def registry():
    """登记文档的名单直接问 check_docs，不抄第二份。"""
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import check_docs
    return {name for _, _, name in check_docs.DOCS}


def rel(path):
    return os.path.relpath(path, HERE).replace('\\', '/')


def walk_files():
    for dirpath, dirnames, filenames in os.walk(HERE):
        if os.path.abspath(dirpath).startswith(os.path.abspath(ARCHIVE)):
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            yield os.path.join(dirpath, name)


def problems():
    out = []
    for name in REQUIRED_DIRS:
        if not os.path.isdir(os.path.join(HERE, name)):
            out.append((name, '必备目录不存在'))

    known = registry()
    for name in sorted(os.listdir(HERE)):
        path = os.path.join(HERE, name)
        if not os.path.isfile(path):
            continue
        if name.endswith('.md') and name not in known and name not in GENERATED_MD:
            out.append((name, '根目录 md 既没登记进 DOCS，也不是生成物（见 STRUCTURE.md §2）'))
        if name.endswith(('.py', '.ps1', '.sh')):
            out.append((name, '根目录不许放脚本，脚本进 scripts/（见 STRUCTURE.md §1）'))

    for path in walk_files():
        name = os.path.basename(path)
        where = rel(path)
        if BAD_SUFFIX.search(name):
            out.append((where, '残留后缀（.retired/.bak/.orig/~）：归档进 docs/archive/ 或删掉'))
        if ' ' in name:
            out.append((where, '文件名里有空格'))
        if DATED.search(name):
            out.append((where, '文件名里带日期（版本用 _v{N}）'))
        if os.path.dirname(path) == os.path.join(HERE, 'scripts') and not name.endswith('.py'):
            if name not in SCRIPT_EXTRAS:
                out.append((where, 'scripts/ 顶层的非 .py 不在白名单（见 STRUCTURE.md §6）'))

    docs_dir = os.path.join(HERE, 'docs')
    if os.path.isdir(docs_dir):
        for name in sorted(os.listdir(docs_dir)):
            if os.path.isdir(os.path.join(docs_dir, name)) and name not in ('implemented', 'archive'):
                out.append((rel(os.path.join(docs_dir, name)), 'docs/ 只许 implemented/ 与 archive/ 两个子目录'))
    return out


def main():
    bad = problems()
    for where, message in bad:
        print('ERROR %s  %s' % (where, message))
    print('layout: errors=%d' % len(bad))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
