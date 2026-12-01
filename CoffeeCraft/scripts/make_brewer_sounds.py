# -*- coding: utf-8 -*-
"""Build the brewer sound set from the user's own phone recordings.

Sources : refs/audio/brewer/*.m4a   (user, 2026-11-29)
Outputs : mod/Sounds/brewer_start.wav   0.30 s  泵起转（咔—嗡）
          mod/Sounds/brewer_run.wav     2.50 s  无缝循环，泵 + 滴滤
          mod/Sounds/brewer_empty.wav   2.50 s  干泵（水箱空 / 没放粉，机器还在抽）
          （出杯"叮"复用 grinder_done.wav，不另做）

What the recordings actually contain, measured (mono 44.1k, 0.2 s RMS):
  * 启动自检 11.18 s: 0.4-1.1 s 是几下按钮/继电器声，1.26 s 泵猛地起转
    （20 ms 内从 -53 跳到 -22 dB），1.3-2.6 s 偏响，3.0-9.3 s 是平稳的低频嗡
    （重心 537 Hz，3 kHz 以上只有 0.3 %，没有任何水滴），9.4 s 停。
    → 起转取 1.26 s；干烧取 6.70 s 起的 2.50 s（最稳的一截）。
  * 实际萃取 10.18 s: 0.6-1.1 s 是开机那一下气声（重心 6 kHz，12-16 kHz 占 28 %），
    1.0-8.3 s 是泵 + 滴滤的稳态，8.4 s 后收尾。重心 852 Hz，1-3 kHz 比干泵多一倍
    （就是那点水滴）。
    → 循环取 1.50-8.00 s 里抖动最低的 2.50 s（一杯正好一整圈），折 0.10 s 接缝。
  * 按钮声音 5.95 s: 六下按键（1.45 / 2.46 / 3.11 / 3.84 / 4.69 / 5.20 s），
    最响一击峰 -18.5 dBFS、重心 1702 Hz。**不用**——面板按钮走原版 UI 音。

    python scripts\\make_brewer_sounds.py
"""
import os
import pathlib
import shutil
import subprocess
import wave

import numpy as np

HERE = pathlib.Path(__file__).resolve().parents[1]
REF = HERE / "refs" / "audio" / "brewer"
CACHE = HERE / "tmp" / "brewer_raw"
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
    "selftest": "启动自检.m4a",
    "extract": "实际萃取.m4a",
}

LOOP_SECONDS = 2.50            # brewer_run：普通萃取，一杯一整圈
XFADE_SECONDS = 0.10
# 连续萃取的循环音（2026-12-01 玩家定）：从「启动自检」里切一段干净的短泵声，一直循环。
SELFTEST_LOOP_SECONDS = 1.00
SELFTEST_LOOP_SEARCH = (3.50, 8.50)   # 自检泵声的稳态段（−39 dB 上下，±1 dB）
SELFTEST_XFADE_SECONDS = 0.05
LOOP_SEARCH = (1.50, 8.00)      # 只在湿萃取的稳态段里找
LOOP_RMS_DBFS = -20.0

START_SEG = ("selftest", 1.26, 0.30)   # 泵起转那 20 ms 的陡沿 + 之后的嗡
EMPTY_SEG = ("selftest", 6.70, 2.50)   # 干泵：没有一滴水的那段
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


def pick_loop_window(x, sr, loop_s, xfade_s, probe_s=0.05, flat_slack=3.0):
    """挑循环起点：先按帧 RMS 抖动筛出「够稳」的候选，再从中挑回绕差最小的。

    回绕处比的是 loop_s 处那一对样本（loop[0] 折出来正好等于 seg[L]），不是
    len(loop)+xfade 处那一对；取错位置就会挑到「看着最稳、接缝却咔一下」的开始点。
    flat_slack 放到 3.0：泵声本身有水滴起伏，稳到 ±10 % 的窗口太挑，会把最连续的
    那几刀全筛掉（2.50 s 那版一开始就因此量到 99.3 百分位）。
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


def soft_limit(x, ceiling_db):
    """tanh 软限幅：只压最响的那一下，0.1 以下的样本几乎不动（误差 < 0.1 dB）。"""
    target = 10 ** (ceiling_db / 20)
    p = np.abs(x).max()
    if p <= target:
        return x, 0.0
    lo, hi = 1e-3, 50.0
    for _ in range(80):
        d = 0.5 * (lo + hi)
        if np.tanh(d * p) / d > target:
            lo = d
        else:
            hi = d
    d = 0.5 * (lo + hi)
    return np.tanh(x * d) / d, 20 * np.log10(np.abs(np.tanh(x * d) / d).max())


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
    ext, sr = load("extract")
    st, _ = load("selftest")
    # 手机录音：掐掉 50 Hz 以下的隆隆声和 12 kHz 以上的嘶声，中频一点不动
    ext = biquad(biquad(ext, sr, "highpass", 50.0), sr, "lowpass", 12000.0)
    st = biquad(biquad(st, sr, "highpass", 50.0), sr, "lowpass", 12000.0)

    print("构建咖啡机音效（源：refs/audio/brewer/）")

    # --- 循环：湿萃取稳态里最稳的 0.60 s，折 0.10 s 接缝 ---
    region = ext[int(LOOP_SEARCH[0] * sr):int(LOOP_SEARCH[1] * sr)]
    start = pick_loop_window(region, sr, LOOP_SECONDS, XFADE_SECONDS)
    seg = region[start:start + int((LOOP_SECONDS + XFADE_SECONDS) * sr)]
    loop = seam_crossfade(seg, sr, XFADE_SECONDS)
    gain = 10 ** (LOOP_RMS_DBFS / 20) / (np.sqrt((loop ** 2).mean()) + 1e-12)
    loop = loop * gain
    print("  循环取自 %.2f s（抖动够稳，且回绕处最连续）" % (LOOP_SEARCH[0] + start / sr))
    write("brewer_run.wav", loop, sr)

    # --- 连续萃取的 1 s 循环：启动自检的稳态泵声，切干净、折 0.05 s ---
    st_region = st[int(SELFTEST_LOOP_SEARCH[0] * sr):int(SELFTEST_LOOP_SEARCH[1] * sr)]
    k2 = pick_loop_window(st_region, sr, SELFTEST_LOOP_SECONDS, SELFTEST_XFADE_SECONDS)
    seg2 = st_region[k2:k2 + int((SELFTEST_LOOP_SECONDS + SELFTEST_XFADE_SECONDS) * sr)]
    cont = seam_crossfade(seg2, sr, SELFTEST_XFADE_SECONDS)
    cont = cont * (10 ** (LOOP_RMS_DBFS / 20) / (np.sqrt((cont ** 2).mean()) + 1e-12))
    print("  连续循环取自自检 %.2f s" % (SELFTEST_LOOP_SEARCH[0] + k2 / sr))
    write("brewer_loop.wav", cont, sr)

    # --- 起转：干泵那条录的起转，跟循环同一个底噪，末尾对齐循环开头 ---
    key, t0, dur = START_SEG
    x = st if key == "selftest" else ext
    start = x[int(t0 * sr):int(t0 * sr) + int(dur * sr)] * gain
    tail = start[-int(0.12 * sr):]
    head_ref = loop[:int(0.12 * sr)]
    start = start * (np.sqrt((head_ref ** 2).mean()) / (np.sqrt((tail ** 2).mean()) + 1e-12))
    # 起转那一下比稳态高 13 dB，直接放会顶到 0 dBFS：软限一遍，只压最响的 20 ms
    start, _ = soft_limit(start, -3.0)
    start = fade(start, sr, 0.0, 0.03)      # 交给循环那 30 ms 的交叉
    write("brewer_start.wav", start, sr)

    # --- 干烧：水箱空 / 没放粉，泵空抽 2.50 s ---
    key, t0, dur = EMPTY_SEG
    x = st if key == "selftest" else ext
    dry = x[int(t0 * sr):int(t0 * sr) + int(dur * sr)]
    dry = fade(dry, sr, 0.004, 0.12)
    dry *= 10 ** (EMPTY_PEAK_DBFS / 20) / (np.abs(dry).max() + 1e-12)
    write("brewer_empty.wav", dry, sr)

    # --- 接缝自检 ---
    dbl = np.tile(loop, 2)
    jump = abs(dbl[len(loop)] - dbl[len(loop) - 1])
    steps = np.abs(np.diff(loop))
    pct = 100.0 * (steps < jump).mean()
    print("\n  接缝跳变 %.4f（自然步长的 %.1f 百分位）" % (jump, pct))
    print("  循环 %.3f s，2.50 s 一句正好一整圈" % (len(loop) / sr))


if __name__ == "__main__":
    main()
