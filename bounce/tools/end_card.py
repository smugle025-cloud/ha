"""End screen: appends a "TO BE CONTINUED... / LIKE & SUBSCRIBE for PART 2" card to a finished video.

    python bounce/tools/end_card.py <in.mp4> <out.mp4> [--music audio/music.wav] [--secs 3.5]
        [--top "TO BE CONTINUED..."] [--mid "PART 2"]

The card is drawn at the video's own size and fps: a dark red vignette, the top line slams in with a shake, then
"PART 2", then a LIKE button and a SUBSCRIBE button pop up one after another (with a click). Sound: the music bed
continues under the card (from where the video ends), with a deep bell hit when it appears, fading out at the end.
"""
import argparse
import json
import math
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
SR = 48000


def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:format=duration", "-of", "json", p],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])


def ease_back(u):
    u = min(max(u, 0.0), 1.0)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def text(d, xy, s, size, fill, stroke=0, sc="#000000", anchor="mm"):
    f = ImageFont.truetype(FONT, max(1, int(size)))
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=int(stroke), stroke_fill=sc)


def button(img, cx, cy, w, h, label, color, s):
    if s <= 0.01:
        return
    W, H = int(w * s), int(h * s)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([cx - W / 2 + 6, cy - H / 2 + 10, cx + W / 2 + 6, cy + H / 2 + 10], radius=H // 2,
                        fill=(0, 0, 0, 150))
    d.rounded_rectangle([cx - W / 2, cy - H / 2, cx + W / 2, cy + H / 2], radius=H // 2, fill=color,
                        outline="#ffffff", width=max(2, int(6 * s)))
    text(d, (cx, cy + 2), label, H * 0.42, "#ffffff", stroke=max(1, int(4 * s)), sc="#00000080")
    img.alpha_composite(layer)


def frame(W, H, t, secs, top, mid):
    k = W / 1080.0
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.45) / (H * 0.6)) ** 2)
    pulse = 0.85 + 0.15 * math.sin(t * 5.0)
    base = np.clip(1.0 - r, 0, 1)[..., None] * np.array([90, 6, 12]) * pulse + np.array([8, 2, 4])
    img = Image.fromarray(base.astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    u = t / 0.35                                                       # top line: slam in + shake
    if u > 0:
        s = 1.0 + 1.4 * (1 - ease_back(u))
        sh = (8 * k * math.sin(t * 90) * max(0.0, 1 - t / 0.6))
        text(d, (W / 2 + sh, H * 0.30), top, 92 * k * s, "#ef4444", stroke=7 * k, sc="#000000")
    if t > 0.45:                                                       # PART 2
        s = ease_back((t - 0.45) / 0.3)
        text(d, (W / 2, H * 0.42), mid, 210 * k * max(s, 0.01), "#ffffff", stroke=10 * k, sc="#7f1d1d")
    if t > 0.85:
        text(d, (W / 2, H * 0.535), "LIKE & SUBSCRIBE", 66 * k, "#fde68a", stroke=5 * k)
        text(d, (W / 2, H * 0.575), "so you don't miss it...", 44 * k, "#e5e7eb", stroke=4 * k)
    button(img, W / 2, H * 0.67, 560 * k, 150 * k, "LIKE", "#2563eb", ease_back((t - 1.1) / 0.3) if t > 1.1 else 0)
    button(img, W / 2, H * 0.78, 700 * k, 150 * k, "SUBSCRIBE", "#dc2626",
           ease_back((t - 1.5) / 0.3) if t > 1.5 else 0)
    fade = min(1.0, t / 0.12)
    out = np.asarray(img.convert("RGB")).astype(float) * fade
    return out.astype(np.uint8)


def audio(path, music, start, secs):
    n = int(secs * SR)
    out = np.zeros(n)
    if music and os.path.exists(music):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % start, "-t", "%.3f" % secs, "-i", music,
                              "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
        m = np.frombuffer(raw, np.int16).astype(float) / 32768
        out[:len(m)] += m[:n] * 0.35
    t = np.arange(n) / SR
    bell = sum(g * np.sin(2 * np.pi * 174.6 * mm * t) * np.exp(-t * kk) for mm, g, kk in
               ((0.5, 0.9, 1.0), (1.0, 1.0, 1.4), (1.19, 0.55, 2.0), (1.5, 0.45, 2.4), (2.0, 0.35, 3.0)))
    out += bell * np.minimum(1, t / 0.003) * 0.3
    for tc in (1.1, 1.5):                                              # button pops
        i = int(tc * SR)
        tt = np.arange(int(0.08 * SR)) / SR
        pop = np.sin(2 * np.pi * (520 * tt + 2600 * tt ** 2)) * np.exp(-tt * 40) * 0.35
        out[i:i + len(pop)] += pop[:max(0, n - i)]
    out *= np.clip((secs - t) / 0.6, 0, 1)
    import wave
    w = wave.open(path, "w")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--music", default=None)
    ap.add_argument("--secs", type=float, default=3.5)
    ap.add_argument("--top", default="TO BE CONTINUED...")
    ap.add_argument("--mid", default="PART 2")
    a = ap.parse_args()
    W, H, fps, dur = probe(a.src)
    tmp = tempfile.mkdtemp()
    card = os.path.join(tmp, "card.mp4")
    wav = os.path.join(tmp, "card.wav")
    audio(wav, a.music, dur, a.secs)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H),
                          "-r", "%g" % fps, "-i", "-", "-i", wav, "-c:v", "libx264", "-crf", "17", "-pix_fmt",
                          "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", card],
                         stdin=subprocess.PIPE)
    for i in range(int(round(a.secs * fps))):
        p.stdin.write(frame(W, H, i / fps, a.secs, a.top, a.mid).tobytes())
    p.stdin.close()
    p.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.src, "-i", card, "-filter_complex",
                    "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                    "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", a.dst], check=True)
    print("end card added -> %s (%.1f s)" % (a.dst, dur + a.secs))


if __name__ == "__main__":
    main()
