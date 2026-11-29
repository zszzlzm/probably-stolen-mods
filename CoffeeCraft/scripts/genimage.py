# -*- coding: utf-8 -*-
"""唯一允许的生成入口：参数错、环境错、结果错都在这里拦住。

    python scripts/genimage.py --route edit --ref refs/gen/r15_view_s1103.png \
        --prompt-file prompts/topdown.txt --seeds 1401 1402 --name r15_top

    python scripts/genimage.py --route t2i --size 768x1024 --prompt "…" --seeds 1301

三道闸：
  前检  参数自洽（route/refs/size）、参考图存在、ComfyUI 守卫通过（comfy_guard）
  生成  只走 tools/qwen_gen（manifest 自动记录）
  后检  输出尺寸必须等于按参考图算出的画布；不是空白图；manifest 真的多了一条
失败退出码：2 前检，3 后检，4 生成报错。任何一条不过都不写进 refs/gen。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / "tools"))
sys.path.insert(0, str(HERE / "scripts"))

import qwen_gen  # noqa: E402
import qwen_edit  # noqa: E402
import comfy_guard  # noqa: E402
from PIL import Image, ImageStat  # noqa: E402

MIN_BYTES = 15_000
MIN_COLORS = 16
MIN_STD = 3.0


class Preflight(RuntimeError):
    pass


class Postflight(RuntimeError):
    pass


def parse_size(s: str) -> tuple[int, int]:
    try:
        w, h = [int(v) for v in s.lower().split("x")]
    except Exception:
        raise Preflight("--size 要写成 768x1024")
    if w < 256 or h < 256:
        raise Preflight("--size 太小：%dx%d（最小 256）" % (w, h))
    if w % 8 or h % 8:
        raise Preflight("--size 必须是 8 的倍数：%dx%d" % (w, h))
    return w, h


def read_prompt(args) -> str:
    if args.prompt and args.prompt_file:
        raise Preflight("--prompt 和 --prompt-file 只能给一个")
    if args.prompt_file:
        p = pathlib.Path(args.prompt_file)
        if not p.exists():
            raise Preflight("提示词文件不存在：" + str(p))
        text = p.read_text(encoding="utf-8").strip()
    else:
        text = (args.prompt or "").strip()
    if not text:
        raise Preflight("没有提示词（--prompt 或 --prompt-file）")
    if len(text) > 6000:
        raise Preflight("提示词太长（%d 字），长指令会被稀释" % len(text))
    return text


def plan(args, prompt: str) -> dict:
    """算出这次调用到底会产出多大的画布，和前检一起返回。"""
    refs = [pathlib.Path(r) for r in (args.ref or [])]
    for r in refs:
        if not r.exists():
            raise Preflight("参考图不存在：" + str(r))
        if r.stat().st_size < 5_000:
            raise Preflight("参考图太小（%d 字节），大概是坏文件：%s" % (r.stat().st_size, r))

    if args.route == "t2i":
        if refs:
            raise Preflight("t2i 不接受参考图；要用参考图走 --route edit")
        if not args.size:
            raise Preflight("t2i 必须给 --size")
        canvas = parse_size(args.size)
        resolution = None
    elif args.route == "edit":
        if not refs:
            raise Preflight("edit 必须给至少一张 --ref")
        w, h = Image.open(refs[0]).size
        resolution = args.resolution or qwen_edit.resolution_for(w, h)
        canvas = qwen_edit.canvas_size(refs[0], resolution)
        if args.size:
            want = parse_size(args.size)
            if want != canvas:
                raise Preflight(
                    "参考图 %.0fx%.0f 配 resolution=%d 算出的画布是 %dx%d，和 --size %dx%d 不一致"
                    % (w, h, resolution, canvas[0], canvas[1], want[0], want[1]))
    else:
        raise Preflight("未知 route：%s" % args.route)

    if not args.seeds:
        raise Preflight("至少给一个 --seed")
    return {
        "route": args.route,
        "canvas": list(canvas),
        "resolution": resolution,
        "refs": [str(r) for r in refs],
        "steps": args.steps,
        "seeds": list(args.seeds),
        "prompt_sha": hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:12],
    }


def postcheck(out: pathlib.Path, expected: tuple[int, int]) -> dict:
    if not out.exists():
        raise Postflight("没有产出文件：" + str(out))
    size = out.stat().st_size
    if size < MIN_BYTES:
        raise Postflight("文件只有 %d 字节，像是失败的输出" % size)
    im = Image.open(out).convert("RGB")
    if im.size != expected:
        raise Postflight(
            "输出尺寸 %s != 画布 %s —— edit 路线下这说明参考图没进编码器（退化成纯文生图）"
            % (im.size, expected))
    small = im.resize((64, 64))
    colors = len(set(small.get_flattened_data() if hasattr(small, 'get_flattened_data') else small.getdata()))
    std = sum(ImageStat.Stat(small).stddev) / 3.0
    if colors < MIN_COLORS or std < MIN_STD:
        raise Postflight("图基本是空的（%d 色，标准差 %.1f）" % (colors, std))
    return {"bytes": size, "size": list(im.size), "colors": colors, "std": round(std, 1)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--route", required=True, choices=["t2i", "edit"])
    ap.add_argument("--ref", action="append", default=[])
    ap.add_argument("--size", default="", help="t2i 用，形如 768x1024")
    ap.add_argument("--resolution", type=int, default=0, help="edit 用；缺省按参考图算")
    ap.add_argument("--prompt", default="")
    ap.add_argument("--prompt-file", default="")
    ap.add_argument("--negative", default="")
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--steps", type=int, default=25)
    ap.add_argument("--name", default="gen", help="输出文件名前缀")
    ap.add_argument("--out-dir", default=str(HERE / "refs" / "gen"))
    ap.add_argument("--no-start", action="store_true", help="不自动拉起 ComfyUI")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    try:
        prompt = read_prompt(a)
        p = plan(a, prompt)
        if not a.dry_run:
            comfy_guard.ensure(autostart=not a.no_start)
    except (Preflight, comfy_guard.GuardError) as e:
        print("[PREFLIGHT FAIL]", e)
        return 2

    if a.dry_run:
        print(json.dumps(p, ensure_ascii=False, indent=2))
        print("[DRY RUN OK] 参数和环境都没问题")
        return 0

    out_dir = pathlib.Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = out_dir / "manifest.json"
    before = 0
    if manifest.exists():
        try:
            before = len(json.loads(manifest.read_text(encoding="utf-8")).get("entries", []))
        except Exception:
            before = 0

    done = []
    for seed in a.seeds:
        out = out_dir / ("%s_s%d.png" % (a.name, seed))
        print("[GEN]", seed, "->", out.name, flush=True)
        kwargs = dict(out=out, route=a.route, steps=a.steps, seed=seed,
                      manifest=manifest, note="genimage")
        if a.negative:
            kwargs["negative"] = a.negative
        if a.route == "edit":
            kwargs["refs"] = [pathlib.Path(r) for r in a.ref]
            kwargs["resolution"] = p["resolution"]
        else:
            kwargs["size"] = tuple(p["canvas"])
        try:
            res = qwen_gen.generate(prompt, **kwargs)
        except Exception as e:
            print("[GEN FAIL]", seed, e)
            return 4
        if not res.get("ok"):
            print("[GEN FAIL]", seed, res.get("error"))
            return 4
        try:
            info = postcheck(out, tuple(p["canvas"]))
        except Postflight as e:
            print("[POSTFLIGHT FAIL]", out.name, e)
            return 3
        done.append({"seed": seed, "file": str(out), **info})

    after = 0
    try:
        after = len(json.loads(manifest.read_text(encoding="utf-8")).get("entries", []))
    except Exception:
        pass
    if after != before + len(a.seeds):
        print("[POSTFLIGHT FAIL] manifest 没记全（%d -> %d，应 +%d）" % (before, after, len(a.seeds)))
        return 3

    print(json.dumps({"plan": p, "done": done}, ensure_ascii=False, indent=2))
    print("[OK] %d 张，全部通过" % len(done))
    return 0


if __name__ == "__main__":
    sys.exit(main())