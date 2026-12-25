"""Film-quality props (path-traced looks, built with render/filmkit.py). Registered in proplib.BUILDERS; plan props pass
options with "args": {...}. Times in args are segment seconds (plan_story turns "wN" into seconds).

hollow       the Hollow: a 46-stud giant of twisted roots, stolen lanterns glowing inside its ribs, lantern eyes.
             args: move "idle" | "walk" | "still", pace (steps/s), pose [[t, {joint: [rx, ry, rz], ...}], ...], blink [t, ..],
             eyes (strength), ribs (False = no lanterns). Joints: hips torso neck head armL foreL handL (R) thighL shinL (R)
film_lantern the village lantern (hangs from z 0). args: keys [[t, strength 0..1], ...], energy, flicker
coat_tree    a bare tree with a screaming knot face, wearing Mr. Finch's red coat
root_hand    five long root fingers (reaching round a door edge). args: curl [[t, 0..1], ...]
match_stick  hand prop; args: lit (seconds it catches)
"""
import math
import random

import bpy
from mathutils import Vector, noise

import filmkit as K
import sets as S

END = 260      # frames that get animation keys


def _empty(name, loc, parent):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.parent = loc, parent
    e.rotation_mode = "XYZ"
    return e


_MM = {}


def _hm():
    if not _MM:
        _MM.update(
            root=K.film_mat("hl_root", "bark", 3.4, "#a89a8c", 0.75, 0.95, bump=1.6, rough=0.72, spec=0.5, sat=0.75),
            dark=K.film_mat("hl_dark", "bark", 2.4, "#5a5048", 0.9, 0.7, bump=1.4, rough=0.8, sat=0.6),
            tooth=K.film_mat("hl_tooth", "planks", 1.6, "#d9cdb4", 0.6, 1.75, bump=0.8, rough=0.6, sat=0.45),
            moss=S.mat("hl_moss", "#3c4a26", 0.95, 0, 0.1),
            eye=K.glow("hl_eye", "#ff8a1c", 4.5),
            core=K.glow("hl_eye_core", "#ffd98a", 10.0))
    return _MM


def _limb(B, m, L, r0, r1, n=11, seed=1, twist=1.6, twigs=6, over=0.07, moss=3, axis=-1):
    """A limb of twisted roots from the origin along -z (axis=-1) or +z."""
    rng = random.Random(seed)

    def R(t):
        return (r0 + (r1 - r0) * t) * (1 + 0.22 * (abs(2 * t - 1) ** 3))
    N = 13
    B.tube([(0, 0, axis * L * (-over + (1 + 2 * over) * i / 6)) for i in range(7)], [R(i / 6) * 0.72 for i in range(7)], m["dark"], 9)
    for k in range(n):
        a0, tw = 2 * math.pi * k / n + rng.uniform(-.25, .25), twist * rng.uniform(0.5, 1.4) * rng.choice((1, 1, -1))
        w, o = rng.uniform(0.30, 0.58), rng.uniform(0, 99)
        pts, rs = [], []
        for i in range(N):
            t = -over + (1 + 2 * over) * i / (N - 1)
            tc = min(1, max(0, t))
            a = a0 + tw * t + 0.55 * noise.noise((t * 3, o, 0))
            q = R(tc) * (0.78 + 0.32 * noise.noise((t * 4, o, 5)))
            pts.append((q * math.cos(a), q * math.sin(a), axis * L * t))
            rs.append(max(0.03, R(tc) * w * (0.8 + 0.5 * noise.noise((t * 6, o, 9)))))
        B.tube(pts, rs, m["root"], 8)
    for _ in range(twigs):
        t, a = rng.uniform(0.08, 0.95), rng.uniform(0, 6.283)
        r = R(t)
        p = Vector((r * math.cos(a), r * math.sin(a), axis * L * t))
        d = Vector((math.cos(a), math.sin(a), rng.uniform(-0.9, 0.5)))
        ln = rng.uniform(0.7, 2.6) * (0.5 + r0 * 0.6)
        pts = [p * 0.8]
        for i in range(6):
            d = (d + Vector([rng.uniform(-.35, .35) for _ in range(3)])).normalized()
            pts.append(pts[-1] + d * ln / 6)
        B.tube(pts, [0.17 * r0 * (1 - i / 6.5) + 0.02 for i in range(7)], m["root"], 6)
    for _ in range(moss):
        t, a = rng.uniform(0.05, 0.9), rng.uniform(0, 6.283)
        r = R(t) * 1.02
        p = (r * math.cos(a), r * math.sin(a), axis * L * t)
        for _q in range(5):
            ln = rng.uniform(0.6, 2.2)
            x, y = p[0] + rng.uniform(-.3, .3), p[1] + rng.uniform(-.3, .3)
            B.tube([(x, y, p[2]), (x + rng.uniform(-.1, .1), y, p[2] - ln * 0.5), (x + rng.uniform(-.15, .15), y, p[2] - ln)], [0.05, 0.035, 0.01], m["moss"], 4)


def _finger(B, m, base, d, L, r, curl, seed):
    rng = random.Random(seed)
    p, d = Vector(base), Vector(d).normalized()
    ax = Vector((1, 0, 0))
    pts, rs = [p - d * 0.4], [r]
    for i in range(12):
        t = i / 11
        kn = 0.32 * max(0, 1 - abs(t - 0.36) * 9) + 0.26 * max(0, 1 - abs(t - 0.7) * 9)      # knuckles
        d.rotate(__import__("mathutils").Quaternion(ax, math.radians(curl) * (0.4 + 1.6 * (abs(t - .36) < .06 or abs(t - .7) < .06))))
        p = p + d * L / 12 + Vector([rng.uniform(-.04, .04) for _ in range(3)])
        pts.append(p.copy())
        rs.append(max(0.02, r * (1 - t) ** 0.7 * (1 + kn)))
    B.tube(pts, rs, m["root"], 8)
    for k in range(2):
        o = [q + Vector((math.cos(k * 3 + i * .5), math.sin(k * 3 + i * .5), 0)) * rs[i] * 0.7 for i, q in enumerate(pts)]
        B.tube(o, [x * 0.42 + 0.01 for x in rs], m["root"], 5)


def _hand(B, m, s, seed):
    """Hand hanging along -z, palm toward -y... fingers long and pointed."""
    _limb(B, m, 2.4, 0.75, 1.15, 9, seed, 0.8, 2, moss=1)
    for i, x in enumerate((-1.05, -0.38, 0.35, 1.0)):
        _finger(B, m, (x, 0, -2.2), (x * 0.24, 0.1, -1), (6.4, 7.6, 7.3, 6.0)[i], 0.36, 5.0, seed + i)
    _finger(B, m, (s * 1.0, 0.3, -0.9), (s * 0.9, 0.5, -1), 4.6, 0.36, 5.0, seed + 9)


def _antler(B, m, base, d, L, r, rng, lv=0):
    d = Vector(d).normalized()
    pts, rs = [Vector(base)], [r]
    for i in range(9):
        d = (d + Vector((rng.uniform(-.2, .2), rng.uniform(-.2, .2), 0.10))).normalized()
        pts.append(pts[-1] + d * L / 9)
        rs.append(max(0.03, r * (1 - (i + 1) / 9.6)))
    B.tube(pts, rs, m["root"], 7)
    if lv < 2:
        for i in ((2, 4, 6) if lv == 0 else (3, 6)):
            side = Vector((rng.uniform(-1, 1), rng.uniform(-.7, .9), rng.uniform(0.3, 1.0)))
            _antler(B, m, pts[i], d * 0.5 + side, L * rng.uniform(0.36, 0.55), rs[i] * 0.75, rng, lv + 1)


def _sm(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _head(B, m, seed=3):
    """Head like a rotten hollow stump: deep eye pits, a tall gaping mouth of splinters. Faces +y, about 7 tall."""
    rng = random.Random(seed)

    def f(u, v):
        a, e = 2 * math.pi * (u - 0.25), math.pi * (v - 0.5)
        d = Vector((math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), math.sin(e)))
        rad = Vector((2.25, 2.35, 3.7))
        p = Vector((d.x * rad.x, d.y * rad.y, d.z * rad.z))
        if d.z < 0:                                                           # narrow jaw
            p.x *= 1 + 0.30 * d.z
            p.y *= 1 + 0.18 * d.z
        ang = math.atan2(d.x, d.y)
        ridge = abs(math.sin(ang * 7 + 1.6 * noise.noise((d.x * 2, d.y * 2, d.z * 1.3)) + d.z * 0.8)) ** 0.6
        off = 0.36 * ridge + 0.32 * noise.fractal(d * 2.2, 1.0, 2.0, 4) - 0.1
        if d.y > 0:
            fr = _sm(0.0, 0.35, d.y)
            for sx in (-1, 1):
                q = math.hypot((p.x - sx * 1.02) / 0.80, (p.z - 0.95) / 0.62)
                off -= 1.55 * fr * (1 - _sm(0.35, 1.15, q))
                off += 0.55 * fr * math.exp(-((p.x - sx * 0.95) / 0.85) ** 2 - ((p.z - 1.95 + 0.25 * sx * p.x) / 0.34) ** 2)
                off += 0.42 * fr * math.exp(-((p.x - sx * 1.65) / 0.4) ** 2 - ((p.z + 0.1) / 0.5) ** 2)
            q = math.hypot(p.x / (1.18 + 0.12 * math.sin(p.z * 9)), (p.z + 1.55) / 1.75)
            off -= 2.5 * fr * (1 - _sm(0.55, 1.08, q))
            off += 0.35 * fr * math.exp(-((q - 1.22) / 0.16) ** 2)
        return p + Vector((d.x, d.y, d.z * 0.4)) * off
    B.grid(f, 150, 110, m["root"], lambda u, v: (u * 15, v * 10))
    for k in range(26):                                                       # splinter teeth round the mouth
        a = 2 * math.pi * k / 26 + rng.uniform(-.08, .08)
        x, z = 1.1 * math.cos(a), -1.55 + 1.62 * math.sin(a)
        y = 2.25 * math.sqrt(max(0.05, 1 - (x / 2.2) ** 2 - (z / 3.9) ** 2))
        ln = rng.uniform(0.45, 0.95) * (1.35 if abs(math.sin(a)) > 0.75 else 0.75)
        p = Vector((x, y + 0.12, z))
        d = Vector((-0.55 * math.cos(a), 0.12, -math.sin(a))).normalized()
        B.tube([p - d * 0.3, p + d * ln * 0.35, p + d * ln * 0.75 + Vector((0, -0.1, 0)), p + d * ln + Vector((0, -0.22, 0))],
               [0.19, 0.15, 0.08, 0.012], m["tooth"], 6, smooth=False)
    for k in range(15):                                                       # broken crown
        a = 2 * math.pi * k / 15
        p = Vector((1.5 * math.cos(a), 1.45 * math.sin(a), 2.5))
        h = rng.uniform(0.3, 1.5) * (1.9 if k % 5 == 2 else 1)
        p = p + Vector((rng.uniform(-.35, .35), rng.uniform(-.35, .35), rng.uniform(-.3, .1)))
        B.tube([p, p * 1.02 + Vector((0, 0, h * 0.6)), p * 1.08 + Vector((rng.uniform(-.2, .2), 0, h))], [0.5, rng.uniform(0.2, 0.38), 0.03], m["root"], 6, smooth=False)
    for s in (-1, 1):
        _antler(B, m, (s * 1.35, -0.2, 2.6), (s * 0.95, -0.15, 0.85), 9.5, 0.46, rng)
        for q in range(4):                                                    # roots down the cheeks, like a beard
            x = s * (0.75 + 0.32 * q)
            pts = [(x, 1.75 - 0.3 * q, -1.4), (x * 1.05, 1.7 - 0.3 * q, -3.0), (x * 0.9, 1.4 - 0.2 * q, -4.3 - rng.uniform(0, .8)), (x * 0.95, 1.2, -5.6 - rng.uniform(0, 1.6))]
            B.tube(pts, [0.24, 0.2, 0.12, 0.02], m["root"], 6)


BASE = dict(hips=(0, 0, 0), torso=(-16, 0, 0), neck=(-24, 0, 0), head=(34, 0, 0),
            armL=(10, -9, 0), foreL=(20, 0, 0), handL=(8, 0, 0), armR=(10, 9, 0), foreR=(20, 0, 0), handR=(8, 0, 0),
            thighL=(12, -4, 0), shinL=(-20, 0, 0), thighR=(12, 4, 0), shinR=(-20, 0, 0))


def hollow(k, move="idle", pace=0.7, pose=None, blink=(), eyes=1.0, ribs=True, seed=0):
    m = _hm()
    J = {}
    J["hips"] = _empty("hl_hips", (0, 0, 22.5), k.root)
    J["torso"] = _empty("hl_torso", (0, 0, 0.8), J["hips"])
    J["neck"] = _empty("hl_neck", (0, 0.4, 14.5), J["torso"])
    J["head"] = _empty("hl_head", (0, 0, 4.6), J["neck"])
    for s, n in ((1, "L"), (-1, "R")):
        J["arm" + n] = _empty("hl_arm", (s * 6.2, 0, 13.0), J["torso"])
        J["fore" + n] = _empty("hl_fore", (0, 0, -13.0), J["arm" + n])
        J["hand" + n] = _empty("hl_hand", (0, 0, -13.5), J["fore" + n])
        J["thigh" + n] = _empty("hl_thigh", (s * 2.7, 0, 0), J["hips"])
        J["shin" + n] = _empty("hl_shin", (0, 0, -11.8), J["thigh" + n])

    def part(j, fn, *a, **kw):
        B = K.FB("hollow_" + j, sum(map(ord, j)))
        fn(B, *a, **kw)
        B.build(parent=J[j])

    def hips(B):
        B.push((0, 0, 1.4)); _limb(B, m, 3.6, 2.3, 2.7, 12, 5, 0.9, 5, moss=4); B.pop()

    def torso(B):
        rng = random.Random(8)
        B.push((0, -1.5, 0)); _limb(B, m, 14.0, 1.35, 1.7, 9, 21, 1.2, 7, moss=2, axis=1); B.pop()       # spine
        for i in range(8):                                                    # ribs of bent roots
            z = 3.4 + i * 1.18
            w = 2.7 + 1.75 * math.sin(min(1, i / 5.5) * math.pi / 2)
            for s in (-1, 1):
                pts, rs = [], []
                for q in range(12):
                    a = math.pi * (0.02 + 0.93 * q / 11)
                    pts.append((s * w * math.sin(a), -1.6 + (1 - math.cos(a)) * 2.0, z - 0.9 * q / 11 + 0.18 * noise.noise((q * .7, i, s))))
                    rs.append((0.44 - 0.012 * q + 0.08 * noise.noise((q, i * 2, s))) * (1 if q < 8 else (12 - q) / 4.6))
                B.tube(pts, rs, m["root"], 7)
                if rng.random() < 0.7:
                    B.tube([(p[0] * 1.04, p[1] + 0.1, p[2] + 0.35 * math.sin(q * 1.1)) for q, p in enumerate(pts)], [r * 0.5 for r in rs], m["root"], 5)
        for s in (-1, 1):                                                     # shoulders
            for q in range(7):
                o = rng.uniform(-.7, .7)
                B.tube([(0, -1.4 + o * .4, 13.2 + o), (s * 2.6, -1.0 + o, 14.0 + o * 0.6), (s * 5.0, -0.3 + o * .6, 13.6 + o * .5), (s * 6.9, 0.1 + o * .5, 12.4 + o)],
                       [0.7, 0.75, 0.8, 0.5], m["root"], 8)
            for q in range(6):                                                # broken branches out of the back
                a = rng.uniform(-0.5, 0.9)
                _antler(B, m, (s * rng.uniform(1, 5), -1.6, 12.6 + rng.uniform(-1, 1)), (s * a, -0.8, 1.0), rng.uniform(3, 6.5), 0.28, rng, 1)
        for q in range(9):                                                    # belly roots
            x = rng.uniform(-2.0, 2.0)
            B.tube([(x, -0.4 + rng.uniform(-.4, 1.4), -0.6), (x * 1.25, 1.3, 1.6), (x * 1.5, 1.7, 3.8)], [0.55, 0.42, 0.2], m["root"], 7)
        for q in range(16):                                                   # moss hanging off the ribs
            x, z = rng.uniform(-4, 4), rng.uniform(4, 12)
            y = 1.8 * math.cos(x / 4.6 * 1.4)
            ln = rng.uniform(0.8, 2.6)
            B.tube([(x, y, z), (x, y + .1, z - ln * .5), (x + .1, y, z - ln)], [0.07, 0.05, 0.01], m["moss"], 4)
        if ribs:
            mm = K.mats()
            for (x, y, z, s) in ((-1.3, 0.5, 10.6, 1.5), (1.5, 0.3, 9.4, 1.7), (0.1, 0.9, 7.7, 1.6), (-1.9, 0.2, 6.9, 1.3)):
                B.tube([(x, y, z), (x * 0.6, y - 0.6, z + 2.4)], 0.05, m["root"], 4)
                K.lantern(B, mm, (x, y, z), s, True, far=True)

    part("hips", hips)
    part("torso", torso)
    part("neck", lambda B: _limb(B, m, 4.8, 1.35, 1.2, 9, 31, 1.0, 3, moss=3, axis=1))
    part("head", lambda B: (B.push((0, 1.0, 1.0)), _head(B, m), B.pop()))
    for i, n in enumerate("LR"):
        part("arm" + n, _limb, m, 13.0, 1.25, 0.95, 10, 41 + i, 1.8, 8, moss=5)
        part("fore" + n, _limb, m, 13.5, 1.0, 0.72, 9, 51 + i, 2.0, 8, moss=5)
        part("hand" + n, _hand, m, 1 if n == "L" else -1, 61 + 11 * i)
        part("thigh" + n, _limb, m, 11.8, 1.75, 1.3, 11, 71 + i, 1.4, 6, moss=4)

        def shin(B, i=i):
            _limb(B, m, 11.2, 1.3, 1.25, 10, 81 + i, 1.6, 7, moss=3)
            rng = random.Random(90 + i)
            for q in range(11):                                               # foot: splayed roots
                a = 2 * math.pi * q / 11 + rng.uniform(-.2, .2)
                L = rng.uniform(1.8, 3.6) + (1.2 if math.sin(a) > 0.3 else 0)
                c, s = math.cos(a), math.sin(a)
                B.tube([(c * .6, s * .6, -9.6), (c * 1.3, s * 1.3, -10.8), (c * L * .7, s * L * .7, -11.4), (c * L, s * L, -11.75)], [0.6, 0.55, 0.36, 0.06], m["root"], 7)
        part("shin" + n, shin)
    if ribs:
        K.lamp((0.2, 1.2, 8.6), 900.0 * eyes, "#ff8a30", 0.7, J["torso"])

    lids = []
    if eyes:
        K.lamp((0, 1.7, -0.6), 26.0 * eyes, "#ff5a18", 0.35, J["head"])
        for s in (-1, 1):                                                     # lantern eyes deep in the pits
            e = _empty("hl_eye", (s * 1.02, 2.55, 1.95), J["head"])
            for r, mt in ((0.40, m["eye"]), (0.2, m["core"])):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r)
                o = bpy.context.object
                o.data.materials.append(mt)
                o.parent, o.location = e, (0, 0.0 if r > 0.3 else 0.28, 0)
            L = K.lamp((0, 0.75, 0.1), 16.0 * eyes, "#ff8f2a", 0.25, e)
            lids.append((e, L))
    fps = bpy.context.scene.render.fps
    keys = sorted((float(t), p) for t, p in (pose or []))

    def posed(j, t):
        cur = BASE[j]
        if not keys:
            return cur
        prev_t, prev = keys[0][0], keys[0][1].get(j, cur)
        for tt, p in keys:
            v = p.get(j, prev)
            if t < tt:
                u = _sm(prev_t, tt, t)
                return tuple(a + (b - a) * u for a, b in zip(prev, v))
            prev_t, prev = tt, v
        return prev
    step = 1 if move == "walk" else 2
    for f in range(1, END, step):
        t = (f - 1) / fps
        ph = 2 * math.pi * pace * t / 2 + seed
        add = {}
        dz = 0.0
        if move == "walk":
            for n, q in (("L", 0.0), ("R", math.pi)):
                sw = math.sin(ph + q)
                lift = max(0.0, math.cos(ph + q))
                add["thigh" + n] = (22 * sw + 12 * lift, 0, 0)
                add["shin" + n] = (-26 * lift - 5, 0, 0)
                add["arm" + n] = (-16 * sw, 0, 0)
                add["fore" + n] = (-6 * sw + 6, 0, 0)
            add["torso"] = (2.5 * math.sin(2 * ph), 0, 6 * math.sin(ph))
            add["hips"] = (0, 3.0 * math.sin(ph), -5 * math.sin(ph))
            add["head"] = (-2 * math.sin(2 * ph + .6), 0, -5 * math.sin(ph))
            dz = -0.9 + 0.55 * math.cos(2 * ph)
        elif move == "idle":
            b = math.sin(1.9 * t + seed)
            add = dict(torso=(1.6 * b, 1.2 * math.sin(0.8 * t), 0), head=(-1.5 * b, 2.5 * math.sin(0.9 * t + 1), 4 * math.sin(0.6 * t)),
                       armL=(1.6 * b, 1, 0), armR=(1.6 * math.sin(1.7 * t + 1), -1, 0), handL=(5 * math.sin(2.2 * t), 0, 0), handR=(5 * math.sin(2.0 * t + 2), 0, 0))
        for j, o in J.items():
            r = posed(j, t)
            q = add.get(j, (0, 0, 0))
            o.rotation_euler = [math.radians(a + c) for a, c in zip(r, q)]
            o.keyframe_insert("rotation_euler", frame=f)
        J["hips"].location.z = 22.5 + dz
        J["hips"].keyframe_insert("location", frame=f)
    for e, L in lids:
        if blink:
            e.scale = (1, 1, 1)
            e.keyframe_insert("scale", frame=1)
            for t in blink:
                f = int(round(t * fps)) + 1
                for df, sz in ((-1, 1.0), (1, 0.45), (2, 0.03), (4, 0.03), (6, 0.6), (7, 1.0)):
                    e.scale = (1.0, 1.0, sz)
                    e.keyframe_insert("scale", frame=f + df)
                    L.data.energy = 16.0 * eyes * sz
                    L.data.keyframe_insert("energy", frame=f + df)


def film_lantern(k, keys=None, energy=1500.0, flicker=0.12, scale=1.0, far=False, fill=None):
    m = K.mats()
    B = K.FB("film_lantern")
    fl = {n: v for n, v in m.items()}
    keyed = keys is not None
    if keyed:
        fl["flame"] = K.glow("fk_flame_key", "#ffab4a", 38.0)
    K.lantern(B, fl, (0, 0, 0), scale, True)
    B.build(parent=k.root)
    L = K.lamp((0, 0, -0.85 * scale), energy, "#ff9a45", 0.13, k.root)
    L2 = K.lamp(fill[:3], fill[3], "#ff9d52", 1.6, k.root) if fill else None      # fill [x, y, z, energy]: warm bounce
    fps = bpy.context.scene.render.fps
    ks = sorted((float(a), float(b)) for a, b in (keys or [[0, 1.0]]))
    em = None
    if keyed:
        nt = fl["flame"].node_tree
        emn = [n for n in nt.nodes if n.type == "EMISSION"][0]
        em = emn.inputs["Strength"]
        mx = nt.nodes.new("ShaderNodeMixShader")                # an unlit flame must vanish, not turn black
        nt.links.new(nt.nodes.new("ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
        nt.links.new(emn.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0].inputs["Surface"])
    for f in range(1, END, 2):
        t = (f - 1) / fps
        v = ks[0][1]
        for (t0, a), (t1, b) in zip(ks, ks[1:] + [(1e9, ks[-1][1])]):
            if t0 <= t:
                v = a + (b - a) * min(1, max(0, (t - t0) / max(1e-6, t1 - t0))) if t1 < 1e8 else a
        v *= 1 + flicker * (math.sin(t * 13.1) * 0.5 + math.sin(t * 21.7 + 1) * 0.3 + math.sin(t * 34.0 + 2) * 0.2)
        L.data.energy = energy * max(0.0, v)
        L.data.keyframe_insert("energy", frame=f)
        if L2:
            L2.data.energy = fill[3] * max(0.0, v)
            L2.data.keyframe_insert("energy", frame=f)
        if em:
            em.default_value = 38.0 * max(0.0, v)
            em.keyframe_insert("default_value", frame=f)
            mx.inputs[0].default_value = min(1.0, max(0.0, v * 5))
            mx.inputs[0].keyframe_insert("default_value", frame=f)


def coat_tree(k, sway=1.0, key=0.0, ember=0.0):
    """Mr. Finch, now: a dead tree about 11 studs tall, arms up, a knot face mid-scream, in his red coat."""
    m = _hm()
    mm = K.mats()
    B = K.FB("coat_tree", 5)
    if key:                                                                   # low warm morning light on its face
        K.lamp((3.5, 9.0, 7.5), key, "#ffc4a0", 1.5, k.root)
    rng = random.Random(12)

    def R(z):
        return 1.0 + 0.55 * math.exp(-z * 0.9) + 0.12 * math.sin(z * 1.3)

    def trunk(u, v):
        a, z = 2 * math.pi * u, -0.6 + 9.4 * v
        q = R(max(0, z)) * (1 - 0.18 * v)
        rd = abs(math.sin(a * 5 + 0.5 * z + 1.5 * noise.noise((math.cos(a), math.sin(a), z * 0.4)))) ** 0.6
        q += 0.20 * rd + 0.22 * noise.fractal(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, z * 0.5)), 1, 2, 4)
        x, y = math.cos(a), math.sin(a)
        if y > 0:
            px = x * q
            fr = _sm(0.1, 0.5, y)
            for s in (-1, 1):
                e = math.hypot((px - s * 0.42) / 0.30, (z - 7.55) / 0.36)
                q -= 0.55 * fr * (1 - _sm(0.4, 1.1, e))
                q += 0.22 * fr * math.exp(-((px - s * 0.45) / 0.4) ** 2 - ((z - 8.12) / 0.17) ** 2)
            e = math.hypot(px / 0.44, (z - 6.45) / 0.72)
            q -= 0.8 * fr * (1 - _sm(0.5, 1.08, e))
            q += 0.16 * fr * math.exp(-((e - 1.2) / 0.18) ** 2)
        return (x * q + 0.12 * math.sin(z * 0.6), y * q, z)
    B.grid(trunk, 90, 130, m["root"], lambda u, v: (u * 7, v * 9.4), flip=False)
    for q in range(10):                                                       # roots
        a = 2 * math.pi * q / 10 + rng.uniform(-.2, .2)
        c, s, L = math.cos(a), math.sin(a), rng.uniform(2.2, 4.2)
        B.tube([(c * .7, s * .7, 1.3), (c * 1.5, s * 1.5, 0.45), (c * L * .75, s * L * .75, 0.12), (c * L, s * L, -0.35)], [0.5, 0.42, 0.28, 0.06], m["root"], 7)
    for s in (-1, 1):                                                         # arms and twig fingers
        arm = [(s * 0.6, 0.1, 4.7), (s * 1.7, 0.25, 5.15), (s * 2.9, 0.4, 6.0), (s * 3.7, 0.6, 7.5), (s * 4.1, 0.8, 9.0)]
        B.tube(arm, [0.62, 0.5, 0.42, 0.32, 0.22], m["root"], 9)
        for q in range(5):
            _antler(B, m, arm[-1], (s * (0.5 - 0.35 * q), 0.25, 0.9 - 0.1 * abs(q - 2)), rng.uniform(1.7, 2.7), 0.15, rng, 1)
    for q in range(8):                                                        # crown
        a = 2 * math.pi * q / 8
        _antler(B, m, (0.5 * math.cos(a), 0.5 * math.sin(a), 8.5), (math.cos(a) * 0.8, math.sin(a) * 0.8, 1), rng.uniform(3.2, 5.5), 0.3, rng, 1)
    B.build(parent=k.root)

    if ember:                                                                 # something is lit inside it
        K.lamp((0.0, 0.95, 6.4), 16.0 * ember, "#ff6a1e", 0.16, k.root)
        for s in (-1, 1):
            K.lamp((s * 0.42, 1.0, 7.55), 7.0 * ember, "#ffa03a", 0.08, k.root)
            e = K.FB("ct_eye")
            e.tube([(s * 0.42, 0.62, 7.45), (s * 0.42, 0.62, 7.52), (s * 0.42, 0.62, 7.6), (s * 0.42, 0.62, 7.67)], [0.03, 0.1, 0.1, 0.03], m["core"], 10)
            e.build(parent=k.root)
    red = K.film_mat("ct_coat", "cloth", 1.2, "#8e1f1c", 1.0, 1.0, bump=0.5, rough=0.92, spec=0.15)
    lin = K.film_mat("ct_lining", "cloth", 1.2, "#3a2420", 1.0, 1.0, bump=0.4, rough=0.95, spec=0.1)
    C = K.FB("coat", 6)

    def coat(u, v, off=0.0):                                                  # open front, wavy hem
        a = math.pi / 2 + 0.17 + (2 * math.pi - 0.34) * u
        z = 5.55 - 4.3 * v + 0.10 * math.sin(a * 5) * v
        fold = 0.17 * v * math.sin(a * 9 + 1.5 * math.sin(z)) + 0.07 * noise.noise((math.cos(a) * 2, math.sin(a) * 2, z))
        q = R(z) + 0.36 + 0.62 * v ** 1.3 + fold - off
        if v < 0.08:
            q -= (0.08 - v) * 3
        return (math.cos(a) * q + 0.12 * math.sin(z * 0.6), math.sin(a) * q, z)
    C.grid(coat, 90, 40, red, lambda u, v: (u * 11, v * 4.3), flip=True)
    C.grid(lambda u, v: coat(u, v, 0.07), 90, 40, lin, lambda u, v: (u * 11, v * 4.3))
    for u in (0, 1):
        C.tube([coat(u, v / 14, 0.03) for v in range(15)], 0.075, red, 6)
    C.tube([coat(u / 60, 1, 0.03) for u in range(61)], 0.075, red, 6)
    C.tube([tuple(Vector(coat(u / 40, 0.0)) + Vector((0, 0, 0.1))) for u in range(41)], [0.2 + 0.12 * math.sin(u * .8) ** 2 for u in range(41)], red, 8)      # collar
    for s in (-1, 1):                                                         # sleeves on the branches, torn cuffs
        ax = [Vector((s * 0.9, 0.1, 4.75)), Vector((s * 1.9, 0.25, 5.2)), Vector((s * 2.9, 0.4, 5.95)), Vector((s * 3.45, 0.52, 6.9))]
        C.tube(ax, [0.86, 0.78, 0.74, 0.8], red, 18, cap=False)
        C.tube(ax, [0.79, 0.71, 0.67, 0.72], lin, 18, cap=False)
        C.tube([ax[-1] + Vector((0.8 * math.cos(q * .5236) * 0.86, 0.8 * math.sin(q * .5236), -s * 0.8 * math.cos(q * .5236) * 0.5)) for q in range(13)], 0.09, red, 6)
    for i in range(4):                                                        # brass buttons
        p = Vector(coat(0.0, 0.16 + 0.17 * i))
        C.tube([p + Vector((-0.22, 0.02, 0)), p + Vector((-0.23, 0.14, 0))], [0.17, 0.13], mm["brass"], 12)
    for o in C.build(parent=k.root):
        o.name = "coat"
    root = k.root
    fps = bpy.context.scene.render.fps
    piv = _empty("ct_piv", (0, 0, 0), root)
    for o in list(root.children):
        if o is not piv:
            o.parent = piv
    for f in range(1, END, 3):
        t = f / fps
        piv.rotation_euler = (math.radians(0.7 * sway * math.sin(1.1 * t)), math.radians(1.0 * sway * math.sin(0.8 * t + 1)), 0)
        piv.keyframe_insert("rotation_euler", frame=f)


def root_hand(k, curl=None, seed=4):
    """Long root fingers reaching along +x from the origin (root end hidden behind the door edge), about 5 studs."""
    m = _hm()
    piv = []
    for i, z in enumerate((1.6, 0.75, 0.0, -0.8)):
        e = _empty("rh", (0, 0, z), k.root)
        B = K.FB("root_hand", i)
        B.push((0, 0, 0), (0, -90, 0))                                        # fingers grow along -z -> +x
        _finger(B, m, (0, 0, 0), (0.0, 0.12 * (i % 2), -1), (4.4, 5.2, 5.0, 4.0)[i], 0.27, 3.5, seed + i)
        B.pop()
        B.build(parent=e)
        piv.append(e)
    fps = bpy.context.scene.render.fps
    ks = [(float(a), float(b)) for a, b in (curl or [[0, 0]])]
    for f in range(1, END, 2):
        t = (f - 1) / fps
        v = ks[0][1]
        for (t0, a), (t1, b) in zip(ks, ks[1:]):
            if t >= t0:
                v = a + (b - a) * _sm(t0, t1, t)
        for i, e in enumerate(piv):
            w = math.sin(t * 5.5 - i * 0.8) * 6
            e.rotation_euler = (0, math.radians(-10 + 7 * i + w * 0.5), math.radians(-38 * v + w))
            e.keyframe_insert("rotation_euler", frame=f)


def glow_lamp(k, keys=None, energy=500.0, color="#ff9a45", radius=0.8, flicker=0.0):
    """Just light: args keys [[t, 0..1], ...]."""
    L = K.lamp((0, 0, 0), energy, color, radius, k.root)
    ks = sorted((float(a), float(b)) for a, b in (keys or [[0, 1]]))
    fps = bpy.context.scene.render.fps
    for f in range(1, END, 2):
        t = (f - 1) / fps
        v = ks[0][1]
        for (t0, a), (t1, b) in zip(ks, ks[1:]):
            if t >= t0:
                v = a + (b - a) * _sm(t0, t1, t)
        L.data.energy = energy * v * (1 + flicker * (0.6 * math.sin(t * 13) + 0.4 * math.sin(t * 22.3 + 1)))
        L.data.keyframe_insert("energy", frame=f)


def match_stick(k, lit=None, energy=60.0, sparks=()):
    B = K.FB("match")
    mm = K.mats()
    wood, red = S.mat("match_wood", "#d8b98a", 0.8), S.mat("match_head", "#7a1f18", 0.7)
    B.box((0, 0, 0.5), (0.09, 0.09, 1.1), wood, ch=0.01)
    B.tube([(0, 0, 1.0), (0, 0, 1.06), (0, 0, 1.16), (0, 0, 1.22)], [0.05, 0.09, 0.08, 0.02], red, 8)
    B.build(parent=k.root)
    if lit is not None or sparks:                                             # sparks [t, ...]: a flash that dies at once
        lit = 1e6 if lit is None else lit
        F = K.FB("match_flame")
        F.tube([(0, 0, 1.05), (0, 0, 1.15), (0.01, 0, 1.32), (0, 0, 1.55), (0.02, 0, 1.85)], [0.03, 0.10, 0.13, 0.07, 0.005], mm["flame"], 9)
        fl = F.build(parent=k.root)[0]
        L = K.lamp((0, 0.15, 1.5), energy, "#ffa24a", 0.1, k.root)
        fps = bpy.context.scene.render.fps
        for f in range(1, END):
            t = (f - 1) / fps
            v = 0.0 if t < lit else min(1.0, (t - lit) / 0.12) * (1 + 0.9 * math.exp(-(t - lit) * 9)) * (1 + 0.12 * math.sin(t * 24) + 0.08 * math.sin(t * 41))
            for q in sparks:
                if 0 <= t - q < 0.42:
                    v = max(v, 0.75 * math.exp(-(t - q) * 9) * (1 if t - q > 0.04 else 0.5))
            fl.scale = (max(0.001, v),) * 3
            fl.location.z = 1.05 * (1 - max(0.001, v))
            fl.keyframe_insert("scale", frame=f)
            fl.keyframe_insert("location", frame=f)
            L.data.energy = energy * v
            L.data.keyframe_insert("energy", frame=f)


def room_door(k, open=None, shake=None, glow=0.0, key=0.0, key_color="#7f9fe0"):
    """Plank door hinged at its left edge (x 0..3.9, 7.2 tall), opening into the room (+y). args: open [[t, deg], ...],
    shake [[t0, t1, deg], ...] rattles, glow: orange light outside."""
    mm = K.mats()
    piv = _empty("door_piv", (0, 0, 0), k.root)
    B = K.FB("room_door", 3)
    for j in range(6):
        B.box((0.33 + 0.65 * j, 0, 3.6), (0.63, 0.26, 7.15), mm["door"], ch=0.035, jit=0.012)
    for z in (1.3, 5.8):
        B.box((1.95, 0.18, z), (3.7, 0.12, 0.6), mm["beam"], ch=0.04)
        B.box((1.5, -0.17, z), (3.0, 0.07, 0.3), mm["iron"], ch=0.02)
    B.box((1.95, 0.17, 3.55), (0.5, 0.1, 5.2), mm["beam"], (0, 33, 0), ch=0.03)
    B.box((3.45, 0.2, 3.7), (0.3, 0.1, 0.9), mm["iron"], ch=0.03)
    B.tube([(3.45 + 0.17 * math.cos(a), 0.34, 3.5 + 0.22 * math.sin(a)) for a in [i * math.pi / 6 for i in range(13)]], 0.045, mm["iron"], 6)
    B.build(parent=piv)
    if glow:
        K.lamp((2.4, -5.0, 5.0), glow, "#ff7a26", 0.8, k.root)
        K.lamp((4.7, -1.6, 3.6), glow * 0.12, "#ff7a26", 0.4, k.root)
    if key:                                                                   # light on the inside of the door
        K.lamp((-1.5, 6.5, 6.5), key, key_color, 1.2, k.root)
    fps = bpy.context.scene.render.fps
    ks = [(float(a), float(b)) for a, b in (open or [[0, 0]])]
    for f in range(1, END):
        t = (f - 1) / fps
        v = ks[0][1]
        for (t0, a), (t1, b) in zip(ks, ks[1:]):
            if t >= t0:
                v = a + (b - a) * _sm(t0, t1, t)
        for t0, t1, dg in (shake or []):
            if float(t0) <= t <= float(t1):
                v += float(dg) * (0.5 + 0.5 * math.sin(t * 38)) * abs(math.sin((t - float(t0)) * 9))
        piv.rotation_euler = (0, 0, math.radians(v))
        piv.keyframe_insert("rotation_euler", frame=f)


FILM = dict(room_door=room_door, glow_lamp=glow_lamp, hollow=hollow, film_lantern=film_lantern, coat_tree=coat_tree, root_hand=root_hand, match_stick=match_stick)
import xmasprops  # noqa: E402  (the snowy-mansion story's props)
FILM.update(xmasprops.XMAS)
import swampprops  # noqa: E402  (the fairy-tale swamp story's props)
FILM.update(swampprops.SWAMP)
