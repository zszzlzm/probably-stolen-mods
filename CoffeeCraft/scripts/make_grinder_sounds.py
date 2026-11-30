# -*- coding: utf-8 -*-
"""Build the grinder sound set from the user's own phone recordings.

Sources : refs/audio/grinder/*.m4a   (user, 2026-11-29)
Outputs : mod/Sounds/grinder_start.wav   0.44 s  电机起转（从"完整研磨"的起动段切）
          mod/Sounds/grinder_run.wav     2.20 s  无缝循环，有豆在磨
          mod/Sounds/grinder_done.wav    0.55 s  出粉杯"叮"
          mod/Sounds/grinder_puff.wav    0.55 s  风箱吹一口

What the recordings actually contain, measured:
  * 完整研磨 11.3 s: 0-0.7 s 是手机前的杂音，1.3 s 起转，1.7-7.2 s 稳定研磨
    （RMS -16..-24 dB，1-3 kHz 占 65 %，就是豆子被咬碎的噼啪），7.4 s 后收工。
  * 叮叮杯 是"敲了好几下"的长录音：只取最干净的一击（1.50 s，峰 -6.9 dB，
    0.3 s 后已掉到 -68 dB，尾巴非常干净），6-12 kHz 占 85 %，重心 5.7 kHz。
  * 风箱 2.6 s 里有四五口，只取最响的第一口（0.26 s 起，重心 187 Hz）。
  * 空载启动 1/2 的 RMS 只有 -49 dB（比有豆那条低 29 dB），放大等于把手机底噪
    一起放大，所以**不用**；起转音直接从"完整研磨"的 1.26 s 切，同一只麦克风、
    同一个房间，接循环时电平和音色都天然连得上。

    python scripts\\make_grinder_sounds.py
"""
import os
import pathlib
import shutil
import subprocess
import wave

import numpy as np

HERE = pathlib.Path(__file__).resolve().parents[1]
REF = HERE / "refs" / "audio" / "grinder"
CACHE = HERE / "tmp" / "grinder_raw"
OUT = HERE / "mod" / "Sounds"
def ffmpeg_exe():
    """本机在 ImageMagick 目录里带了一个 ffmpeg；换机器就走环境变量或 PATH。"""
    for cand in (os.environ.get("FFMPEG"),
                 r"C:\Program Files\ImageMagick-7.0.10-Q16\ffmpeg.exe",
                 "ffmpeg"):
        if cand and (os.path.exists(cand) or shutil.which(cand)):
            return cand
    raise RuntimeError("找不到 ffmpeg，设个环境变量 FFMPEG 指向它")


FFMPEG = ffmpeg_exe()

SRC = {
    "full": "完整研磨.m4a",
    "ding1": "叮叮杯1.m4a",
    "ding2": "叮叮杯2.m4a",
    "puff": "风箱.m4a",
    "idle1": "空载启动1.m4a",
    "idle2": "空载启动2.m4a",
}

# 两个文件，对应两种玩法（2026-12-01 玩家第三轮定：**思路反转**）：
#   grinder_run  —— 预设研磨：**留头**，原始素材从起转起原样播，之后接 1 s 循环；
#   grinder_loop —— 连续研磨：**一直循环那一秒**，没有头（磨多久都不重放"启动"）。
# 这一版把「循环段要长」反过来做：头负责真实感，1 s 只负责"还在磨"这件事。
LOOP_SECONDS = 1.00
XFADE_SECONDS = 0.05
HEAD_START = 1.55               # 1.3-1.5 s 还在静默里（量到 −34 dB），1.55 起才真的有声
HEAD_SECONDS = 1.00
LOOP_SEARCH = (2.30, 7.10)      # 1 s 循环段的搜索区间（躲开起转和收工）
RUN_SECONDS = 11.00             # = GrindMaxSeconds
LOOP_RMS_DBFS = -20.0

START_SEG = (1.48, 0.40)        # 电机起转：跳过 1.36 s 那个开关声和随后的空隙
DING_SEG = ("ding1", 1.47, 0.55)
DING_PEAK_DBFS = -4.0
PUFF_SEG = ("puff", 1.58, 0.28)   # 第二口气声更多（重心 650 vs 443 Hz），只取这一口
PUFF_PEAK_DBFS = -9.0
EMPTY_SEG = ("idle1", 0.08, 1.50)   # 空转：0.10-0.70 s 是真实的起转，后面是稳态
EMPTY_PEAK_DBFS = -14.0



def wav_path(key):
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / (key + ".wav")
    if out.exists():
        return out
    src = REF / SRC[key]
    subprocess.run([FFMPEG, "-y", "-i", str(src), "-ac", "1", "-ar", "44100",
                    "-c:a", "pcm_s16le", str(out)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out


def load(key):
    with wave.open(str(wav_path(key)), "rb") as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    return x, sr


def biquad(x, sr, kind, fc, q=0.707):
    w0 = 2 * np.pi * fc / sr
    cosw, alpha = np.cos(w0), np.sin(w0) / (2 * q)
    if kind == "highpass":
        b = np.array([(1 + cosw) / 2, -(1 + cosw), (1 + cosw) / 2]) / (1 + alpha)
    else:
        b = np.array([(1 - cosw) / 2, 1 - cosw, (1 - cosw) / 2]) / (1 + alpha)
    a = np.array([1.0, -2 * cosw / (1 + alpha), (1 - alpha) / (1 + alpha)])
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, v in enumerate(x):
        out = b[0] * v + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        x2, x1 = x1, v
        y2, y1 = y1, out
        y[i] = out
    return y


def level(x, sr, win_s=0.50, max_boost_db=12.0):
    """把缓慢的响度漂移压平。

    录音是一口气磨完的：豆子越磨越少，音量一路掉（2-3 s 是 −17 dB，7 s 已经 −25.6 dB）。
    直接拿它做循环，就是「越磨越小声、然后突然跳回最响」——2026-12-01 玩家听到的
    「快速就是一个循环」就是这个。这里按 0.5 s 帧 RMS 算平滑包络，反着除回去，
    **只改电平不改音色**；增益封顶 12 dB，免得把安静段连手机底噪一起放大。
    """
    n = max(3, int(win_s * sr))
    env = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, mode="same"))
    floor = np.percentile(env, 50) * 10 ** (-max_boost_db / 20.0)
    env = np.maximum(env, floor)
    y = x / env
    y *= np.sqrt((x ** 2).mean()) / (np.sqrt((y ** 2).mean()) + 1e-12)
    return y


def pick_loop_window(x, sr, loop_s, xfade_s, probe_s=0.05, flat_slack=2.0):
    """挑循环起点：先按帧 RMS 抖动筛出「够稳」的候选，再从中挑回绕差最小的。

    折接缝之后，回绕处比的其实是源里相邻的两个样本；如果那里正好有一个脆响，
    每圈就会「咔」一下——2.20 s 那版一开始量到自然步长的 94.9 百分位，就是这个原因。
    """
    n = int((loop_s + xfade_s) * sr)
    L = int(loop_s * sr)
    p = int(probe_s * sr)
    cands = []
    for k in range(0, len(x) - n - 1, p):
        seg = x[k:k + n]
        rms = np.sqrt(np.convolve(seg ** 2, np.ones(p) / p, mode="valid"))
        flat = rms.std() / (rms.mean() + 1e-12)
        jump = abs(x[k + L - 1] - x[k + L]) / (np.sqrt((seg ** 2).mean()) + 1e-12)
        cands.append((flat, jump, k))
    flat_min = min(c[0] for c in cands)
    ok = [c for c in cands if c[0] <= flat_min * flat_slack + 1e-9]
    ok.sort(key=lambda c: c[1])
    return ok[0][2]


def seam_crossfade(seg, sr, xfade_s):
    """Fold seg[L:L+XF] back into the head so the wrap is continuous."""
    n = int(xfade_s * sr)
    loop = seg[:len(seg) - n].copy()
    w = np.linspace(0.0, 1.0, n, endpoint=False)
    loop[:n] = seg[:n] * w + seg[len(loop):len(loop) + n] * (1.0 - w)
    return loop


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-12)


def peak_db(x):
    return 20 * np.log10(np.abs(x).max() + 1e-12)


def fade(x, sr, fade_in_s=0.0, fade_out_s=0.0):
    x = x.copy()
    if fade_in_s > 0:
        n = int(fade_in_s * sr)
        x[:n] *= np.linspace(0.0, 1.0, n)
    if fade_out_s > 0:
        n = int(fade_out_s * sr)
        x[len(x) - n:] *= np.linspace(1.0, 0.0, n) ** 1.5
    return x


def write(name, x, sr):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    w = wave.open(str(p), "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(np.clip(x, -0.999, 0.999).__mul__(32767.0).astype("<i2").tobytes())
    w.close()
    print("  %-20s %5.2f s  rms %6.1f  peak %6.1f dBFS" % (name, len(x) / sr, rms_db(x), peak_db(x)))
    return p


def main():
    full, sr = load("full")
    # 手机录音只有很低的低频隆隆声，6 kHz 以上只占 0.1 %，所以轻轻修一下边就够
    full = biquad(full, sr, "highpass", 50.0)
    full = biquad(full, sr, "lowpass", 12000.0)

    print("构建研磨机音效（源：refs/audio/grinder/）")

    # --- 稳态循环（连续研磨用）：从 1.90 s 之后取，开头不带起转；先压平响度漂移 ---
    # --- 1 s 循环段（连续研磨直接用，预设研磨接在头后面） ---
    flat = level(full, sr)
    region = flat[int(LOOP_SEARCH[0] * sr):int(LOOP_SEARCH[1] * sr)]
    k = pick_loop_window(region, sr, LOOP_SECONDS, XFADE_SECONDS)
    seg = region[k:k + int((LOOP_SECONDS + XFADE_SECONDS) * sr)]
    loop = seam_crossfade(seg, sr, XFADE_SECONDS)
    gain = 10 ** (LOOP_RMS_DBFS / 20) / (np.sqrt((loop ** 2).mean()) + 1e-12)
    loop = loop * gain
    print("  1 s 循环取自 %.2f s" % (LOOP_SEARCH[0] + k / sr))
    write("grinder_loop.wav", loop, sr)

    # --- 预设：留头（起转 + 最初 1 s 原样），之后接 1 s 循环，一次过 11.0 s ---
    xf = int(XFADE_SECONDS * sr)
    head = full[int(HEAD_START * sr):int((HEAD_START + HEAD_SECONDS) * sr)]
    # 头的尾巴（还没进入稳态）对齐循环头，交界处不跳电平
    tail_rms = np.sqrt((head[-int(0.10 * sr):] ** 2).mean())
    head = head * (np.sqrt((loop[:int(0.10 * sr)] ** 2).mean()) / (tail_rms + 1e-12))
    w = np.linspace(0.0, 1.0, xf, endpoint=False)
    join = head[-xf:] * w + loop[:xf] * (1.0 - w)
    run = np.concatenate([head[:-xf], join, loop[xf:]])
    need = int(RUN_SECONDS * sr) - len(run)
    if need > 0:
        run = np.concatenate([run, np.tile(loop, int(np.ceil(need / float(len(loop)))))[:need]])
    run = run[:int(RUN_SECONDS * sr)]
    print("  预设：头 %.2f-%.2f s + 1 s 循环 ×%d" % (HEAD_START, HEAD_START + HEAD_SECONDS,
                                                     (len(run) - len(head)) // len(loop)))
    write("grinder_run.wav", run, sr)

    # --- 起转：同一只麦克风，跟循环同一个增益，接上去不会跳电平 ---
    a = int(START_SEG[0] * sr)
    st = full[a:a + int(START_SEG[1] * sr)] * gain
    # 起转段末尾还没到稳态：整段再提一点，让"交给循环"那一刻电平跟循环开头对齐
    tail = st[-int(0.12 * sr):]
    head_ref = loop[:int(0.12 * sr)]
    st = st * (np.sqrt((head_ref ** 2).mean()) / (np.sqrt((tail ** 2).mean()) + 1e-12))
    st = fade(st, sr, 0.0, 0.03)
    write("grinder_start.wav", st, sr)

    # --- 出粉杯"叮" ---
    src, t0, dur = DING_SEG
    x, _ = load(src)
    x = x[int(t0 * sr):int(t0 * sr) + int(dur * sr)]
    x = fade(x, sr, 0.0, 0.06)
    x *= 10 ** (DING_PEAK_DBFS / 20) / (np.abs(x).max() + 1e-12)
    write("grinder_done.wav", x, sr)

    # --- 风箱 ---
    src, t0, dur = PUFF_SEG
    x, _ = load(src)
    x = biquad(x, sr, "highpass", 150.0)   # 第一口是纯低频"咚"，这一口才有气声
    x = x[int(t0 * sr):int(t0 * sr) + int(dur * sr)]
    x = fade(x, sr, 0.005, 0.05)
    x *= 10 ** (PUFF_PEAK_DBFS / 20) / (np.abs(x).max() + 1e-12)
    write("grinder_puff.wav", x, sr)

    # --- 空转：按下去了，但机器里没东西可磨（空瓶 / 空槽 / 不是浆） ---
    src, t0, dur = EMPTY_SEG
    raw, _ = load(src)
    raw = biquad(raw, sr, "highpass", 70.0)
    raw = biquad(raw, sr, "lowpass", 12000.0)   # 掐掉 15.4 kHz 那条手机干扰线
    # 0.08 s 起切的时候起转还没开始，开头有 67 ms 静音：按下去像"迟滞"了一下。
    # 所以先多切 0.20 s，找到第一个真正有声的点，往前留 2 ms 再起头，最后仍截回 1.50 s。
    x = raw[int(t0 * sr):int(t0 * sr) + int((dur + 0.20) * sr)]
    lead = int(np.argmax(np.abs(x) > 0.01 * np.abs(x).max()))
    x = x[max(0, lead - int(0.002 * sr)):]
    x = x[:int(dur * sr)]
    x = fade(x, sr, 0.004, 0.12)
    x *= 10 ** (EMPTY_PEAK_DBFS / 20) / (np.abs(x).max() + 1e-12)
    write("grinder_empty.wav", x, sr)

    # --- 接缝自检 ---
    dbl = np.tile(loop, 2)
    jump = abs(dbl[len(loop)] - dbl[len(loop) - 1])
    steps = np.abs(np.diff(loop))
    pct = 100.0 * (steps < jump).mean()
    print("\n  接缝跳变 %.4f（自然步长的 %.1f 百分位）" % (jump, pct))
    print("  循环时长 %.3f s，可整数倍铺满 11.00 s 的最长一次研磨" % (len(loop) / sr))


if __name__ == "__main__":
    main()
