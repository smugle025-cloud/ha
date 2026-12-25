"""Splash and muddy squelch sounds, made from noise and sine waves (no samples). Writes assets/sfx/splash_*.wav, squelch_*.wav.
python tools/make_splash_audio.py"""
import os
import wave

import numpy as np
from scipy.signal import butter, sosfilt

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "sfx")
SR = 48000


def bp(x, a, b):
    return sosfilt(butter(2, [a, b], "bandpass", fs=SR, output="sos"), x)


def save(n, x):
    w = wave.open(os.path.join(LIB, n + ".wav"), "wb")
    w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
    w.writeframes((x / np.abs(x).max() * 0.85 * 32767).astype("<i2").tobytes())
    w.close()


for i in range(3):
    r, L = np.random.default_rng(i), int(1.5 * SR)
    t = np.arange(L) / SR
    hit = bp(r.normal(size=L), 300, 3800) * np.exp(-t * 9) * (1 - np.exp(-t * 400))
    thump = np.sin(2 * np.pi * (95 * t - 38 * t * t)) * np.exp(-t * 13) * 0.5
    drops = np.zeros(L)
    for _ in range(46):                                      # falling drops: short rising "plip"s
        a, f, d = r.uniform(0.10, 1.0) ** 1.2, r.uniform(500, 1900), r.uniform(.02, .06)
        k = int(a * SR)
        u = np.arange(min(int(d * SR * 2), L - k)) / SR
        drops[k:k + len(u)] += np.sin(2 * np.pi * (f * u + f * 3.5 * u * u)) * np.exp(-u / d * 4) * r.uniform(.03, .13) * np.exp(-a * 1.2)
    spray = bp(r.normal(size=L), 1800, 7500) * np.exp(-((t - .16) / .16) ** 2) * 0.10
    save("splash_%d" % i, hit / np.abs(hit).max() * 0.8 + thump + drops + spray)
for i in range(2):
    r, L = np.random.default_rng(20 + i), int(0.7 * SR)
    t = np.arange(L) / SR
    x = bp(r.normal(size=L), 120, 1100) * np.exp(-t * 8) * (0.55 + 0.45 * np.sin(2 * np.pi * (26 + 8 * i) * t + 3 * np.sin(9 * t)))
    save("squelch_%d" % i, x / np.abs(x).max() + 0.7 * np.sin(2 * np.pi * (120 * t - 60 * t * t)) * np.exp(-t * 11))
