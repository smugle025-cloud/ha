"""Adds scary pauses to the finished voice (audio/vo.wav + timings.json). Run once after `make_video.py voice hollow`."""
import json
import re
import wave

PAUSES = [("Last winter,", 0.35), ("And it was wearing", 0.45), ("Something scratched", 0.35), ("I had one match", 0.25),
          ("The scratching stopped.", 0.35), ("Forty-one.", 0.55), ("And then, the last", 0.6)]
TAIL = 1.7
t = json.load(open("timings.json"))
if t.get("paused"):
    raise SystemExit("already done")
w = wave.open("audio/vo.wav")
p, data = w.getparams(), w.readframes(w.getnframes())
w.close()
bs = p.sampwidth * p.nchannels
words = t["words"]
cuts = []
for phrase, d in PAUSES:
    ph = phrase.split()
    i = next(i for i in range(len(words)) if words[i:i + len(ph)] == ph)
    cuts.append((i, max(0.0, t["times"][i][0] - 0.04), d))
out, last, sh, k = b"", 0, 0.0, 0
times = [list(x) for x in t["times"]]
for i, at, d in cuts:
    n = int(at * p.framerate) * bs
    out += data[last:n] + b"\0" * (int(d * p.framerate) * bs)
    last = n
    for j in range(i, len(times)):
        times[j] = [times[j][0] + d, times[j][1] + d]
out += data[last:] + b"\0" * (int(TAIL * p.framerate) * bs)
w = wave.open("audio/vo.wav", "wb")
w.setparams(p)
w.writeframes(out)
w.close()
t["times"], t["paused"] = [[round(a, 3), round(b, 3)] for a, b in times], True
t["duration"] = round(len(out) / bs / p.framerate, 3)
json.dump(t, open("timings.json", "w"))
print("now", t["duration"], "seconds")
