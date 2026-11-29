# -*- coding: utf-8 -*-
"""ComfyUI 守卫：生成前检查环境，不满足就抛错退出，不让坏状态进入生成。

检查项（任意一条不过就 exit 2）：
  1. 服务在 127.0.0.1:8188，/system_stats 正常；
  2. 启动参数里没有 --highvram —— 16 GB 卡上它会强留 9.4 GB 文本编码器 + 7.3 GB UNet，
     采样时来回换页，3 it/s 掉到 20 s/it（2026-11-28 实测卡死 5 分钟就是它）；
  3. 队列里没有正在跑/排队的任务 —— 并发会让两个 prompt 交错，速度再掉一半；
  4. 显存占用低于阈值（默认 12000 MB），别在别人占着卡的时候硬跑。

用法：
  python scripts/comfy_guard.py             # 只检查，打印报告
  python scripts/comfy_guard.py --start     # 不在就按安全参数拉起来
  python scripts/comfy_guard.py --start --restart-bad   # 参数不对就杀掉重开
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.request

COMFY = "http://127.0.0.1:8188"
COMFY_DIR = r"F:\aigc\ComfyUI_windows_portable"
PYTHON_EXE = COMFY_DIR + r"\python_embeded\python.exe"
MAIN_PY = COMFY_DIR + r"\ComfyUI\main.py"
# 安全参数：不加 --highvram；--cache-none 让模型用完就卸，避免两个 9G/7G 的模型打架
SAFE_ARGS = ["--windows-standalone-build", "--port", "8188", "--listen", "127.0.0.1", "--cache-none"]

MAX_VRAM_MB = 12000


class GuardError(RuntimeError):
    pass


def _get(path: str, timeout: float = 4):
    with urllib.request.urlopen(COMFY + path, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def is_up() -> bool:
    try:
        _get("/system_stats")
        return True
    except Exception:
        return False


def queue_state() -> tuple[int, int]:
    """返回 (running, pending)。"""
    try:
        q = _get("/queue")
        return len(q.get("queue_running") or []), len(q.get("queue_pending") or [])
    except Exception as e:
        raise GuardError("读不到队列：" + str(e))


def gpu_used_mb() -> int:
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10,
        )
        return int(out.stdout.strip().splitlines()[0])
    except Exception:
        return -1


def server_cmdline() -> str:
    """找到正在跑的 ComfyUI python 进程的命令行；找不到返回空串。"""
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
          "Where-Object { $_.CommandLine -like '*ComfyUI*' } | "
          "Select-Object -ExpandProperty CommandLine")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                             capture_output=True, text=True, timeout=20)
        return (out.stdout or "").strip()
    except Exception:
        return ""


def start_server(wait_s: float = 100.0) -> None:
    subprocess.Popen(
        [PYTHON_EXE, "-s", MAIN_PY, *SAFE_ARGS],
        cwd=COMFY_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    )
    deadline = time.time() + wait_s
    while time.time() < deadline:
        if is_up():
            return
        time.sleep(2)
    raise GuardError("拉起 ComfyUI 超时（%.0f 秒）" % wait_s)


def stop_server() -> None:
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | "
          "Where-Object { $_.CommandLine -like '*ComfyUI*' } | "
          "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }")
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=20)
    time.sleep(3)


def ensure(autostart: bool = False, restart_bad: bool = False,
           max_vram_mb: int = MAX_VRAM_MB) -> dict:
    """所有检查通过则返回报告；否则抛 GuardError。"""
    report = {}

    if not is_up():
        if not autostart:
            raise GuardError("ComfyUI 没开（8188 连不上）。加 --start，或手动启动。")
        start_server()
    report["up"] = True

    cmd = server_cmdline()
    report["cmdline"] = cmd or "(读不到)"
    if "--highvram" in cmd:
        if not restart_bad:
            raise GuardError(
                "服务是用 --highvram 启动的：16 GB 卡上会让 9.4 G 文本编码器 + 7.3 G UNet 同时驻留，"
                "采样换页，一张要 5 分钟以上。加 --restart-bad 重开（会丢掉当前排队的任务）。"
            )
        stop_server()
        start_server()
        cmd = server_cmdline()
        report["cmdline"] = cmd or "(读不到)"
        if "--highvram" in cmd:
            raise GuardError("重启后仍然是 --highvram，检查启动脚本。")

    running, pending = queue_state()
    report["queue"] = {"running": running, "pending": pending}
    if running or pending:
        raise GuardError("队列非空（running=%d pending=%d）：等它跑完再提交，别并发。" % (running, pending))

    used = gpu_used_mb()
    report["vram_used_mb"] = used
    if used > max_vram_mb:
        raise GuardError("显存已占 %d MB（阈值 %d MB）：先关掉占卡的进程。" % (used, max_vram_mb))

    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", action="store_true", help="不在就拉起来")
    ap.add_argument("--restart-bad", action="store_true", help="--highvram 启动的就重开")
    ap.add_argument("--max-vram-mb", type=int, default=MAX_VRAM_MB)
    a = ap.parse_args()
    try:
        rep = ensure(a.start, a.restart_bad, a.max_vram_mb)
    except GuardError as e:
        print("[GUARD FAIL]", e)
        return 2
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    print("[GUARD OK]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
