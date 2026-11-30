# -*- coding: utf-8 -*-
"""生成一段轻柔的背景音乐（纯 numpy 合成，无版权问题）。

结构：每小节一个和弦的柔和 pad（左右声道轻微失谐）+ 低音 + 拨弦琶音，琶音带乒乓延迟。
进行：Fmaj9 → Em7 → Dm9 → Cmaj7，66 BPM。
"""
import json
import os
import sys
import wave

import numpy as np
from scipy.signal import lfilter

SR = 48000
BPM = 66.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
CHORDS = [
    (41, [53, 57, 60, 64, 67]),  # Fmaj9
    (40, [52, 55, 59, 62]),      # Em7
    (38, [50, 53, 57, 60, 64]),  # Dm9
    (36, [48, 52, 55, 59]),      # Cmaj7
]
PATTERN = [0, 2, 1, 3, 2, 4, 1, 3]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(buf, start, sig):
    i0 = int(round(start * SR))
    if i0 >= len(buf):
        return
    n = min(len(sig), len(buf) - i0)
    buf[i0:i0 + n] += sig[:n]


def cosrise(n, m):
    e = np.ones(n)
    m = min(m, n)
    if m > 1:
        e[:m] = 0.5 - 0.5 * np.cos(np.pi * np.arange(m) / (m - 1))
    return e


def cosfall(n, m):
    e = np.ones(n)
    m = min(m, n)
    if m > 1:
        e[-m:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(m) / (m - 1))
    return e


def lowpass(x, cutoff):
    a = 1.0 - np.exp(-2 * np.pi * cutoff / SR)
    return lfilter([a], [1.0, -(1.0 - a)], x).astype(np.float32)


def synth(total):
    n = int(round(total * SR))
    padL, padR, bass, plL, plR = (np.zeros(n, dtype=np.float64) for _ in range(5))
    rng = np.random.default_rng(7)
    nbars = int(np.ceil(n / SR / BAR))
    rel = 1.5
    for b in range(nbars):
        root, tones = CHORDS[b % 4]
        t0 = b * BAR
        m = int((BAR + rel) * SR)
        tt = np.arange(m) / SR
        env = cosrise(m, int(0.9 * SR)) * cosfall(m, int(rel * SR))
        for k, midi in enumerate(tones):
            f = hz(midi)
            amp = 0.045 * (1.0 if k == 0 else 0.85)
            for det, buf in ((0.9985, padL), (1.0015, padR)):
                fd = f * det
                w = (np.sin(2 * np.pi * fd * tt) + 0.20 * np.sin(4 * np.pi * fd * tt)
                     + 0.05 * np.sin(6 * np.pi * fd * tt))
                add(buf, t0, amp * env * w)
        mb = int(BEAT * 3.6 * SR)
        tb = np.arange(mb) / SR
        fb = hz(root)
        eb = cosrise(mb, int(0.04 * SR)) * np.exp(-tb / 2.2) * cosfall(mb, int(0.25 * SR))
        add(bass, t0, 0.11 * eb * (np.sin(2 * np.pi * fb * tb) + 0.18 * np.sin(4 * np.pi * fb * tb)))
        nt = len(tones)
        for j, idx in enumerate(PATTERN):
            midi = tones[idx % nt] + 12
            ts = t0 + j * BEAT / 2 + float(rng.normal(0, 0.005))
            amp = 0.085 * (0.7 + 0.6 * rng.random()) * (1.0 if j % 2 == 0 else 0.75)
            mp = int(1.6 * SR)
            tp = np.arange(mp) / SR
            fp = hz(midi)
            w = (np.sin(2 * np.pi * fp * tp) + 0.25 * np.sin(4 * np.pi * fp * tp) * np.exp(-tp * 3)
                 + 0.08 * np.sin(6 * np.pi * fp * tp) * np.exp(-tp * 6))
            ep = cosrise(mp, int(0.006 * SR)) * np.exp(-tp / 0.55)
            pan = 0.5 + 0.25 * np.sin(j * 1.3 + b * 0.7)
            add(plL, ts, amp * ep * w * np.sqrt(1 - pan))
            add(plR, ts, amp * ep * w * np.sqrt(pan))

    def shift(x, k):
        y = np.zeros_like(x)
        if k < len(x):
            y[k:] = x[:-k]
        return y

    d = int(BEAT * 0.75 * SR)
    dl = 0.34 * shift(plR, d) + 0.12 * shift(plL, 2 * d) + 0.04 * shift(plR, 3 * d)
    dr = 0.34 * shift(plL, d) + 0.12 * shift(plR, 2 * d) + 0.04 * shift(plL, 3 * d)
    left = lowpass(padL + bass + plL + dl, 5200.0)
    right = lowpass(padR + bass + plR + dr, 5200.0)
    fi = int(2.5 * SR)
    fo = int(min(4.5, total / 4) * SR)
    env = np.ones(n)
    env[:fi] = np.linspace(0, 1, fi)
    env[-fo:] = np.linspace(1, 0, fo) ** 1.5
    left *= env
    right *= env
    peak = max(float(np.abs(left).max()), float(np.abs(right).max()), 1e-9)
    return left / peak * 0.6, right / peak * 0.6


def write_stereo(path, left, right):
    pcm = (np.clip(np.stack([left, right], axis=1), -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def run(episode_dir):
    """按这一期的总时长生成背景音乐，写到 build/music.wav。"""
    info = json.load(open(os.path.join(episode_dir, "build", "beat_starts.json"), encoding="utf-8"))
    total = float(info["total"])
    left, right = synth(total)
    out = os.path.join(episode_dir, "build", "music.wav")
    write_stereo(out, left, right)
    print(f"music: {total:.1f}s -> {out}")
    return out


if __name__ == "__main__":
    run(sys.argv[1])
