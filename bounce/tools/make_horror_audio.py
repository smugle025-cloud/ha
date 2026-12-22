"""Horror sounds made from scratch with numpy (nothing sampled, nothing copyrighted).

    python tools/make_horror_audio.py                    effects -> assets/sfx: giant_step, giant_creak, giant_breath,
                                                         match_strike, sting_low, claw_scratch
    python tools/make_horror_audio.py clips/<name> 37    a dark drone score, 37 s -> clips/<name>/audio/music.wav
"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(HERE, "..", "..", "assets", "sfx")
R = np.random.default_rng(41)


def save(path, x, peak=0.89):
    x = np.asarray(x, float)
    x = x / (np.abs(x).max() + 1e-9) * peak
    n = min(len(x) // 2, 400)
    e = np.linspace(0, 1, n)
    x[:n] = (x[:n].T * e).T
    x[-n:] = (x[-n:].T * e[::-1]).T
    w = wave.open(path, "wb")
    w.setparams((1 if x.ndim == 1 else 2, 2, SR, 0, "NONE", ""))
    w.writeframes((x * 32767).astype("<i2").tobytes())
    w.close()
    print("made", os.path.relpath(path))


def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return R.standard_normal(int(d * SR))
def flt(x, lo, hi, kind="bandpass", o=2): return sosfilt(butter(o, [lo, hi] if kind == "bandpass" else (lo or hi), kind, fs=SR, output="sos"), x, axis=0)
def low(x, f, o=2): return flt(x, None, f, "lowpass", o)


def room(x, d=1.6, mix=0.35, dark=1800):
    n = int(d * SR)
    ir = low(R.standard_normal(n) * np.exp(-np.arange(n) / SR * 5.5 / d), dark)
    ir /= np.sqrt((ir ** 2).sum())
    m = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)
    out = np.zeros(m)
    out[:len(x)] = x
    return out + mix * y


def step():
    t = T(1.1)
    f = 34 + 52 * np.exp(-t * 16)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.6)
    x += 0.55 * np.tanh(3 * x)
    x += 0.35 * low(noise(1.1), 260) * np.exp(-t * 11) * 6
    x += 0.10 * flt(noise(1.1), 900, 3800) * np.exp(-t * 26) * 4                     # gravel
    return room(x, 1.4, 0.3, 500)


def creak(d=1.2, f0=95, f1=62):
    """Stick-slip wood: a slowing pulse train through woody resonances."""
    t = T(d)
    f = (f0 + (f1 - f0) * t / d) * (1 + 0.16 * np.sin(2 * np.pi * 2.3 * t) + 0.05 * low(noise(d), 12) * 40)
    ph = np.cumsum(np.abs(f)) / SR
    p = np.diff(np.floor(ph), prepend=0) * R.uniform(0.4, 1, len(t))
    x = sum(g * flt(p, c * 0.94, c * 1.06) for c, g in ((310, 1), (540, .8), (930, .6), (1650, .35), (2600, .16)))
    return room(x * np.sin(np.pi * t / d) ** 0.6, 1.2, 0.3)


def breath():
    t = T(1.9)
    e = np.sin(np.pi * np.clip(t / 1.9, 0, 1)) ** 1.5
    n = noise(1.9)
    x = flt(n, 140, 420) + 0.5 * flt(n, 500, 900)
    sub = np.sin(2 * np.pi * np.cumsum(47 + 7 * np.sin(2 * np.pi * 0.6 * t)) / SR)
    gr = np.sign(np.sin(2 * np.pi * np.cumsum(31 + 5 * low(noise(1.9), 6) * 30) / SR))
    x = x * (0.6 + 0.4 * gr) + 0.5 * sub + 0.25 * low(gr, 220)
    return room(np.tanh(1.5 * x * e), 1.5, 0.35, 900)


def match():
    t = T(0.95)
    n = noise(0.95)
    scr = flt(n, 2200, 7500) * (t < 0.16) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 60 * t)))
    fl = flt(n, 500, 5200) * np.clip((t - 0.15) / 0.03, 0, 1) * (np.exp(-np.maximum(0, t - 0.18) * 7) + 0.10 * np.exp(-t * 1.6))
    return scr * 0.8 + fl * 1.3


def claw():
    d = 0.62
    t = T(d)
    n = noise(d)
    x = sum(flt(n, c, c * 1.12) * g for c, g in ((820, 1.0), (1500, .9), (2700, .7), (4300, .4)))
    x *= (0.35 + 0.65 * np.abs(np.sin(2 * np.pi * (34 - 14 * t) * t))) * np.minimum(1, t / 0.03) * np.exp(-t * 2.2)
    return room(x + 0.4 * creak(d, 160, 110)[:len(x)], 0.5, 0.2)


def sting():
    t = T(2.2)
    x = np.sin(2 * np.pi * np.cumsum(29 + 40 * np.exp(-t * 7)) / SR) * np.exp(-t * 1.7) * 1.4
    for f in (110, 116.5, 155.6, 164.8, 220 * 1.06, 311.1):
        ph = 2 * np.pi * f * t * (1 + 0.0009 * np.sin(2 * np.pi * 5.1 * t + f))
        x += 0.13 * sum(np.sin(k * ph + k) / k for k in range(1, 9)) * np.exp(-t * 1.9) * np.minimum(1, t / 0.012)
    return room(np.tanh(x), 1.8, 0.35, 2600)


def drone(sec):
    t = T(sec)
    n = len(t)

    def pad(f, a, det=0.35):
        out = np.zeros((n, 2))
        for c in range(2):
            for q in (-det, 0, det):
                ph = 2 * np.pi * (f + q * (1 if c else -1)) * t + R.uniform(0, 6.28)
                out[:, c] += sum(np.sin(k * ph) / k ** 1.5 for k in range(1, 7))
        return out * a

    def env(*pts): return np.interp(t, [p[0] * sec for p in pts], [p[1] for p in pts])[:, None]
    lfo = (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t))[:, None]
    x = pad(36.7, 0.50) * lfo + pad(55.0, 0.26, .2)                                   # low D and A
    x += pad(73.4, 0.12) * env((0, .6), (.35, .5), (.42, 1), (.60, 1), (.66, .3), (1, .8))
    x += pad(77.8, 0.13) * env((0, 0), (.42, 0), (.58, 1), (.64, 0), (.82, 0), (.9, 1), (1, 1))      # the wrong note beside it
    x += low(pad(293.7, 0.035, 1.2), 1500) * env((0, .7), (.2, .3), (.26, 1), (.34, .9), (.44, .2), (.62, .5), (.75, .9), (1, .2))
    x += low(pad(311.1, 0.045, 1.5), 1700) * env((0, 0), (.44, 0), (.6, 1), (.65, 0), (.8, 0), (.92, 1), (1, 1))
    wind = np.stack([flt(noise(sec), 170, 620) for _ in range(2)], 1)
    x += wind * 0.16 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.083 * t + 1))[:, None]
    bell = np.zeros((n, 2))                                                          # far, slow music-box notes
    for k, (at, f) in enumerate(((.02, 587.3), (.10, 622.3), (.24, 587.3), (.31, 440.0), (.40, 466.2), (.71, 587.3), (.77, 698.5), (.84, 622.3))):
        i = int(at * sec * SR)
        m = min(n - i, int(4 * SR))
        s = np.arange(m) / SR
        b = (np.sin(2 * np.pi * f * s) + 0.35 * np.sin(2 * np.pi * f * 2.76 * s) * np.exp(-s * 3)) * np.exp(-s * 1.5)
        bell[i:i + m, k % 2] += b
        bell[i:i + m, 1 - k % 2] += 0.5 * b
    x += np.stack([room(bell[:, c], 2.5, 0.8, 2500)[:n] for c in range(2)], 1) * 0.17
    beat = np.zeros(n)                                                               # heartbeat in the scary middle and the end
    for a, b, gap in ((.50, .67, 0.72), (.85, .955, 0.62)):
        u = a * sec
        while u < b * sec:
            for o, g in ((0, 1.0), (0.2, 0.7)):
                i = int((u + o) * SR)
                m = min(n - i, int(.3 * SR))
                s = np.arange(m) / SR
                beat[i:i + m] += g * np.sin(2 * np.pi * (48 * s + 1.1 * (1 - np.exp(-s * 30)))) * np.exp(-s * 15)
            u += gap
    x += beat[:, None] * 0.9
    return np.tanh(x * 0.8)


if __name__ == "__main__":
    if len(sys.argv) > 2:
        os.makedirs(os.path.join(sys.argv[1], "audio"), exist_ok=True)
        save(os.path.join(sys.argv[1], "audio", "music.wav"), drone(float(sys.argv[2])), 0.8)
    else:
        for nm, fs in (("giant_step", [step] * 3), ("giant_creak", [creak, lambda: creak(1.5, 80, 48)]), ("giant_breath", [breath]),
                       ("match_strike", [match]), ("claw_scratch", [claw] * 3), ("sting_low", [sting])):
            for i, f in enumerate(fs):
                save(os.path.join(SFX, "%s_%d.wav" % (nm, i)), f())
