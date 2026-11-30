# -*- coding: utf-8 -*-
"""Build a seamless 'roaster running' loop from the user's own recording.

Source : refs/audio/roast_recording.wav
         (audio track of VID_20250429_121058.mp4, recorded by the user)
Output : mod/Sounds/roaster_run.wav  (5.0 s loop)

What the recording actually contains, measured:
  * a real motor line at 53 Hz plus 100/200 Hz harmonics (the drum drive);
  * bean-tumble hiss in 1-3 kHz, modulated at ~0.4-0.7 s periods;
  * a lot of phone-mic wind noise -- 47 % of the total energy is above 6 kHz,
    which is why it sounds like "hiss" and not like a machine.

So the loop is band-limited to 40 Hz - 5 kHz, cut from the steadiest 5 s, and
crossfaded at the seam.  No synthetic hum is added: the 53 Hz line is genuine.

    python scripts\\make_roaster_loop.py
"""
import pathlib
import wave

import numpy as np

HERE = pathlib.Path(__file__).resolve().parents[1]
SRC = HERE / "refs" / "audio" / "roast_recording.wav"
OUT = HERE / "mod" / "Sounds" / "roaster_run.wav"

LOOP_SECONDS = 5.0
XFADE_SECONDS = 0.15
# 起点下限：原版那段 2.00 s 在源里是 3.00-5.00 s（当时按抖动最低选的），5.00 s 的窗口
# 从 1-2 s 起会把最"嘶"的那段也包进来，音色变亮、和原版不像。2.20 s 起能整段包住
# 原来那 2 s，只往后补安静的 5.2-7.2 s；源只有 7.36 s，再往后就吃到"收工"了。
SEARCH_MIN_SECONDS = 2.20
TARGET_RMS_DBFS = -28.0


def load(path):
    w = wave.open(str(path), "rb")
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64) / 32768.0
    w.close()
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


def pick_loop_window(x, sr, loop_s, xfade_s, probe_s=0.25, flat_slack=2.0):
    """挑循环起点：先按帧 RMS 抖动筛出「够稳」的候选，再从中挑回绕差最小的。

    折接缝之后，回绕处比的其实是源录音里相邻的两个样本——注意是 **loop_s** 处那对
    （loop[0] 折出来正好等于 seg[L]，loop[-1] 是 seg[L-1]），不是 len(loop)+xfade 处
    那对；取错位置就会挑到「看着最稳、接缝却咔一下」的开始点。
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
    """Make a seamless loop out of seg[:L] by folding seg[L:L+XF] into its head.

    seg must therefore be L + XF long.  After the fold, the loop's last sample
    and its first sample are neighbours in the original recording, so the wrap
    is continuous instead of clicking.
    """
    n = int(xfade_s * sr)
    loop = seg[:len(seg) - n].copy()
    w = np.linspace(0.0, 1.0, n, endpoint=False)
    loop[:n] = seg[:n] * w + seg[len(loop):len(loop) + n] * (1.0 - w)
    return loop


def main():
    x, sr = load(SRC)
    x = biquad(x, sr, "highpass", 40.0)
    for _ in range(3):                      # 36 dB/oct, to kill the phone wind hiss
        x = biquad(x, sr, "lowpass", 4500.0)

    start = pick_loop_window(x[int(SEARCH_MIN_SECONDS * sr):], sr, LOOP_SECONDS, XFADE_SECONDS)
    start += int(SEARCH_MIN_SECONDS * sr)
    seg = x[start:start + int((LOOP_SECONDS + XFADE_SECONDS) * sr)]
    print("  循环取自 %.2f s（抖动够稳，且回绕处最连续）" % (start / sr))
    seg = seam_crossfade(seg, sr, XFADE_SECONDS)
    seg *= 10 ** (TARGET_RMS_DBFS / 20) / (np.sqrt((seg ** 2).mean()) + 1e-12)
    seg = np.clip(seg, -1, 1)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    w = wave.open(str(OUT), "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((seg * 32767.0).astype("<i2").tobytes())
    w.close()

    seam = abs(seg[-1] - seg[0])
    print("wrote %s  %.2f s  rms %.1f dBFS  peak %.1f dBFS  seam jump %.4f"
          % (OUT.name, len(seg) / sr, 20 * np.log10(np.sqrt((seg ** 2).mean())),
             20 * np.log10(np.abs(seg).max()), seam))

    # stacked twice, to eyeball a click at the wrap
    dbl = np.tile(seg, 2)
    print("loop x2 length %.2f s, max sample step at wrap: %.4f"
          % (len(dbl) / sr, abs(dbl[len(seg)] - dbl[len(seg) - 1])))


if __name__ == "__main__":
    main()
