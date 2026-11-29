# -*- coding: utf-8 -*-
"""直接从游戏资源里读原版精灵的 rect，核对画布尺寸（不信中间产物）。

    set PYTHONPATH=..\tmp\pylibs
    python scripts\extract_vanilla_machines.py hydroponic purifier blender

输出到 refs/vanilla/machines/（只做核对用，不进 mod/）。
"""
import os
import pathlib
import re
import sys

sys.path.insert(0, os.environ.get("PYLIBS",
    r"C:\Users\zszzl\Documents\deepseek-harness\default-workspace\tmp\pylibs"))
import UnityPy  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parents[1]
GAME = os.environ.get("PS_GAME_DATA",
                      r"F:\SteamLibrary\steamapps\common\Probably Stolen\Probably Stolen_Data")
FILES = ["resources.assets", "sharedassets0.assets", "sharedassets1.assets", "globalgamemanagers.assets"]
OUT = HERE / "refs" / "vanilla" / "machines"
OUT.mkdir(parents=True, exist_ok=True)


def main(argv):
    keys = [a.lower() for a in argv] or ["hydroponic"]
    for fname in FILES:
        path = os.path.join(GAME, fname)
        if not os.path.exists(path):
            continue
        env = UnityPy.load(path)
        for obj in env.objects:
            if obj.type.name != "Sprite":
                continue
            try:
                data = obj.read()
            except Exception:
                continue
            name = getattr(data, "m_Name", "") or ""
            if not any(k in name.lower() for k in keys):
                continue
            r = data.m_Rect
            try:
                tex_name = data.m_RD.texture.read().m_Name
            except Exception:
                tex_name = "?"
            print("%-28s tex=%-34s rect=(%.0f,%.0f,%.0fx%.0f)  cells %.0fx%.0f"
                  % (name, tex_name, r.x, r.y, r.width, r.height,
                     r.width / 16, r.height / 16))
            p = OUT / (re.sub(r"[^A-Za-z0-9_.-]", "_", name) + ".png")
            try:
                data.image.save(p)
            except Exception as e:
                print("   save failed", e)


main(sys.argv[1:])
