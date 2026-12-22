"""Quick looks: a few pictures of each beat in one contact sheet, without rendering the whole clip.

    python tools/peek.py clips/<name> --segs 0,4,7 [--at 0.05,0.5,0.95] [--res 270x480] [--samples 8] [--jobs 3] [--out peek.jpg]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--segs", required=True)
ap.add_argument("--at", default="0.05,0.5,0.95")
ap.add_argument("--res", default="270x480")
ap.add_argument("--samples", default="8")
ap.add_argument("--jobs", type=int, default=3)
ap.add_argument("--quality", default="preview")
ap.add_argument("--out", default=None)
a = ap.parse_args()
sys.path.insert(0, HERE)
import plan_story  # noqa: E402

clip = os.path.abspath(a.clip)
plan = plan_story.Plan(clip)
segs = [int(s) for s in a.segs.split(",")]


def one(i):
    b = plan.p["beats"][i]
    n = plan_story.frames_of(b["_t0"], b["_t1"])
    n = n[1] - n[0]
    fr = sorted({max(1, min(n, round(1 + float(q) * (n - 1)))) for q in a.at.split(",")})
    out = os.path.join(clip, "peek", str(i))
    shutil.rmtree(out, ignore_errors=True)
    r = subprocess.run([sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--frames", ",".join(map(str, fr)),
                        "--sheet-only", "--res", a.res, "--samples", a.samples, "--quality", a.quality, "--fps", str(plan_story.FPS), "--out", out],
                       env=dict(os.environ, SEG=str(i)), capture_output=True, text=True)
    fs = [os.path.join(out, "frames", "%04d.png" % f) for f in fr]
    if not all(os.path.isfile(f) for f in fs):
        print("beat", i, "failed:", (r.stdout + r.stderr)[-1500:])
        return i, []
    return i, fs


with ThreadPoolExecutor(a.jobs) as ex:
    res = list(ex.map(one, segs))
w, h = map(int, a.res.split("x"))
cells = [(i, f) for i, fs in res for f in fs]
if not cells:
    sys.exit(1)
cols = min(8, len(cells))
sheet = Image.new("RGB", (cols * w, ((len(cells) - 1) // cols + 1) * h))
for k, (i, f) in enumerate(cells):
    im = Image.open(f).convert("RGB")
    ImageDraw.Draw(im).text((6, 4), "beat %d  %s" % (i, os.path.basename(f)[:4]), fill="#ffffff")
    sheet.paste(im, (k % cols * w, k // cols * h))
out = a.out or os.path.join(clip, "peek.jpg")
sheet.save(out, quality=88)
print("saved", out)
