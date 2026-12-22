"""Finishes the voice: scary pauses, and a deep echo on the thing at the door. Run once after `make_video.py voice hollow`.
Works on audio/vo.wav + timings.json (keeps the untouched voice in audio/vo_nopause.wav)."""
import json
import shutil
import wave

import numpy as np
from scipy.signal import butter, sosfilt

EVERY = 0.17                                       # after every sentence
EXTRA = {"Last winter,": 0.25, "And it was wearing": 0.45, "So my grandma": 0.35, "Rule one.": 0.3, "Rule two.": 0.3, "Rule three. Never,": 0.3,
         "Last night,": 0.55, "The floor started": 0.25, "Through the window,": 0.3, "Thirty-seven.": 0.35, "Thirty-eight.": 0.3, "Thirty-nine.": 0.3,
         "Then it stopped,": 0.7, "Something scratched": 0.6, "And then, it knocked.": 0.35, "Let me in,": 1.0, "It is so cold": 0.3, "It was Mister": 0.55,
         "I struck it once.": 0.35, "Nothing. I struck it twice.": 0.3, "I struck it twice.": 0.2, "Nothing. The door": 0.3, "The door creaked": 0.25,
         "I struck it one": 0.6, "The long fingers": 0.35, "We were safe.": 0.45, "My brother fell": 0.3, "Ten.": 0.3, "Forty. Forty-one.": 0.15,
         "Forty-one.": 0.8, "But there are": 0.45, "That's when": 0.4, "When you count": 0.35, "And then, the last": 0.7, "It turned around.": 0.6, "Forty-two.": 0.7}
TAIL = 1.9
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


# the voice at the door: lower, slower-sounding, breathy echo
a, b = find("Let me in,"), find("It was Mister")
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


low = pitch(seg, 0.74)
low2 = pitch(seg, 0.56)
y = 0.95 * low + 0.45 * low2 + 0.18 * seg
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
