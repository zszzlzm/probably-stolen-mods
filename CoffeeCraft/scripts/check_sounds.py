# -*- coding: utf-8 -*-
"""核对 mod/Sounds 里 17 个音效：格式、时长、峰值、RMS、循环接缝。

只读，不改任何文件；有一项不对就以非零退出。
表里的期望值就是 APPENDIX_D_art_audio.md §5 那张表。

    python scripts\\check_sounds.py
"""
import math
import os
import sys
import wave

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SND = os.path.join(HERE, "mod", "Sounds")

SR = 44100
PEAK_TOL = 0.25     # dB
RMS_TOL = 0.25
# 接缝跳变 = 回绕处两个样本的差。折接缝（seam_crossfade）保证这两个样本在源录音里
# 本来就是邻居，所以这个差值必然是一个「自然步长」；百分位只用来抓粗错
# （比如折叠把电平搞坏、或者有人手剪了 wav），不是越小越好。
SEAM_MAX_PCT = 99.0

# 名字 -> (毫秒, 峰值 dBFS, RMS dBFS)，None 表示这一项不检查
EXPECT = {
    "roaster_run":    (7200, -11.4, -28.0),
    "crack1_a":       (105, -3.0, -27.0),
    "crack1_b":       (205, -3.0, -28.8),
    "crack1_c":       (298, -3.0, -26.9),
    "crack2_a":       (127, -6.0, -24.6),
    "crack2_b":       (274, -6.0, -26.0),
    "roast_done":     (750, -6.0, -18.7),
    "grinder_start":  (400, -9.7, -24.3),
    "grinder_run":    (11000, -8.5, -20.2),
    "grinder_loop":   (1000, -8.5, -20.0),
    "grinder_done":   (550, -4.0, -22.9),
    "grinder_puff":   (280, -9.0, -27.5),
    "grinder_empty":  (1500, -14.0, -29.4),
    "brewer_start":   (300, -3.0, -21.6),
    "brewer_run":     (2500, -7.0, -20.0),
    "brewer_loop":    (1000, -9.0, -20.0),
    "brewer_empty":   (2500, -14.0, -24.9),
}

LOOPS = ("roaster_run", "grinder_loop", "brewer_run", "brewer_loop")


def read(path):
    with wave.open(path, "rb") as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    assert sw == 2, "只支持 16 bit"
    n = len(raw) // 2
    x = [b[0] | (b[1] << 8) for b in zip(raw[0::2], raw[1::2])]
    x = [v - 65536 if v >= 32768 else v for v in x]
    return sr, ch, x


def db(v):
    return 20 * math.log10(v) if v > 0 else -999.0


def main():
    errs = []
    files = sorted(os.listdir(SND))
    print("%-17s %6s %7s %7s %6s  %s" % ("文件", "毫秒", "峰值", "RMS", "接缝", "判定"))
    seen = set()
    for n in files:
        if not n.endswith(".wav"):
            continue
        key = n[:-4]
        seen.add(key)
        if key not in EXPECT:
            errs.append("%s: 表里没有这个文件（多出来的？）" % n)
            continue
        exp_ms, exp_pk, exp_rms = EXPECT[key]
        sr, ch, x = read(os.path.join(SND, n))
        if sr != SR:
            errs.append("%s: 采样率 %d ≠ %d" % (n, sr, SR))
        if ch != 1:
            errs.append("%s: 声道 %d ≠ 1" % (n, ch))
        ms = len(x) * 1000.0 / sr
        pk = db(max(abs(v) for v in x) / 32768.0)
        rms = db(math.sqrt(sum(v * v for v in x) / len(x)) / 32768.0)
        if abs(ms - exp_ms) > 1.0:
            errs.append("%s: 时长 %.1f ms ≠ %d ms" % (n, ms, exp_ms))
        if abs(pk - exp_pk) > PEAK_TOL:
            errs.append("%s: 峰值 %.2f ≠ %.1f dBFS" % (n, pk, exp_pk))
        if abs(rms - exp_rms) > RMS_TOL:
            errs.append("%s: RMS %.2f ≠ %.1f dBFS" % (n, rms, exp_rms))
        if pk > -3.0 + 1e-6:
            errs.append("%s: 峰值 %.2f 高于 -3.0 dBFS 上限" % (n, pk))
        seam = ""
        if key in LOOPS:
            jump = abs(x[0] - x[-1]) / 32768.0
            steps = sorted(abs(x[i + 1] - x[i]) / 32768.0 for i in range(len(x) - 1))
            pct = 100.0 * sum(1 for s in steps if s < jump) / len(steps)
            seam = "%.1f%%" % pct
            if pct > SEAM_MAX_PCT:
                errs.append("%s: 接缝跳变 %.4f 在 %.1f 百分位，超过 %.0f%%"
                            % (n, jump, pct, SEAM_MAX_PCT))
        print("%-17s %6.0f %7.2f %7.2f %6s  ok" % (n, ms, pk, rms, seam))

    for key in sorted(set(EXPECT) - seen):
        errs.append("%s.wav 缺失" % key)
    if len(seen) != 17:
        errs.append("文件数 %d ≠ 17" % len(seen))

    print()
    if errs:
        for e in errs:
            print("FAIL", e)
        return 1
    print("17/17 全部通过（%d 字节）" % sum(
        os.path.getsize(os.path.join(SND, k + ".wav")) for k in EXPECT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
