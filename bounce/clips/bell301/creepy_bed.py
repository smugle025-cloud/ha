# Makes an original creepy horror bed: low drone, slow heartbeat-ish pulse, a detuned music-box melody in A minor.
import sys, wave, numpy as np
SR = 48000; D = float(sys.argv[2]); n = int(D * SR); t = np.arange(n) / SR
rs = np.random.RandomState(3)
out = np.zeros(n)
for f, g in ((55.0, 0.30), (55.4, 0.25), (82.4, 0.12), (110.2, 0.06)):            # drone
    out += g * np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * 0.07 * t))
out *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t) ** 2
wind = np.convolve(rs.randn(n), np.ones(400) / 400, 'same')                        # wind hiss
out += wind * 2.2 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * t + 1))
def pluck(f, d=1.6):
    tt = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.01 * tt) + 0.15 * np.sin(2 * np.pi * f * 3.98 * tt)) * np.exp(-tt * 3.2) * np.minimum(1, tt / 0.002)
mel = [880.0, 1046.5, 987.8, 880.0, 659.3, 698.5, 659.3, 622.3]                    # A minor, a little off
beat = 0.62
k = 0
while k * beat < D:
    f = mel[k % len(mel)] * (1 + 0.004 * np.sin(k))
    i = int(k * beat * SR); x = pluck(f) * 0.16; m = min(len(x), n - i)
    if m > 0: out[i:i + m] += x[:m]
    k += 1
for k in range(int(D / 1.6)):                                                      # slow low thump
    i = int((k * 1.6 + 0.4) * SR); tt = np.arange(int(0.3 * SR)) / SR
    x = np.sin(2 * np.pi * (60 * np.exp(-tt * 9) + 38) * tt) * np.exp(-tt * 14) * 0.5
    m = min(len(x), n - i)
    if m > 0: out[i:i + m] += x[:m]
out = out / np.max(np.abs(out)) * 0.8
w = wave.open(sys.argv[1], 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
