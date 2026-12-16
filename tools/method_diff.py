#!/usr/bin/env python3
"""从两棵反编译树里取出同名方法，逐字对比。

用途：编译通过 + 补丁数没变，只能证明「方法还在、还能挂上」。
真正要确认的是「方法体有没有被改」，而这只能看源码。

用法：
    python tools/method_diff.py probably_stolen_decomp tmp/decomp-beta \
        GameItem.cs GetNegociatedValue StoreClient.cs IsItemInVarietyList
"""
import os
import re
import sys


def extract(path, name):
    """按名字取一个成员的完整块（靠花括号配对，够用于反编译出来的规整代码）。"""
    try:
        src = open(path, encoding="utf-8", errors="replace").read()
    except FileNotFoundError:
        return None
    # 声明行：一行里既有名字，又以 ( 结尾或后面紧跟 {
    pat = re.compile(r"^[^\n;{}]*\b" + re.escape(name) + r"\s*(?:<[^>]*>)?\s*\(",
                     re.MULTILINE)
    for m in pat.finditer(src):
        start = m.start()
        # 跳到这一行的开头，把缩进和特性一起带上
        line_start = src.rfind("\n", 0, start) + 1
        i = src.find("{", m.end())
        semi = src.find(";", m.end())
        if i == -1 or (semi != -1 and semi < i):
            continue  # 抽象声明 / 字段
        depth, j = 0, i
        while j < len(src):
            if src[j] == "{":
                depth += 1
            elif src[j] == "}":
                depth -= 1
                if depth == 0:
                    return src[line_start:j + 1]
            j += 1
    return None


def norm(block):
    """去掉空行和行尾空白，免得噪声盖住真实改动。"""
    lines = [ln.rstrip() for ln in block.splitlines()]
    return [ln for ln in lines if ln.strip()]


def main():
    if len(sys.argv) < 5 or (len(sys.argv) - 3) % 2:
        print(__doc__)
        return 2
    old_dir, new_dir = sys.argv[1], sys.argv[2]
    changed = same = missing = 0
    for k in range(3, len(sys.argv), 2):
        fname, member = sys.argv[k], sys.argv[k + 1]
        a = extract(os.path.join(old_dir, fname), member)
        b = extract(os.path.join(new_dir, fname), member)
        if a is None or b is None:
            where = "旧版" if a is None else "新版"
            print(f"?  {fname}:{member}  —— {where}里没找到")
            missing += 1
            continue
        la, lb = norm(a), norm(b)
        if la == lb:
            print(f"=  {fname}:{member}  {len(la)} 行，未变")
            same += 1
            continue
        changed += 1
        print(f"!  {fname}:{member}  {len(la)} → {len(lb)} 行（非空），有改动")
        import difflib
        for line in difflib.unified_diff(la, lb, "0.46D", "beta", lineterm="", n=2):
            if line.startswith(("---", "+++")):
                continue
            print("     " + line)
    print(f"\n合计：未变 {same}，有改动 {changed}，找不到 {missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
