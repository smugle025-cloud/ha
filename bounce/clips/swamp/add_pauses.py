"""Comedy pauses for the voice (every launch needs time to land). Run once after `make_video.py voice swamp`.
Works on audio/vo.wav + timings.json (keeps the untouched voice in audio/vo_nopause.wav)."""
import json
import shutil
import wave

import numpy as np

EVERY, K, TAIL = 0.06, 0.78, 1.5
EXTRA = {"Forever. The": 0.35, "The magic": 0.45, "One look.": 0.15, "Big nose?": 0.3, "Bad haircut?": 0.55, "I'm Bogg.": 0.65, "But here's": 0.95, "The swamp is": 0.3, "Mud baths.": 0.35, "Free mushrooms.": 0.3, "No neighbors.": 0.3,
         "And swamp mud": 0.3, "It's just": 0.55, "He's a": 0.2, "He is not.": 0.25, "Then one": 0.45, "It launched the": 0.35, "It launched a": 0.55, "It even": 0.55, "He landed": 0.40, "By lunch,": 0.65, "They used": 0.4, "They ate": 0.35, "And my house": 0.35,
         "I just": 0.75, "So we": 0.35, "Pickles went": 0.4, '"Hello. I\'m': 0.35, '"Ugly!" Boing. Nobody': 0.35, "Nobody launches": 0.75, "The mirror laughed.": 0.4, '"You again?': 0.45, "You're the": 0.1, "And that's": 0.35, "The mirror had": 0.3,
         "So I held": 0.45, "It hopped": 0.4, '"Ew!': 0.6, "Who is": 0.25, 'Boing. It': 0.25, "It flew": 0.55, "Now nobody": 0.95, "On purpose.": 0.3, "The king does": 0.35, "The baker makes": 0.5, "And Pickles finally": 0.3, "Still a": 0.7, "Even the": 0.35,
         "It says": 0.2, "It's the": 0.4, "I still": 0.7}
t = json.load(open("timings.json"))
if t.get("paused"):
    raise SystemExit("already done")
shutil.copy("audio/vo.wav", "audio/vo_nopause.wav")
w = wave.open("audio/vo.wav")
p = w.getparams()
x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
w.close()
SR, words, times = p.framerate, t["words"], [list(a) for a in t["times"]]


def find(phrase):
    ph = phrase.split()
    return next(i for i in range(len(words)) if words[i:i + len(ph)] == ph)


gaps = {i: EVERY for i in range(1, len(words)) if words[i - 1].strip('"')[-1] in ".?!"}
for ph, d in EXTRA.items():
    i = find(ph)
    gaps[i] = gaps.get(i, 0) + d * K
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
