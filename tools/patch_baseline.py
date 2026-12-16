#!/usr/bin/env python3
"""记录 / 对比「每个模组打上了几个补丁」。

为什么需要它：结构性的断链（类型没了、成员改名、签名变了）会编译报错或者让模组
整个加载失败，都很响。真正无声的是「补丁全打上了，但原版那段代码已经不是原来那段」——
这种情况在日志里唯一的痕迹，就是 Harmony 数从 N 变成别的 N。

所以：更新前采集一次基线，更新后再采一次，逐个比 N。

用法：
    python tools/patch_baseline.py collect                  # 用最新的 Player.log
    python tools/patch_baseline.py collect --log <路径> -o baselines/x.json
    python tools/patch_baseline.py diff baselines/game-0.46D.json /tmp/after.json

只读日志，不改游戏任何东西。标准库实现，不依赖 PIL/numpy。
"""
import argparse
import glob
import json
import os
import re
import sys

LOADING = re.compile(r"\[ModLoader\]\s+Loading:\s*(\S+)")
PATCHED = re.compile(r"\[ModLoader\]\s+Harmony:\s*(\d+)\s+method\(s\) patched")
INITED = re.compile(r"\[ModLoader\]\s+Initialized:\s*(.+?)\s+v([\w.]+)\s*$")
REGISTERED = re.compile(r"\[ModLoader\]\s+Registered\s*\(([^)]*)\):\s*(.+?)\s+v([\w.]+)\s*$")
GAMEV = re.compile(r"\[ModLoader\]\s+audit:\s*game\s+([\w.]+)")
WARN = re.compile(r"\[ModLoader\]\s+(?:Warning|warn)", re.I)


def default_log():
    low = os.path.join(os.environ.get("USERPROFILE", ""), "AppData", "LocalLow")
    hits = glob.glob(os.path.join(low, "*", "*", "Player.log"))
    if not hits:
        sys.exit("找不到 Player.log，用 --log 指定")
    return max(hits, key=os.path.getmtime)


def collect(path):
    """把日志里每个模组的『Harmony 数』抽成表。

    日志是顺序的：Loading: X.dll -> Harmony: N -> Initialized: 名字 v版本。
    以 DLL 为键，名字/版本只做展示。
    """
    mods, cur, game = [], None, None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if game is None:
                m = GAMEV.search(line)
                if m:
                    game = m.group(1)
            m = LOADING.search(line)
            if m:
                cur = {"dll": m.group(1), "name": "", "version": "", "harmony": None,
                       "warnings": []}
                mods.append(cur)
                continue
            if cur is None:
                continue
            m = PATCHED.search(line)
            if m:
                cur["harmony"] = int(m.group(1))
                continue
            m = INITED.search(line)
            if m and not cur["name"]:
                cur["name"], cur["version"] = m.group(1).strip(), m.group(2)
                continue
            m = REGISTERED.search(line)
            if m and not cur["name"]:
                cur["name"], cur["version"] = m.group(2).strip(), m.group(3)
                continue
            if WARN.search(line):
                cur["warnings"].append(line.split("]", 2)[-1].strip())
    return {"log": os.path.abspath(path), "game": game, "mods": mods}


def _v(x):
    """None 表示日志里没有这一行——通常就是这个模组加载失败或被禁用了。"""
    return "—" if x is None else str(x)


def diff(base, after):
    old = {m["dll"]: m for m in base["mods"]}
    new = {m["dll"]: m for m in after["mods"]}
    rows, bad = [], 0

    for dll in sorted(set(old) | set(new)):
        a, b = old.get(dll), new.get(dll)
        if b is None:
            rows.append(("MISSING", dll, a["harmony"], "-", "这次没加载"))
            bad += 1
        elif a is None:
            rows.append(("NEW", dll, "-", b["harmony"], "基线里没有"))
        elif a["harmony"] != b["harmony"]:
            rows.append(("CHANGED", dll, a["harmony"], b["harmony"], "补丁数变了，逐个核对"))
            bad += 1
        elif b["harmony"] is None:
            rows.append(("NOPATCH", dll, a["harmony"], b["harmony"], "日志里没有 Harmony 行"))
            bad += 1
        else:
            rows.append(("WARN" if b["warnings"] else "OK", dll, a["harmony"],
                         b["harmony"], "；".join(b["warnings"][:2])))

    print(f"game: {base.get('game')}  ->  {after.get('game')}")
    print(f"{'判定':<8} {'模组 DLL':<34} {'前':>4} {'后':>4}  备注")
    print("-" * 96)
    for r in rows:
        print(f"{r[0]:<8} {r[1]:<34} {_v(r[2]):>4} {_v(r[3]):>4}  {r[4]}")
    print("-" * 96)
    print(f"需要人工看的：{bad} 个")
    print()
    print("CHANGED 不一定坏：原版把两个重载合并成一个也会让 N 变小。")
    print("正确做法是去 probably_stolen_decomp 里看那个方法本身有没有变，")
    print("而不是看到数字不一样就认为补丁失效。")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("collect", help="采集一次基线")
    c.add_argument("--log", help="Player.log 路径（默认自动找最新的）")
    c.add_argument("-o", "--out", help="写到文件（默认打印）")

    d = sub.add_parser("diff", help="对比两次采集")
    d.add_argument("base")
    d.add_argument("after")

    args = ap.parse_args()

    if args.cmd == "collect":
        data = collect(args.log or default_log())
        text = json.dumps(data, ensure_ascii=False, indent=2)
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
            print(f"{len(data['mods'])} 个模组 -> {args.out}  (game {data['game']})")
        else:
            print(text)
        return 0

    with open(args.base, encoding="utf-8") as fh:
        base = json.load(fh)
    if args.after.endswith(".json"):
        with open(args.after, encoding="utf-8") as fh:
            after = json.load(fh)
    else:
        after = collect(args.after)
    return diff(base, after)


if __name__ == "__main__":
    sys.exit(main())
