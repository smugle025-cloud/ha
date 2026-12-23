"""Finishes the voice: scary pauses, and a deep echo on the Ho Ho Ho. Run once after `make_video.py voice not_santa`.
Works on audio/vo.wav + timings.json (keeps the untouched voice in audio/vo_nopause.wav)."""
import json
import shutil
import wave

import numpy as np
from scipy.signal import butter, sosfilt

EVERY = 0.15                                       # after every sentence
EXTRA = {"In the morning,": 0.2, "The grown-ups say": 0.3, "So every Christmas": 0.15, "We were halfway": 0.45, "Waffles. My": 0.45, "My dog.": 0.2, "So I ran": 0.3,
         "But the snow": 0.2, "Now it was": 0.35, "And I only": 0.35, "Never let": 0.35, "Then a van": 0.7, "Two men": 0.35, "Twig and Mudge. The": 0.2,
         "The worst": 0.35, "I had ten": 0.5, "Twig came": 0.5, "But the rug": 0.35, "Mudge came": 1.1, "But I had": 0.35, "So they ran": 1.2, "Big mistake.": 0.35,
         "Waffles pulled": 0.35, "A snowball": 0.55, "Five minutes": 0.9, "I won.": 0.5, "But Twig wasn't": 0.5, "He was shaking.": 0.15, '"Kid," he': 0.45,
         'We\'re hiding."': 0.35, '"Hiding from': 0.5, "Mudge stared": 0.35, '"Please tell': 0.3, "It wasn't.": 0.7, "Waffles started": 0.9, "Something heavy": 1.0,
         "Ho. Ho. Ho.": 1.2, "Ho. Ho. A": 0.5, "Ho. A big": 0.5, "A big black": 1.2, "Then another. Then": 0.6, "Then another. Santa": 0.5, "Santa only": 0.9}
TAIL = 2.4
t = json.load(open("timings.json"))
if t.get("paused"):
    raise SystemExit("already done")
shutil.copy("audio/vo.wav", "audio/vo_nopause.wav")
w = wave.open("audio/vo.wav")
p = w.getparams()
x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
w.close()
assert p.nchannels == 1
SR, words, times = p.framerate, t["words"], [list(a) for a in t["times"]]


def find(phrase):
    ph = phrase.split()
    return next(i for i in range(len(words)) if words[i:i + len(ph)] == ph)


# the voice on the roof: very low, with an echo
a, b = find("Ho. Ho. Ho."), find("A big black")
s0, s1 = int((times[a][0] - 0.03) * SR), int((times[b][0] - 0.05) * SR)
seg = x[s0:s1].copy()
n = 1024
hop = n // 4
win = np.hanning(n)


def pitch(y, k):
    """Lower the pitch by k (<1), same length: resample, then overlap-add stretch back."""
    r = np.interp(np.arange(0, len(y) - 1, k), np.arange(len(y)), y)            # longer and lower
    out, nrm = np.zeros(len(y) + n), np.zeros(len(y) + n)
    pos = 0
    prev = None
    while pos < len(y):
        c = int(pos / len(y) * (len(r) - n - 400)) if len(r) > n + 400 else 0
        best = c
        if prev is not None:                                                     # line the waves up (WSOLA)
            ref = r[prev + hop:prev + hop + n] if prev + hop + n < len(r) else None
            if ref is not None:
                off = range(max(0, c - 300), min(len(r) - n, c + 300), 6)
                best = max(off, key=lambda o: float(np.dot(r[o:o + n], ref)))
        out[pos:pos + n] += r[best:best + n] * win
        nrm[pos:pos + n] += win
        prev = best
        pos += hop
    return (out / np.maximum(nrm, 0.1))[:len(y)]


low = pitch(seg, 0.62)
low2 = pitch(seg, 0.46)
y = 0.95 * low + 0.75 * low2 + 0.06 * seg
y = sosfilt(butter(2, 5200, "lowpass", fs=SR, output="sos"), y)
for d, g in ((0.09, 0.34), (0.17, 0.24), (0.29, 0.15)):
    k = int(d * SR)
    y[k:] += g * y[:-k]
y *= np.sqrt((seg ** 2).mean() / ((y ** 2).mean() + 1e-12)) * 1.05
f = int(0.01 * SR)
y[:f] *= np.linspace(0, 1, f)
y[-f:] *= np.linspace(1, 0, f)
x[s0:s1] = np.clip(y, -0.98, 0.98)

gaps = {}
for i in range(1, len(words)):
    if words[i - 1][-1] in ".?!":
        gaps[i] = EVERY
for ph, d in EXTRA.items():
    i = find(ph)
    gaps[i] = gaps.get(i, 0) + d
out, last, new = [], 0, [list(a) for a in times]
for i in sorted(gaps):
    at = int(max(times[i - 1][1], times[i][0] - 0.05) * SR)
    out += [x[last:at], np.zeros(int(gaps[i] * SR))]
    last = at
    for j in range(i, len(new)):
        new[j] = [new[j][0] + gaps[i], new[j][1] + gaps[i]]
out += [x[last:], np.zeros(int(TAIL * SR))]
x = np.concatenate(out)
w = wave.open("audio/vo.wav", "wb")
w.setparams(p)
w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
w.close()
t["times"], t["paused"], t["duration"] = [[round(a, 3), round(b, 3)] for a, b in new], True, round(len(x) / SR, 3)
json.dump(t, open("timings.json", "w"))
print("now", t["duration"], "seconds")
