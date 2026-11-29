# -*- coding: utf-8 -*-
"""Cut the roast crack samples out of a real fire recording.

Source : refs/audio/fire-1.wav (2.87 s, mono 44.1 kHz, supplied by the user)
Output : mod/Sounds/crack1_a.wav ... crack2_b.wav, roast_done.wav

The recording is a distant fire: 86 % of its energy is below 200 Hz (room
rumble), so every pop is high-passed at 250 Hz before use -- otherwise the
pops sit under a low mush and eat headroom in the game mix.

First crack  : pops found by the envelope detector, 2.1-3.1 kHz centroid,
               used as single / double / triple hits so the runtime
               scheduler does not repeat one identical click.
Second crack : the same pops band-passed to 300-800 Hz and stretched 1.4x,
               which is how the plan describes them (duller, longer decay,
               slightly quieter).

    python scripts\\make_roast_sounds.py
"""
import pathlib
import wave

import numpy as np

HERE = pathlib.Path(__file__).resolve().parents[1]
SRC = HERE / "refs" / "audio" / "fire-1.wav"
OUT = HERE / "mod" / "Sounds"
TARGET_PEAK_DBFS = -3.0


def load(path):
    w = wave.open(str(path), "rb")
    n, sr, ch = w.getnframes(), w.getframerate(), w.getnchannels()
    raw = w.readframes(n)
    w.close()
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def save(path, x, sr):
    path.parent.mkdir(parents=True, exist_ok=True)
    w = wave.open(str(path), "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes((np.clip(x, -1.0, 1.0) * 32767.0).astype("<i2").tobytes())
    w.close()


def biquad(x, sr, kind, fc, q=0.707):
    """RBJ biquad (lowpass / highpass), by hand because scipy is absent."""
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


def stretch(x, factor):
    n = max(1, int(len(x) * factor))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def centroid(seg, sr):
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    fr = np.fft.rfftfreq(len(seg), 1 / sr)
    return float((sp * fr).sum() / (sp.sum() + 1e-12))


def pop(x, sr, t, dur=0.055, pre=0.004, decay=0.016):
    """One pop, gated with a fast exponential tail.

    Without the gate each pop would carry ~50 ms of the recording's fire hiss,
    which turns a clean click into a little puff of noise.
    """
    i0 = max(0, int((t - pre) * sr))
    seg = x[i0:i0 + int(dur * sr)].copy()
    tsec = np.arange(len(seg)) / sr - pre
    seg *= np.where(tsec < 0, 1.0, np.exp(-np.maximum(tsec, 0) / decay))
    fade = min(int(0.004 * sr), len(seg) // 4)
    if fade > 0:
        seg[:fade] *= np.linspace(0, 1, fade)
        seg[-fade:] *= np.linspace(1, 0, fade)
    return seg


def join(pops, gaps, sr):
    total = sum(len(p) for p in pops) + int(sum(gaps) * sr) + int(0.05 * sr)
    buf = np.zeros(total)
    pos = 0
    for i, p in enumerate(pops):
        buf[pos:pos + len(p)] += p
        pos += len(p) + (int(gaps[i] * sr) if i < len(gaps) else 0)
    fade = int(0.015 * sr)
    buf[-fade:] *= np.linspace(1, 0, fade)
    return buf


def normalize(x, dbfs=TARGET_PEAK_DBFS):
    peak = np.abs(x).max()
    return x if peak == 0 else x * (10 ** (dbfs / 20) / peak)


def chime(sr):
    total = int(0.75 * sr)
    buf = np.zeros(total)
    for f, start, amp in [(783.99, 0.00, 0.9), (987.77, 0.13, 0.9), (1318.51, 0.26, 1.0)]:
        i0 = int(start * sr)
        t = np.arange(total - i0) / sr
        env = np.exp(-t * 9.0) * (1 - np.exp(-t * 400.0))
        buf[i0:] += amp * env * (np.sin(2 * np.pi * f * t)
                                 + 0.35 * np.sin(2 * np.pi * f * 2 * t)
                                 + 0.15 * np.sin(2 * np.pi * f * 3 * t))
    return buf


def main():
    x, sr = load(SRC)
    xh = biquad(x, sr, "highpass", 250.0)

    hop = int(0.010 * sr)
    frames = len(xh) // hop
    env = np.array([np.sqrt((xh[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(frames)])
    d = np.diff(env)
    thr = d.std() * 2.0
    onsets = []
    for i in range(1, len(d) - 1):
        if d[i] > thr and d[i] >= d[i - 1] and d[i] >= d[i + 1] and env[i] > env.mean() * 0.5:
            t = i * hop / sr
            if not onsets or t - onsets[-1] > 0.04:
                onsets.append(t)

    bright = []
    for t in onsets:
        seg = xh[int(t * sr):int(t * sr) + int(0.03 * sr)]
        if len(seg) >= 128 and centroid(seg, sr) >= 1500:
            bright.append(t)
    print("pop onsets kept: %d  (%.2f-%.2f s)" % (len(bright), bright[0], bright[-1]))

    def one(t):
        return pop(xh, sr, t)

    def dull(p):
        """Second crack: band-limit to 300-800 Hz and stretch, so it thuds."""
        return stretch(biquad(biquad(p, sr, "highpass", 300.0),
                              sr, "lowpass", 700.0), 1.4)

    recipes = {
        "crack1_a": (join([one(bright[2])], [], sr), -3.0),
        "crack1_b": (join([one(bright[0]), one(bright[4])], [0.045], sr), -3.0),
        "crack1_c": (join([one(bright[5]), one(bright[2]), one(bright[3])],
                          [0.028, 0.055], sr), -3.0),
        "crack2_a": (join([dull(one(bright[0]))], [], sr), -6.0),
        "crack2_b": (join([dull(one(bright[3])), dull(one(bright[1]))], [0.070], sr), -6.0),
    }

    print("\nfile        dur      peak dBFS  centroid Hz")
    for name, (buf, level) in recipes.items():
        buf = normalize(buf, level)
        save(OUT / (name + ".wav"), buf, sr)
        print("%-11s %5.0f ms  %7.1f    %7.0f" % (
            name, len(buf) / sr * 1000, 20 * np.log10(np.abs(buf).max()), centroid(buf, sr)))

    done = normalize(chime(sr), -6.0)
    save(OUT / "roast_done.wav", done, sr)
    print("%-11s %5.0f ms  %7.1f    %7.0f" % (
        "roast_done", len(done) / sr * 1000, 20 * np.log10(np.abs(done).max()),
        centroid(done, sr)))
    print("\nwrote to", OUT)


if __name__ == "__main__":
    main()
