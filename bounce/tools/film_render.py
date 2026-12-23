"""Draws the scenes of a film-look clip in batches that can be stopped and carried on.

    python tools/film_render.py clips/<name> [--segs 0-47] [--res 720x1280] [--samples 6] [--jobs 2] [--minutes 100]

Finished scenes are skipped as long as nothing about them changed (the baked scene is compared), so running it again
carries on where it stopped. No new scene is started after --minutes. Then: tools/story_render.py --only-post.
"""
import argparse
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import plan_story  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--segs", default=None)
ap.add_argument("--res", default="720x1280")
ap.add_argument("--samples", default="6")
ap.add_argument("--quality", default="film")
ap.add_argument("--jobs", type=int, default=2)
ap.add_argument("--minutes", type=float, default=100)
a = ap.parse_args()
clip = os.path.abspath(a.clip)
plan = plan_story.Plan(clip)
beats = plan.p["beats"]
segs = list(range(len(beats)))
if a.segs:
    segs = [q for s in a.segs.split(",") for q in (range(int(s.split("-")[0]), int(s.split("-")[-1]) + 1))]
t_start = time.time()


def samples(i):                              # a beat can ask for more: "samples": 14
    return str(beats[i].get("samples", a.samples))


def stamp(i):
    b = {k: v for k, v in beats[i].items() if not k.startswith("_")}
    n = plan_story.frames_of(beats[i]["_t0"], beats[i]["_t1"])
    key = json.dumps([b, n[1] - n[0], a.res, samples(i), a.quality, plan.p.get("cast")], sort_keys=True, default=str)
    return hashlib.md5(key.encode()).hexdigest(), n[1] - n[0]


def one(i):
    key, n = stamp(i)
    out = os.path.join(clip, "segs", str(i))
    sp = os.path.join(out, "film.stamp")
    if os.path.exists(sp) and open(sp).read() == key and len(glob.glob(out + "/frames/*.png")) == n:
        return "skip"
    if time.time() - t_start > a.minutes * 60:
        return "later"
    t0 = time.time()
    part = os.path.join(out, "film.part")       # a scene stopped halfway: keep its pictures, draw only the missing ones
    have = 0
    if os.path.exists(part) and open(part).read() == key:
        while os.path.exists(out + "/frames/%04d.png" % (have + 1)):
            have += 1
        have = max(0, min(have, n) - 1)          # the last one may be half written: draw it again
    if not have:
        shutil.rmtree(out, ignore_errors=True)
        os.makedirs(out)
        open(part, "w").write(key)
    r = subprocess.run([sys.executable, os.path.join(B, "run.py"), os.path.join(clip, "story.py"), "--fps", str(plan_story.FPS), "--res", a.res,
                        "--samples", samples(i), "--quality", a.quality, "--sheet-only", "--out", out]
                       + (["--frames", "%d-%d" % (have + 1, n)] if have else []),
                       env=dict(os.environ, SEG=str(i)), capture_output=True, text=True)
    got = len(glob.glob(out + "/frames/*.png"))
    if got != n:
        print("scene %d FAILED (%d of %d pictures)" % (i, got, n), (r.stdout + r.stderr)[-1200:], flush=True)
        return "failed"
    open(sp, "w").write(key)
    os.remove(part)
    s = time.time() - t0
    print("scene %d done: %d pictures, %.0f s (%.1f s each)" % (i, n - have, s, s / (n - have)), flush=True)
    return "ok"


with ThreadPoolExecutor(a.jobs) as ex:
    res = list(ex.map(one, segs))
left = sum(stamp(i)[1] for i, r in zip(segs, res) if r in ("later", "failed"))
print("done %d, skipped %d, failed %d, still to do %d (%d pictures), %.0f min" % (
    res.count("ok"), res.count("skip"), res.count("failed"), res.count("later"), left, (time.time() - t_start) / 60))
