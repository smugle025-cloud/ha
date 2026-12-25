"""Props for the fairy-tale swamp story ("Too Ugly? Boing!"), film quality. Registered through filmprops.FILM. Times are segment
seconds ("wN" works in plans). Keys are [[t, value], ...].

mirror      the Magic Mirror. args: face [[t, "smug"|"squint"|"shout"|"laugh"|"shock"|"love"|"happy"|"talk"], ...], pose [[t, {"loc": [x,y,z], "rot": [x,y,z]}], ...],
            look [[t, [x, z]], ...] (pupils, -1..1), hop [[t0, t1, n], ...] (little hops), red [[t, 0..1]] (angry glow), stand (pedestal), scale
boing       the launch pad. args: load [[t, 0..1], ...] (how squashed the spring is), fire [t, ...], r
frog        Pickles. args: pose (like mirror), mouth [[t, "smile"|"open"|"frown"], ...], talk [[t0, t1], ...], head [[t, [nod, tilt, turn]], ...], arms [[t, [ra, la]], ...],
            hop [[t0, t1, n], ...], fly [[t0, t1], ...] (arms and legs flap), look [[t, [x, z]], ...], hat (True)
tub         claw-foot bathtub full of mud with bubbles. args: slosh [[t, 0..1]]
splat       mud (or water) splash: args: at [t, ...], n, r, color, up, ring
pan         Bogg's shiny frying pan. args: dirty [[t, 0..1]] (1 = black), gleam [t, ...], pose
towels      washing line with towels. args: n, names
wcake       three-tier wedding cake. args: pose
mudpie      mud pie with a mushroom on top (args: n)
crowd       lots of townspeople. args: spots [[x, y, yaw], ...] or n + area [x0, y0, x1, y1], seed, bob, faces
hearts      little hearts floating up. args: at [t, ...], n
sink        moves the whole hut: args: keys [[t, [dz, tilt x, tilt y]], ...]
rope_post   a sign: args: lines, size, w, h
flyer       a person on the launch pad: stands, squashes with the pad, flies (tumbling, arms and legs going). args: who, at (launch second), load (same keys as the
            pad), z0 (height of the plate at rest), v [vx, vy, vz], g, spin [x, y, z deg/s], faces, floor, start (rotation at the start), from ([x,y,z], for people who fall into the picture), calm (no flapping), end (hide at)
mudpool     shiny mud puddle. args: rx, ry, bubbles
lilypad     args: r, flower, pose
shroom      one toadstool. args: h, r, cap, pose, bite
bather      a person with a towel round body and head. args: who, faces, pose, color
garland     bunting between two points. args: a, b, sag, n, lights
ptable      plank table (for the mud pies). args: w
confetti    args: at, n
"""
import math
import random

import bpy
from mathutils import Vector, noise

import blockkit as BK
import filmkit as K
import sets as S
import swampkit as W
import toonkit as T
import xmasprops as XP

TAU = 2 * math.pi
fps, sm, lerpk, fl, empty, key, swap = XP.fps, XP.sm, XP.lerpk, XP.fl, XP.empty, XP.key, XP.swap
END = XP.END


def ball(B, c, r, mat, n=16, sq=(1, 1, 1)):
    B.push(c)
    B.grid(lambda u, v: (r * sq[0] * math.sin(math.pi * v) * math.cos(TAU * u), r * sq[1] * math.sin(math.pi * v) * math.sin(TAU * u), r * sq[2] * math.cos(math.pi * v)), n, n // 2 + 2, mat, flip=True)
    B.pop()


def put_pose(e, pose, hop=None, hh=0.8, extra=None):
    """Keyframes loc/rot of an empty from pose keys, plus little hops."""
    ks = [[float(t), dict(p)] for t, p in (pose or [])]
    if not ks and not hop and not extra:
        return
    full, cur = [], dict(loc=[0, 0, 0], rot=[0, 0, 0])
    for t, p in ks or [[0.0, {}]]:
        cur = dict(cur, **{a: [float(q) for q in v] for a, v in p.items() if a in ("loc", "rot")})
        full.append([t, cur])
    hops = [[float(a), float(b), int(n)] for a, b, n in (hop or [])]
    for f in range(1, END):
        t = (f - 1) / fps()
        lin = any(p.get("lin") for _, p in ks)
        l, r = lerpk([[a, p["loc"]] for a, p in full], t, not lin), lerpk([[a, p["rot"]] for a, p in full], t, not lin)
        l, r, s = list(l), list(r), 1.0
        for a, b, n in hops:
            if a <= t <= b:
                u = (t - a) / (b - a) * n % 1.0
                l[2] += hh * 4 * u * (1 - u)
                s = 1.0 - 0.10 * math.exp(-((min(u, 1 - u)) / 0.10) ** 2) + 0.05 * math.sin(math.pi * u)
        if extra:
            dl, dr, s2 = extra(t)
            l, r, s = [x + y for x, y in zip(l, dl)], [x + y for x, y in zip(r, dr)], s * s2
        e.location, e.rotation_euler, e.scale = l, [math.radians(q) for q in r], (1 / math.sqrt(s), 1 / math.sqrt(s), s)
        key(e, "location", "rotation_euler", "scale", f=f)


# ------------------------------------------------------------------ the Magic Mirror

MIRROR_Z = 3.75                                                  # middle of the glass above its feet


def glass_mat():
    m = bpy.data.materials.new("mm_glass")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, L = K._N(nt), nt.links.new
    tc, nz, at = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeAttribute")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 0.42, 3.0, 2.2
    L(tc.outputs["Object"], nz.inputs["Vector"])
    c = N.ramp(nz.outputs["Fac"], [(0.30, "#2a3f9c"), (0.5, "#5a86e6"), (0.68, "#b5e4ff")])
    at.attribute_type, at.attribute_name = "OBJECT", "red"
    c2 = N.mix(at.outputs["Fac"], c, "#ff2a1c")
    L(c2, b.inputs["Base Color"]); L(c2, b.inputs["Emission Color"])
    L(N.math("MULTIPLY_ADD", at.outputs["Fac"], 1.0, 0.38), b.inputs["Emission Strength"])
    T._set(b, Roughness=0.05, Specular_IOR_Level=0.8, Coat_Weight=1.0, Coat_Roughness=0.02)
    return m


def mirror_model(root, parent_col=None):
    """Builds the mirror on `root` (feet at 0, front +y). -> dict of joints."""
    g, g2 = K.flat("mm_gold", "#f0b030", 0.22, 0.6, 0.92), K.flat("mm_gold2", "#b8701c", 0.35, 0.5, 0.9)
    gem, gemb = T.clay("mm_gem", "#e0203c", 0.08, 0.05, 0.8, 1.0, bump=0), T.clay("mm_gemb", "#2a9be8", 0.08, 0.05, 0.8, 1.0, bump=0)
    e = empty("mirror_body", (0, 0, 0), root)
    B = K.FB("mirror", 2)
    A, H, c = 1.62, 2.25, Vector((0, 0, MIRROR_Z))                # half width, half height of the glass
    P = lambda a, k=1.0, dy=0.0: c + Vector((A * k * math.copysign(abs(math.cos(a)) ** 0.86, math.cos(a)), dy, H * k * math.copysign(abs(math.sin(a)) ** 0.86, math.sin(a))))
    n = 72
    off = lambda a, q, dy: P(a, 1.0, dy) + Vector((math.cos(a), 0, math.sin(a))) * q
    for q, dy, r, m in ((0.02, 0.30, 0.10, g2), (0.20, 0.24, 0.20, g), (0.46, 0.10, 0.17, g2), (0.62, 0.0, 0.13, g)):
        B.tube([off(TAU * i / n, q, dy) for i in range(n + 1)], r, m, 12)
    for i in range(36):                                           # beads all round
        ball(B, off(TAU * i / 36, 0.42, 0.24), 0.085, g, 10)
    B.add([P(TAU * i / n, 1.17, -0.22)[:] for i in range(n)], [tuple(range(n))], [[(0, 0)] * n], g2)
    B.tube([P(TAU * i / n, 1.16, -0.12) for i in range(n + 1)], 0.22, g2, 10)

    def scroll(p, s, turns, r, a0, flip=1):
        """Curly ornament."""
        pts, rs = [], []
        for i in range(30):
            u = i / 29
            a = a0 + flip * turns * TAU * u
            q = s * (1 - 0.86 * u)
            pts.append(Vector(p) + Vector((q * math.cos(a), 0.05 * math.sin(math.pi * u), q * math.sin(a))))
            rs.append(r * (1 - 0.55 * u))
        B.tube(pts, rs, g, 10)
        ball(B, pts[-1], r * 0.9, g, 10)
    for s in (-1, 1):
        for z, q in ((1.75, 0.50), (0.0, 0.42), (-1.75, 0.50)):
            x = A * (1 - (abs(z) / H) ** 2.3) ** 0.45 + 0.82
            scroll(c + Vector((s * x, 0.02, z + 0.22)), q, 1.35, 0.13, math.pi / 2, -s)
            scroll(c + Vector((s * x, 0.02, z - 0.34)), q * 0.8, 1.35, 0.11, -math.pi / 2, s)
        scroll(c + Vector((s * 0.78, 0.04, H + 0.72)), 0.44, 1.4, 0.13, 0 if s > 0 else math.pi, s)
        for z, m in ((0.9, gemb), (-0.9, gemb)):
            x = A * (1 - (abs(z) / H) ** 2.3) ** 0.45 + 0.34
            ball(B, c + Vector((s * x, 0.28, z)), 0.17, m, 14, (1, 0.7, 1.25))
    # crest: a crown with a big ruby
    z0 = H + 0.58
    pts = [(-1.0, 0.0), (-1.18, 0.95), (-0.62, 0.52), (0, 1.35), (0.62, 0.52), (1.18, 0.95), (1.0, 0.0)]
    for y, fw in ((0.16, True), (-0.10, False)):
        vs = [(c + Vector((x, y, z0 + z)))[:] for x, z in pts]
        fs = [(0, 1, 2), (0, 2, 3), (0, 3, 6), (3, 4, 6), (4, 5, 6)]
        B.add(vs, [f[::-1] if fw else f for f in fs], [[(0, 0)] * 3] * 5, g2)
    B.tube([c + Vector((x, 0.10, z0 + z)) for x, z in pts + pts[:1]], 0.11, g, 9)
    for x, z in (pts[1], pts[3], pts[5]):
        ball(B, c + Vector((x, 0.10, z0 + z + 0.12)), 0.20, g, 14)
    ball(B, c + Vector((0, 0.24, z0 + 0.42)), 0.30, gem, 18, (0.9, 0.6, 1.15))
    B.tube([c + Vector((0.30 * math.cos(TAU * i / 20), 0.22, z0 + 0.42 + 0.38 * math.sin(TAU * i / 20))) for i in range(21)], 0.06, g, 8)
    for s in (-1, 1):                                             # little lion feet
        B.tube([(s * 0.85, 0, 1.25), (s * 1.02, 0.05, 0.85), (s * 0.95, 0.08, 0.45), (s * 1.0, 0.12, 0.22)], [0.26, 0.24, 0.17, 0.26], g, 12)
        ball(B, (s * 1.0, 0.24, 0.18), 0.30, g, 14, (1.0, 1.25, 0.62))
        for i in (-1, 0, 1):
            ball(B, (s * 1.0 + 0.19 * i, 0.55, 0.13), 0.125, g, 10, (0.95, 1.2, 0.95))
    for i in range(5):                                             # boards on the back
        x = (i - 2) * 0.66
        zz = H * 0.98 * (1 - (abs(x) / (A * 1.02)) ** 2.3) ** 0.45 if abs(x) < A else 0.6
        B.box((x, -0.27, MIRROR_Z), (0.62, 0.10, 2 * zz), W.mats()["wall"], ch=0.03, jit=0.02)
    for z in (-1.42, 1.42):
        B.box((0, -0.35, MIRROR_Z + z), (2.7, 0.10, 0.40), W.mats()["wall2"], ch=0.03)
    B.build(e)
    for i, t in enumerate(("THIS", "SIDE UP")):                      # readable when it lies on its face
        W.text(t, 0.70, K.flat("mm_stamp", "#b01c22", 0.7, 0.1), e, (0, -0.350, MIRROR_Z - 0.47 + 0.94 * i), (90, 180, 0), 0.012)
    me = bpy.data.meshes.new("mm_glass")                          # slightly domed glass
    vs, fs, R = [(c + Vector((0, 0.16, 0)))[:]], [], 8
    for j in range(1, R + 1):
        vs += [P(TAU * i / n, j / R, 0.16 - 0.10 * (j / R) ** 2)[:] for i in range(n)]
    for i in range(n):
        fs.append((0, 1 + (i + 1) % n, 1 + i))
        for j in range(R - 1):
            a, b = 1 + j * n + i, 1 + j * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    me.from_pydata([v for v in vs], [], fs)
    me.materials.append(glass_mat())
    for p in me.polygons:
        p.use_smooth = True
    go = S._link(bpy.data.objects.new("mm_glass", me))
    go.parent, go["red"] = e, 0.0
    # ---- the face in the glass
    wh, blk, iris = T.clay("mm_white", "#fffdf4", 0.12, 0, 0.6, 0.9, bump=0), T.clay("mm_black", "#130c10", 0.2, 0, 0.5, 0.6, bump=0), T.clay("mm_iris", "#8a2be0", 0.2, 0, 0.5, 0.8, bump=0)
    mo, tg, lip = T.clay("mm_mouth", "#4a0a1c", 0.5, 0, bump=0), T.clay("mm_tongue", "#ef6f86", 0.35, 0.1, 0.5, 0.3), T.clay("mm_lip", "#d3335e", 0.25, 0.05, 0.6, 0.5, bump=0)
    glow = K.glow("mm_flamedot", "#ffffff", 1.5)
    face = empty("mm_face", c + Vector((0, 0.20, 0)), e)
    J = dict(body=e, glass=go, face=face)
    J["eyes"], J["pup"] = empty("mm_eyes", (0, 0, 0.55), face), empty("mm_pup", (0, 0.0, 0), None)
    J["pup"].parent = J["eyes"]
    B = K.FB("eyes")
    for s in (-1, 1):
        ball(B, (s * 0.62, 0.02, 0), 0.52, wh, 22, (0.92, 0.34, 1.08))
    B.build(J["eyes"])
    B = K.FB("pupils")
    for s in (-1, 1):
        ball(B, (s * 0.60, 0.15, 0), 0.27, iris, 18, (0.92, 0.30, 1.05))
        ball(B, (s * 0.60, 0.20, 0), 0.165, blk, 16, (0.92, 0.32, 1.05))
        ball(B, (s * 0.60 - 0.09, 0.235, 0.12), 0.062, glow, 8)
    B.build(J["pup"])
    for s, nme in ((-1, "lidR"), (1, "lidL")):                      # heavy violet lids: squint, smug
        hubl = empty(nme + "_h", (s * 0.62, 0.02, 0), J["eyes"])    # flattened like the eye; the lid turns inside it
        hubl.scale = (0.515, 0.215, 0.60)
        l = J[nme] = empty(nme, (0, 0, 0), hubl)
        B = K.FB("lid")
        lm = T.clay("mm_lid", "#5b3fb8", 0.35, 0.05, 0.5, 0.4, bump=0)
        B.grid(lambda u, v: (math.sin(math.pi * v * 0.5) * math.cos(TAU * u), math.sin(math.pi * v * 0.5) * math.sin(TAU * u), math.cos(math.pi * v * 0.5)), 30, 10, lm, flip=True)
        B.tube([(1.01 * math.cos(math.pi * i / 20), 1.01 * math.sin(math.pi * i / 20), 0.0) for i in range(21)], 0.075, blk, 7)
        B.build(l)
        b = J["brow" + nme[-1]] = empty("brow" + nme[-1], (s * 0.62, 0.16, 0.82), J["eyes"])
        B = K.FB("brow")
        B.tube([(-s * 0.46, 0, -0.03), (-s * 0.18, 0.03, 0.05), (s * 0.18, 0.03, 0.08), (s * 0.52, 0, -0.02)], [0.075, 0.13, 0.115, 0.035], g2, 10)
        B.build(b)
    J["mouths"] = {}

    def mouth(name, fn):
        q = empty("mouth_" + name, (0, 0.03, -0.82), face)
        B = K.FB("mouth_" + name)
        fn(B)
        B.build(q)
        J["mouths"][name] = q

    def open_mouth(w, h, teeth=True, tongue=True, up=0.0, k=0.75):
        def f(B):
            m_ = 34
            q = lambda i, s=1.0, y=0.0: (w * s * math.cos(TAU * i / m_), y, h * s * (math.sin(TAU * i / m_) if math.sin(TAU * i / m_) < 0 else k * math.sin(TAU * i / m_)) + up * math.cos(TAU * i / m_) ** 2)
            B.add([q(i, 1.0, 0.05) for i in range(m_)], [tuple(range(m_))[::-1]], [[(0, 0)] * m_], mo)
            B.tube([q(i, 1.0, 0.06) for i in range(m_ + 1)], 0.075, lip, 9)
            if teeth:
                B.box((0, 0.08, h * k * 0.62 + up * 0.3), (w * 1.25, 0.07, h * 0.30), wh, ch=0.03)
            if tongue:
                ball(B, (0, 0.06, -h * 0.55), w * 0.55, tg, 16, (1, 0.12, 0.55 * h / w))
        return f

    def line(pts, r=0.07):
        return lambda B: B.tube([(x, 0.06, z) for x, z in pts], [r * (0.45 + 0.55 * math.sin(math.pi * (i + 0.5) / len(pts))) for i in range(len(pts))], lip, 9)
    mouth("smug", line([(-0.62, 0.02), (-0.35, -0.10), (0.0, -0.10), (0.35, 0.02), (0.60, 0.24), (0.66, 0.34)], 0.095))
    mouth("squint", line([(-0.34, -0.05), (-0.12, 0.02), (0.12, -0.03), (0.34, 0.03)], 0.10))
    mouth("happy", line([(-0.70, 0.20), (-0.45, -0.06), (0, -0.18), (0.45, -0.06), (0.70, 0.20)], 0.10))
    mouth("shout", open_mouth(0.74, 0.62))
    mouth("talk", open_mouth(0.50, 0.34))
    mouth("laugh", open_mouth(0.82, 0.58, up=0.22, k=0.25))
    mouth("shock", open_mouth(0.36, 0.52, teeth=False, k=1.0))
    mouth("ew", line([(-0.55, -0.16), (-0.3, 0.05), (-0.08, -0.06), (0.12, 0.08), (0.34, -0.04), (0.56, -0.20)], 0.10))
    return J


def dress_mirror(J, mud, flowers):
    r = random.Random(6)
    c = Vector((0, 0, MIRROR_Z))
    B = K.FB("mm_mud")
    if mud:
        mm = T.clay("mm_mudm", "#6b4526", 0.15, 0.05, 0.6, 0.7, bump=0.02)
        for i in range(int(mud)):
            a, q = r.uniform(0, TAU), r.uniform(0.80, 1.28)
            p = c + Vector((1.62 * q * math.cos(a), 0.30, 2.25 * q * math.sin(a)))
            s = r.uniform(0.12, 0.34)
            ball(B, p, s, mm, 12, (1, 0.45, 1.05))
            if r.random() < 0.5:
                B.tube([p, p - Vector((0, 0, s * 1.6)), p - Vector((0, 0, s * 2.3))], [s * 0.45, s * 0.28, s * 0.34], mm, 8)
    if flowers:
        m = W.mats()
        for i in range(16):
            a = TAU * i / 16
            p = c + Vector((2.15 * math.cos(a), 0.34, 2.80 * math.sin(a)))
            fm = m[("petal", "petal2", "petal3")[i % 3]]
            for j in range(9):
                b = TAU * j / 9
                W.leaf(B, p, (math.cos(b), 0.35, math.sin(b)), (0, 1, 0.1), 0.34, 0.20, fm, r.uniform(.3, 1), 0.12)
            ball(B, p + Vector((0, 0.07, 0)), 0.10, m["cap_o"], 8)
            for j in range(2):
                b = r.uniform(0, TAU)
                W.leaf(B, p - Vector((0, 0.06, 0)), (math.cos(b), 0.1, math.sin(b)), (0, 1, 0), 0.55, 0.26, m["leaf"], r.uniform(.5, 1), 0.15)
    B.build(J["body"])


#            lids (0 open..1 shut), brow lift, brow tilt (+ = angry), mouth, eye scale, pupil scale
FACES = dict(smug=(0.42, 0.02, 6, "smug", 1.0, 1.0), squint=(0.66, -0.16, 14, "squint", 1.0, 0.8), shout=(0.10, 0.02, 24, "shout", 1.08, 0.75), laugh=(0.62, 0.20, -8, "laugh", 1.0, 1.0),
             shock=(0.0, 0.36, -18, "shock", 1.22, 0.55), love=(0.12, 0.22, -14, "happy", 1.10, 1.35), happy=(0.10, 0.18, -10, "happy", 1.05, 1.15), talk=(0.30, 0.06, 4, "talk", 1.0, 1.0), ew=(0.30, 0.05, -20, "ew", 1.05, 0.7),
             sing=(0.10, 0.20, -12, "laugh", 1.06, 1.2))


def mirror(k, face=None, pose=None, look=None, hop=None, red=None, stand=False, talk=None, shake=None, still=False, mud=0, flowers=False):
    J = mirror_model(k.root)
    if mud or flowers:
        dress_mirror(J, mud, flowers)
    e = J["body"]
    base = MIRROR_Z
    if stand:                                                    # a marble step with a red carpet
        m = W.mats()
        ms = K.film_mat("mm_marble", "plaster", 6.0, "#fff6ea", 0.95, 1.9, bump=0.1, rough=0.35, sat=0.1)
        B = K.FB("mm_stand")
        for q, z, h in ((2.5, 0.22, 0.44), (2.05, 0.66, 0.44)):
            B.tube([(0, 0, z - h / 2), (0, 0, z - h / 2 + 0.06), (0, 0, z + h / 2 - 0.06), (0, 0, z + h / 2)], [q, q + 0.06, q + 0.06, q], ms, 48)
            B.tube([(0, 0, z + h / 2 - 0.04), (0, 0, z + h / 2 + 0.01)], [q - 0.16, q - 0.16], K.flat("mm_goldtrim", "#f0b030", 0.25, 0.6, 0.9), 48)
            B.tube([(0, 0, z + h / 2), (0, 0, z + h / 2 + 0.03)], [q - 0.24, q - 0.24], T.coat_mat("mm_carpet", "#b8203a", 1.0), 48)
        B.build(k.root)
        up = 0.92
    else:
        up = 0.0
    sway = lambda t: ((0, 0, up), (0, (0 if still else 1.2 * math.sin(t * 2.3)), 0), 1.0 if still else 1 + 0.012 * math.sin(t * 4.6))

    def extra(t):
        dl, dr, s = sway(t)
        for a, b in (shake or []):
            if float(a) <= t <= float(b):
                dr = (dr[0], dr[1] + 3.0 * math.sin(t * 47), dr[2])
        return dl, dr, s
    put_pose(e, pose, hop, 1.0, extra)
    fk = [[float(t), f] for t, f in (face or [[0, "smug"]])]
    swap(J["mouths"], [[t, FACES[f][3]] for t, f in fk])
    lk = fl(look or [[0, [0, 0]]])
    rd = fl(red or [[0, 0]])
    tk = [[float(a), float(b)] for a, b in (talk or [])]
    vis = {n: tuple(o.scale) for n, o in J["mouths"].items()}
    for f in range(1, END):
        t = (f - 1) / fps()
        i = max(j for j, (s, _) in enumerate(fk) if s <= t or j == 0)
        A = FACES[fk[i][1]]
        u = sm(0, 0.14, t - fk[i][0]) if i else 1.0
        O = FACES[fk[i - 1][1]] if i else A
        mix = lambda q: O[q] + (A[q] - O[q]) * u
        lid, lift, tilt, es, ps = mix(0), mix(1), mix(2), mix(4), mix(5)
        bl = (t * 0.41 + 0.3) % 1.0                                   # blink
        if bl < 0.045 and A[0] < 0.6:
            lid = 0.95
        for n, s in (("lidR", -1), ("lidL", 1)):
            o = J[n]
            o.rotation_euler = (math.radians(74 - 128 * lid), math.radians(s * 0.6 * tilt), 0)
            key(o, "rotation_euler", f=f)
            b = J["brow" + n[-1]]
            b.location = (s * 0.62, 0.16, 0.80 + lift)
            b.rotation_euler = (0, math.radians(-s * tilt), 0)
            key(b, "location", "rotation_euler", f=f)
        J["eyes"].scale = (es, es, es)
        key(J["eyes"], "scale", f=f)
        x, z = lerpk(lk, t)
        J["pup"].location = (x * 0.20, -0.03 * (abs(x) + abs(z)), z * 0.24)
        J["pup"].scale = (1, 1, 1)
        key(J["pup"], "location", f=f)
        J["glass"]["red"] = lerpk(rd, t)
        J["glass"].keyframe_insert('["red"]', frame=f)
        op = 1.0
        for a, b in tk:
            if a <= t <= b:
                op = 0.55 + 0.55 * abs(math.sin((t - a) * 17))
        J["face"].scale = (1, 1, 1)
        if tk:
            for n in ("shout", "talk", "laugh"):
                q = J["mouths"][n]
                if q.scale[0] > 0 or True:
                    q.delta_scale = (1.0, 1.0, op)
                    q.keyframe_insert("delta_scale", frame=f)
    return J


# ------------------------------------------------------------------ the launch pad

def boing(k, load=None, fire=None, r=1.75, lamp=True):
    m = W.mats()
    red, wh = T.clay("bp_red", "#e02a34", 0.3, 0, 0.5, 0.5, bump=0.02), T.clay("bp_white", "#fff6ea", 0.35, 0, 0.5, 0.4, bump=0.02)
    steel, g = K.flat("bp_steel", "#c8d0da", 0.18, 0.6, 0.95), K.flat("bp_gold", "#f0b030", 0.25, 0.6, 0.9)
    B = K.FB("bp_base")
    B.tube([(0, 0, -0.02), (0, 0, 0.05), (0, 0, 0.30), (0, 0, 0.36)], [r + 0.42, r + 0.45, r + 0.35, r + 0.22], g, 48)
    for i in range(12):
        a = TAU * i / 12
        ball(B, ((r + 0.30) * math.cos(a), (r + 0.30) * math.sin(a), 0.34), 0.11, K.glow("bp_flamebulb%d" % (i % 2), "#ffe08a" if i % 2 else "#ff7a6a", 2.0), 10)
    B.build(k.root)
    H0, L = 0.95, 4.2                                              # height of the plate at rest; built spring length 1
    sp = empty("bp_spring", (0, 0, 0.30), k.root)
    B = K.FB("bp_spring")
    n = 150
    B.tube([(r * 0.62 * math.cos(TAU * 5 * i / n), r * 0.62 * math.sin(TAU * 5 * i / n), i / n) for i in range(n + 1)], 0.11, steel, 9)
    B.build(sp)
    pl = empty("bp_plate", (0, 0, H0), k.root)
    B = K.FB("bp_plate")
    sec = 16
    for i in range(sec):                                          # red and white slices like a big sweet
        a0, a1 = TAU * i / sec, TAU * (i + 1) / sec
        M = red if i % 2 else wh
        A = [a0 + (a1 - a0) * j / 5 for j in range(6)]
        for q0, z0, q1, z1 in ((0.0, 0.26, r * 0.86, 0.24), (r * 0.86, 0.24, r, 0.13), (r, 0.13, r * 0.92, 0.0)):
            vs = [(q0 * math.cos(a), q0 * math.sin(a), z0) for a in A] + [(q1 * math.cos(a), q1 * math.sin(a), z1) for a in A]
            B.add(vs, [(j, 6 + j, 7 + j, j + 1) for j in range(5)], [[(0, 0)] * 4] * 5, M)
    B.tube([(r * math.cos(TAU * i / 48), r * math.sin(TAU * i / 48), 0.12) for i in range(49)], 0.10, g, 9)
    B.tube([(0, 0, 0.24), (0, 0, 0.275), (0, 0, 0.29)], [0.42, 0.42, 0.34], g, 28)
    B.build(pl)
    lk, fk = fl(load or [[0, 0]]), [float(t) for t in (fire or [])]
    for f in range(1, END):
        t = (f - 1) / fps()
        h = H0 * (1 - 0.62 * lerpk(lk, t))
        for a in fk:
            q = t - a
            if q >= 0:
                h = H0 + (L - H0) * math.exp(-q * 5.0) * abs(math.cos(q * 11)) * min(1, q / 0.05) * (1 if q < 0.14 else math.copysign(1, math.cos(q * 11)) * 0.55 + 0.1)
        h = max(0.42, h)
        pl.location = (0, 0, h)
        sp.scale = (1, 1, h - 0.24)
        key(pl, "location", f=f); key(sp, "scale", f=f)
    return pl


# ------------------------------------------------------------------ Pickles

def frog(k, pose=None, mouth=None, talk=None, head=None, arms=None, hop=None, fly=None, look=None, hat=True, legs=None, scale=1.0, lin=False, kiss=None):
    r = BK.build("pickles", "pickles_%d" % len(bpy.data.collections))
    hub = empty("frog_hub", (0, 0, 0), k.root)
    hub2 = empty("frog_sc", (0, 0, 0), hub)
    hub2.scale = (scale,) * 3
    r["root"].parent = hub2
    J = r["joints"]
    if lin and pose:
        pose = [[t, dict(p, lin=True)] for t, p in pose]
    put_pose(hub, pose, hop, 1.5, lambda t: ((0, 0, 0), (0, 0, 0), 1 + 0.015 * math.sin(t * 5)))
    mk = [[float(t), m] for t, m in (mouth or [[0, "smile"]])]
    tk = [[float(a), float(b)] for a, b in (talk or [])]
    if tk:                                                       # flap between open and smile while talking
        seq = []
        for i, (t, m) in enumerate(mk):
            seq.append([t, m])
        for a, b in tk:
            t, on = a, True
            while t < b:
                seq.append([t, "open" if on else "smile"])
                t += 0.13 if on else 0.09
                on = not on
            seq.append([b, [m for q, m in mk if q <= b][-1]])
        mk = sorted(seq, key=lambda q: q[0])
    swap({n: J[n] for n in ("smile", "open", "frown")}, mk)
    hk, ak, lk = fl(head or [[0, [0, 0, 0]]]), fl(arms or [[0, [0, 0]]]), fl(look or [[0, [0, 0]]])
    fk = [[float(a), float(b)] for a, b in (fly or [])]
    hp = [[float(a), float(b), int(n)] for a, b, n in (hop or [])]
    J["crown"].scale = (1, 1, 1) if hat else (0, 0, 0)
    if kiss is not None:                                         # a lipstick kiss on the cheek
        e = empty("kiss", (-0.30, 0.560, 0.135), J["head"])
        B = K.FB("kiss")
        rm = T.clay("kissm", "#e0184a", 0.35, 0, 0.5, 0.3, bump=0)
        for z, h in ((0.055, 1), (-0.055, -1)):
            B.tube([(-0.17, 0, 0), (-0.09, 0.012, z * (1.1 if h > 0 else 1.2)), (0, 0.014, z * (0.75 if h > 0 else 1.5)), (0.09, 0.012, z * (1.1 if h > 0 else 1.2)), (0.17, 0, 0)], [0.012, 0.042, 0.036, 0.042, 0.012], rm, 8)
        B.build(e)
        e.rotation_euler = (0, math.radians(14), 0)
        for f in range(1, END):
            e.scale = (0.85,) * 3 if (f - 1) / fps() >= float(kiss) else (0, 0, 0)
            key(e, "scale", f=f)
    for f in range(1, END):
        t = (f - 1) / fps()
        fy = any(a <= t <= b for a, b in fk)
        nod, tilt, turn = lerpk(hk, t)
        J["head"].rotation_euler = (math.radians(nod), math.radians(tilt), math.radians(turn))
        ra, la = lerpk(ak, t)
        lg = 0.0
        for a, b, n in hp:
            if a <= t <= b:
                u = (t - a) / (b - a) * n % 1.0
                lg = 62 * math.sin(math.pi * u)
                ra, la = ra + 40 * math.sin(math.pi * u), la + 40 * math.sin(math.pi * u)
        if fy:
            ra, la, lg = 120 + 40 * math.sin(t * 31), 120 + 40 * math.sin(t * 31 + 2), 60 + 25 * math.sin(t * 23)
        J["armR"].rotation_euler, J["armL"].rotation_euler = (math.radians(ra), math.radians(-0.12 * ra), 0), (math.radians(la), math.radians(0.12 * la), 0)
        J["legR"].rotation_euler, J["legL"].rotation_euler = (math.radians(-lg), 0, 0), (math.radians(-lg), 0, 0)
        J["cape"].rotation_euler = (math.radians(-(48 + 14 * math.sin(t * 27)) if fy else -(6 + 3 * math.sin(t * 3) + 0.5 * lg)), 0, 0)
        x, z = lerpk(lk, t)
        J["pupils"].location = (x * 0.055, 0, z * 0.05)
        bl = (t * 0.37 + 0.55) % 1.0
        J["pupils"].scale = (1, 1, 0.12 if bl < 0.04 else 1)
        for n in ("head", "armR", "armL", "legR", "legL", "cape"):
            key(J[n], "rotation_euler", f=f)
        key(J["pupils"], "location", f=f)
    return r


# ------------------------------------------------------------------ Bogg's things

def tub(k, slosh=None, mud=True, bubbles=22, long=1.0):
    m = W.mats()
    en, inn = T.clay("tub", "#f4f7f2", 0.14, 0, 0.6, 0.9, bump=0.0), T.clay("tub_in", "#dfe8e4", 0.2, 0, 0.6, 0.6, bump=0)
    g = K.flat("tub_brass", "#d9a441", 0.25, 0.6, 0.9)
    B = K.FB("tub")
    LX, LY, Z = 3.1 * long, 1.75, 2.35

    def sh(u, v, q=0.0):
        a = TAU * u
        s = (0.60 + 0.40 * math.sin(math.pi / 2 * v) ** 0.55) if v > 0 else 0.0
        s = max(0.0, math.sin(min(1, v * 1.25) * math.pi / 2)) ** 0.42
        rise = 0.75 * max(0, math.cos(a)) ** 2 * v ** 3
        return ((LX - q) * s * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)) * (1 + 0.10 * v * max(0, math.cos(a))), (LY - q) * s * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a)), 0.55 + (Z - 0.55) * v ** 1.15 + rise + (q if v < 0.5 else 0))
    B.grid(lambda u, v: sh(u, v), 56, 16, en)
    B.grid(lambda u, v: sh(u, v, 0.14), 56, 16, inn, flip=True)
    B.tube([Vector(sh(i / 56, 1.0, 0.07)) for i in range(57)], 0.17, en, 10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.tube([(sx * (2.0 * long - 0.35), sy * 0.70, 1.30), (sx * 2.0 * long, sy * 1.0, 0.90), (sx * (2.0 * long + 0.25), sy * 1.2, 0.58), (sx * (2.0 * long + 0.2), sy * 1.25, 0.25)], [0.30, 0.27, 0.20, 0.14], g, 12)
            ball(B, (sx * (2.0 * long + 0.22), sy * 1.3, 0.16), 0.20, g, 12)
    x = -LX - 0.15
    B.tube([(x, 0, 0.0), (x, 0, 3.0), (x + 0.10, 0, 3.4), (x + 0.45, 0, 3.55), (x + 0.75, 0, 3.4), (x + 0.80, 0, 3.15)], 0.12, g, 10)
    for s in (-1, 1):
        B.tube([(x, 0, 2.75), (x, s * 0.5, 2.75)], 0.07, g, 8)
        ball(B, (x, s * 0.55, 2.75), 0.13, m["cap_r"], 10)
    B.build(k.root)
    if not mud:
        return
    e = empty("tubmud", (0, 0, 2.02), k.root)
    mm = T.clay("tubmud", "#6b4526", 0.16, 0.05, 0.6, 0.7, bump=0.02)
    B = K.FB("tubmud")
    B.grid(lambda u, v: ((LX - 0.05) * v * math.copysign(abs(math.cos(TAU * u)) ** 0.8, math.cos(TAU * u)) * (1.0 + 0.07 * max(0, math.cos(TAU * u))), (LY - 0.05) * v * math.copysign(abs(math.sin(TAU * u)) ** 0.8, math.sin(TAU * u)),
                         0.05 * noise.noise((v * 3 * math.cos(TAU * u), v * 3 * math.sin(TAU * u), 2)) + 0.05 * v ** 6), 56, 10, mm, flip=True)
    r = random.Random(5)
    for i in range(bubbles):
        a, q = r.uniform(0, TAU), math.sqrt(r.random()) * 0.92
        ball(B, (q * (LX - 0.4) * math.cos(a), q * (LY - 0.35) * math.sin(a), 0.02), r.uniform(0.09, 0.26), mm, 12, (1, 1, 0.75))
    B.build(e)
    sk = fl(slosh or [[0, 0]])
    for f in range(1, END, 1):
        t = (f - 1) / fps()
        a = 0.35 + lerpk(sk, t) * 5
        e.rotation_euler = (math.radians(a * math.sin(t * 5.2)), math.radians(0.8 * a * math.sin(t * 4.1 + 1)), 0)
        e.location = (0, 0, 2.02 + 0.012 * math.sin(t * 6) * a)
        key(e, "location", "rotation_euler", f=f)


def splat(k, at=(0.0,), n=70, r=0.20, color="#6b4526", up=15.0, spread=6.0, ring=True, seed=3, g=40.0, floor=0.0):
    """A proper cartoon splash: a crown of blobs that fly up and fall down, and a ring that spreads."""
    rough = 0.08 if color.startswith("#a") else 0.2
    mm = T.clay("splat" + color, color, rough, 0.1, 0.6, 0.7, bump=0)
    rg = random.Random(seed)
    for j, a0 in enumerate(at):
        a0 = float(a0)
        obs = []
        for i in range(int(n * 1.5)):
            a, q = rg.uniform(0, TAU), rg.uniform(0.25, 1.0)
            v = Vector((math.cos(a) * spread * q, math.sin(a) * spread * q, up * rg.uniform(0.45, 1.0) * (1.15 - 0.35 * q)))
            B = K.FB("drop")
            s = r * 0.62 * rg.uniform(0.35, 1.5) ** 1.3
            ball(B, (0, 0, 0), s, mm, 9)
            e = empty("drop", (math.cos(a) * 0.6, math.sin(a) * 0.6, floor), k.root)
            B.build(e)
            obs.append((e, v, Vector(e.location)))
        rg_ = empty("ring", (0, 0, floor), k.root)
        if ring:
            B = K.FB("ring")
            B.tube([(math.cos(TAU * i / 40) * (1 + 0.05 * math.sin(i * 2)), math.sin(TAU * i / 40) * (1 + 0.05 * math.cos(i * 3)), 0) for i in range(41)], 0.10, mm, 8)
            B.build(rg_)
        f0 = int(a0 * fps()) + 1
        for e, v, p in obs:
            for f in range(max(1, f0 - 1), min(END, f0 + 60)):
                t = (f - 1) / fps() - a0
                if t < 0:
                    e.scale = (0, 0, 0)
                else:
                    q = p + v * t + Vector((0, 0, -0.5 * g * t * t))
                    vz = v.z - g * t
                    st = 1 + min(0.8, abs(vz) * 0.035)
                    e.location = q
                    e.scale = (1 / math.sqrt(st),) * 2 + (st,) if q.z > floor - 0.3 else (0, 0, 0)
                key(e, "scale", "location", f=f)
        for f in range(max(1, f0 - 1), min(END, f0 + 40)):
            t = (f - 1) / fps() - a0
            q = 0.6 + 7.5 * (1 - math.exp(-max(0, t) * 2.6))
            rg_.scale = (q, q, max(0.05, 1.6 * math.exp(-t * 3))) if 0 <= t < 1.4 else (0, 0, 0)
            key(rg_, "scale", f=f)


def pan(k, dirty=None, gleam=None, pose=None, R=1.15, warp=0.0, iron=True, sheen=False):
    """Frying pan: handle hangs down (-z), the shiny face looks +y. Origin = middle of the pan.
    iron = black cast-iron pan: thick lip, deep sloped side, two pour spouts, a flat handle with a hole (False: thin old one, looks like a magnifying glass)."""
    e = empty("pan", (0, 0, 0), k.root)
    m = bpy.data.materials.new("pan_face")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, L = K._N(nt), nt.links.new
    tc, nz, at, mr = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise"), N("ShaderNodeAttribute"), N("ShaderNodeMapRange")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.6, 6.0
    L(tc.outputs["Object"], nz.inputs["Vector"])
    at.attribute_type, at.attribute_name = "OBJECT", "dirty"
    L(N.math("ADD", N.math("MULTIPLY", nz.outputs["Fac"], 0.8), N.math("MULTIPLY", at.outputs["Fac"], 1.4)), mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value = 0.78, 0.86
    L(N.mix(mr.outputs[0], "#cfc8bd" if sheen else "#e6ebf2" if iron else "#f2f6fb", "#3a2a1c"), b.inputs["Base Color"])
    L(N.math("SUBTRACT", 1.0, mr.outputs[0]), b.inputs["Metallic"])
    L(N.math("MULTIPLY_ADD", mr.outputs[0], 0.6, 0.24 if sheen else 0.02), b.inputs["Roughness"])
    if sheen:                                                      # cartoon silver: two white stripes that slide over the metal
        sp, sa = N("ShaderNodeSeparateXYZ"), N("ShaderNodeAttribute")
        sa.attribute_type, sa.attribute_name = "OBJECT", "sheen"
        L(tc.outputs["Object"], sp.inputs[0])
        d = N.math("SUBTRACT", N.math("DIVIDE", N.math("ADD", N.math("MULTIPLY", sp.outputs[0], 0.78), N.math("MULTIPLY", sp.outputs[2], -0.62)), R * 0.8), sa.outputs["Fac"])
        band = lambda c, w: N.math("MINIMUM", 1.0, N.math("MAXIMUM", 0.0, N.math("DIVIDE", N.math("SUBTRACT", w, N.math("ABSOLUTE", N.math("SUBTRACT", d, c))), 0.035)))
        b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        L(N.math("MULTIPLY", N.math("ADD", band(0.0, 0.20), band(0.36, 0.07)), 0.55), b.inputs["Emission Strength"])
    st, hd, g = K.flat("pan_steel", "#3b4048", 0.25, 0.6, 0.85), T.clay("pan_handle", "#8a4a22", 0.45, 0, 0.5, 0.3), K.flat("pan_brass", "#e0a840", 0.25, 0.6, 0.9)
    B = K.FB("pan")
    n = 56
    RF = R * (0.80 if iron else 0.98)                              # radius of the shiny part
    if iron:
        n, dp = 72, 0.34 * R
        st = K.flat("pan_iron", "#2b2d33", 0.38, 0.35, 0.7)
        lipm = K.flat("pan_lip", "#50545e", 0.28, 0.6, 0.8)
        spout = lambda a, q: q * (1 + 0.075 * max(0.0, 1 - (min(abs(a), abs(a - math.pi), abs(a - TAU)) / 0.24) ** 2))
        rings = [(R * 0.795, 0.035, 0), (R * 0.84, 0.05, 0), (R * 0.98, dp - 0.05, 1), (R * 1.0, dp, 1), (R * 1.055, dp + 0.012, 1), (R * 1.085, dp - 0.04, 1), (R * 1.07, dp - 0.11, 1), (R * 0.93, -0.08, 0), (R * 0.86, -0.13, 0), (0.0, -0.13, 0)]
        lp = [[(spout(TAU * i / n, q) if sp else q) for i in range(n)] for q, _, sp in rings]
        for j in range(len(rings) - 1):
            vs = [(lp[c][i] * math.cos(TAU * i / n), rings[c][1], lp[c][i] * math.sin(TAU * i / n)) for c in (j, j + 1) for i in range(n)]
            B.add(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [[(0, 0)] * 4] * n, lipm if j in (3, 4) else st)
        hy, w0 = dp * 0.55, 0.30 * R / 1.15                         # flat handle: wide, narrow, wide, then the loop with the hole
        zs = [-R * 0.98, -R * 1.10, -R - 0.55, -R - 1.15, -R - 1.45]
        ws = [w0 * 1.5, w0 * 1.0, w0 * 0.72, w0 * 0.78, w0 * 0.92]
        for (z0, a0), (z1, a1) in zip(zip(zs, ws), list(zip(zs, ws))[1:]):
            c = [(-a0, z0), (a0, z0), (a1, z1), (-a1, z1)]
            h = 0.10
            vs = [(x, hy + h, z) for x, z in c] + [(x, hy - h, z) for x, z in c]
            B.add(vs, [(0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (4, 0, 3, 7)], [[(0, 0)] * 4] * 4, st)
        zc = -R - 1.80
        for sx in (-1, 1):                                         # soft raised edges
            B.tube([(sx * a_, hy, z_) for z_, a_ in zip(zs + [zc], ws + [w0 * 0.98])], [0.115] * 6, st, 10)
        B.tube([(w0 * 0.98 * math.cos(TAU * (i + 5) / 24), hy, zc + 0.40 * math.sin(TAU * (i + 5) / 24)) for i in range(27)], 0.125, st, 12)
        prof = []
    else:
        prof = [(R * 0.98, 0.26), (R * 1.03, 0.24), (R * 1.0, 0.10), (R * 0.90, -0.06), (0.0, -0.10)]
    for (q0, y0), (q1, y1) in zip(prof, prof[1:]):
        vs = [(q0 * math.cos(TAU * i / n), y0, q0 * math.sin(TAU * i / n)) for i in range(n)] + [(q1 * math.cos(TAU * i / n), y1, q1 * math.sin(TAU * i / n)) for i in range(n)]
        B.add(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [[(0, 0)] * 4] * n, st)
    if not iron:
      B.tube([(0, 0.05, -R * 0.98), (0, 0.05, -R - 0.5), (0, 0.05, -R - 0.9)], [0.11, 0.10, 0.10], st, 12)
      B.tube([(0, 0.05, -R - 0.80), (0, 0.05, -R - 0.9), (0, 0.05, -R - 1.7), (0, 0.05, -R - 2.0)], [0.13, 0.17, 0.19, 0.14], hd, 14)
      ball(B, (0, 0.05, -R - 2.05), 0.14, g, 12)
    B.build(e)
    me = bpy.data.meshes.new("pan_face")
    vs, fs, C = [(0, 0.03 + warp * math.sin(0.6), 0)], [], 14 if warp else 6
    for j in range(1, C + 1):
        q = RF * j / C
        vs += [(q * math.cos(TAU * i / n), 0.03 + ((0.02 if iron else 0.21) if j == C else (0.012 if iron else 0.05) * (j / C) ** 4 + warp * math.sin(q * math.sin(TAU * i / n) * 3.1 + 0.6)), q * math.sin(TAU * i / n)) for i in range(n)]
    for i in range(n):
        fs.append((0, 1 + (i + 1) % n, 1 + i))
        for j in range(C - 1):
            a, c = 1 + j * n + i, 1 + j * n + (i + 1) % n
            fs.append((a, c, c + n, a + n))
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    fo = S._link(bpy.data.objects.new("pan_face", me))
    fo.parent = e
    put_pose(e, pose)
    dk, gl = fl(dirty or [[0, 0]]), [float(t) for t in (gleam or [])]
    star = empty("gleam", (0.35 * RF, 0.46, 0.40 * RF), e)
    B = K.FB("star")
    gm = K.glow("fk_flamestar", "#fffdf0", 7.0)
    for a, L_ in ((0, 1.0), (90, 1.0), (45, 0.45), (135, 0.45)):
        q = math.radians(a)
        d, o = Vector((math.cos(q), 0, math.sin(q))), Vector((-math.sin(q), 0, math.cos(q)))
        B.add([(d * L_)[:], (o * 0.055)[:], (-d * L_)[:], (-o * 0.055)[:]], [(0, 1, 2, 3)], [[(0, 0)] * 4], gm)
        B.add([(d * L_)[:], (o * 0.055)[:], (-d * L_)[:], (-o * 0.055)[:]], [(3, 2, 1, 0)], [[(0, 0)] * 4], gm)
    B.build(star)
    bpy.context.view_layer.update()
    for o in star.children_recursive:                              # or the pan shows five more of them, bent
        o.visible_glossy = o.visible_diffuse = False
    for f in range(1, END):
        t = (f - 1) / fps()
        fo["dirty"] = lerpk(dk, t)
        fo.keyframe_insert('["dirty"]', frame=f)
        if sheen:
            fo["sheen"] = -0.75 + 0.62 * t
            fo.keyframe_insert('["sheen"]', frame=f)
        q = max([math.sin(math.pi * min(1, max(0, (t - a) / 0.55))) for a in gl] + [0.0])
        star.scale = (q * 0.62,) * 3
        star.rotation_euler = (0, 0.3 + t * 0.35, 0)
        key(star, "scale", "rotation_euler", f=f)
    return e


def towels(k, n=4, L=8.0, H=4.6, names=("BOGG",), wind=1.0):
    m = W.mats()
    B = K.FB("tline")
    for s in (-1, 1):
        B.tube([(s * L / 2, 0, -1), (s * L / 2 + 0.1 * s, 0, H + 0.3)], [0.2, 0.15], m["post"], 9)
    f = lambda x: H - 0.35 * (1 - (2 * x / L) ** 2)
    B.tube([(L * (i / 20 - 0.5), 0, f(L * (i / 20 - 0.5))) for i in range(21)], 0.045, m["rope"], 6)
    B.build(k.root)
    cols = [("#e8574a", "#fff2dc"), ("#4aa8c8", "#fff2dc"), ("#f0b83a", "#fff2dc"), ("#8a6ad0", "#fff2dc")]
    w = (L - 1.0) / n
    for i in range(int(n)):
        x = -L / 2 + 0.5 + w * (i + 0.5)
        e = empty("towel", (x, 0, f(x)), k.root)
        c1, c2 = cols[i % 4]
        a, b = T.coat_mat("tw" + c1, c1, 0.8), T.coat_mat("tw" + c2, c2, 0.8)
        B = K.FB("towel")
        ww, hh = w * 0.84, 2.7
        for j in range(9):
            v0, v1 = j / 9, (j + 1) / 9
            B.grid(lambda u, v, v0=v0, v1=v1: ((u - .5) * ww, 0.10 * math.sin(u * 9 + i) * (v0 + (v1 - v0) * v) + 0.03, -hh * (v0 + (v1 - v0) * v)), 14, 2, b if j in (6, 7) and False or j in (1, 7) else a)
        B.build(e)
        if i < len(names):
            W.text(names[i], 0.62, b, e, (0, 0.12, -1.35), depth=0.01)
        for f_ in range(1, END, 3):
            t = (f_ - 1) / fps()
            e.rotation_euler = (math.radians(wind * (5 * math.sin(t * 2.1 + i) + 2 * math.sin(t * 4.3 + 2 * i))), 0, 0)
            key(e, "rotation_euler", f=f_)


def wcake(k, pose=None, tiers=3):
    e = empty("wcake", (0, 0, 0), k.root)
    ic, pk = T.clay("wc_ice", "#fffaf2", 0.35, 0.2, 0.4, 0.3, bump=0.02), T.clay("wc_pink", "#f59ab8", 0.35, 0.2, 0.4, 0.3)
    m = W.mats()
    B = K.FB("wcake")
    B.tube([(0, 0, 0), (0, 0, 0.12)], [1.75, 1.70], K.flat("wc_plate", "#e8c060", 0.25, 0.6, 0.9), 40)
    z, r = 0.12, random.Random(2)
    for i in range(tiers):
        q, h = 1.45 - 0.42 * i, 0.85
        B.tube([(0, 0, z), (0, 0, z + 0.05), (0, 0, z + h - 0.10), (0, 0, z + h - 0.02), (0, 0, z + h)], [q - 0.05, q, q, q - 0.05, q - 0.15], ic, 44)
        for j in range(18):
            a = TAU * j / 18
            ball(B, (q * math.cos(a), q * math.sin(a), z + 0.09), 0.115, pk, 8)
            b_ = TAU * (j + 0.5) / 18
            B.tube([(1.01 * q * math.cos(a + (b_ - a) * 2 * v / 6), 1.01 * q * math.sin(a + (b_ - a) * 2 * v / 6), z + h - 0.12 - 0.16 * math.sin(math.pi * v / 6)) for v in range(7)], 0.035, pk, 6)
        z += h
    for s, c in ((-0.17, "#2c2f44"), (0.17, "#ffffff")):             # tiny couple on top
        mm = T.clay("wc" + c, c, 0.5, 0.05)
        B.box((s, 0, z + 0.20), (0.24, 0.16, 0.40), mm, ch=0.03)
        B.box((s, 0, z + 0.50), (0.17, 0.16, 0.17), T.clay("wc_skin", "#eab996", 0.5, 0.1), ch=0.04)
    B.build(e)
    put_pose(e, pose)


def mudpie(k, n=1, dx=1.9, steam=True):
    m = W.mats()
    crust, mud = T.clay("mp_crust", "#c98a4a", 0.7, 0, 0.2, bump=0.12, scale=14), T.clay("mp_mud", "#5a3a20", 0.18, 0.05, 0.6, 0.7, bump=0.03)
    for i in range(int(n)):
        x = (i - (n - 1) / 2) * dx
        e = empty("pie", (x, 0.1 * (-1) ** i, 0), k.root)
        B = K.FB("pie")
        B.tube([(0, 0, 0), (0, 0, 0.04), (0, 0, 0.30)], [0.58, 0.64, 0.84], K.flat("mp_tin", "#cfd6de", 0.3, 0.5, 0.8), 32)
        B.tube([(0.84 * math.cos(TAU * j / 48), 0.84 * math.sin(TAU * j / 48), 0.33 + 0.035 * math.cos(j * TAU / 4)) for j in range(49)], 0.105, crust, 9)
        B.grid(lambda u, v: (0.80 * v * math.cos(TAU * u), 0.80 * v * math.sin(TAU * u), 0.32 + 0.20 * (1 - v * v) + 0.03 * math.sin(u * 40 + v * 9)), 40, 8, mud, flip=True)
        W.mushroom(B, (0, 0, 0.48), 0.42, 0.26, ("cap_r", "cap_o", "cap_p")[i % 3], m, i + 3)
        for j in range(3):
            a = TAU * j / 3 + 0.5
            W.leaf(B, (0.1 * math.cos(a), 0.1 * math.sin(a), 0.52), (math.cos(a), math.sin(a), 0.2), (0, 0, 1), 0.42, 0.22, m["fern"], 0.8, 0.2)
        B.build(e)


def crowd(k, spots=None, n=60, area=(-20, -10, 20, 6), seed=4, bob=0.25, who=None, faces=("happy", "talk", "grin", "joy"), keep=(), speed=3.0):
    """Townspeople as copies of a few built ones (cheap). keep = [[x, y, r], ...] places left empty."""
    r = random.Random(seed)
    who = list(who or ["fairy_v%d" % i for i in range(1, 7)] + ["nosey", "frizz", "fbaker", "bride", "groom", "mimi"])
    who = [w.replace("fairy_", "") for w in who]
    protos = []
    for i, w in enumerate(who):
        rig = BK.build(w, "cr_%s_%d" % (w, len(bpy.data.collections)))
        J, P = rig["joints"], rig["parts"]
        q = r.uniform(-1, 1)
        J["Right Arm"].rotation_euler = (math.radians(r.choice((10, 60, 150, 165))), 0, math.radians(8))
        J["Left Arm"].rotation_euler = (math.radians(r.choice((0, 20, 70, 155))), 0, math.radians(-8))
        J["Head"].rotation_euler = (0, 0, math.radians(18 * q))
        mt = P["Head"].data.materials[0]
        for nd in mt.node_tree.nodes:
            if nd.type == "TEX_IMAGE":
                nd.image = bpy.data.images.load(BK.face_path(rig["data"], faces[i % len(faces)]), check_existing=True)
        col = rig["collection"]
        protos.append(col)
        for c in list(bpy.data.collections):                         # keep it out of the scene, only copies are drawn
            if col.name in c.children:
                c.children.unlink(col)
        sc = bpy.context.scene.collection
        if col.name in sc.children:
            sc.children.unlink(col)
    if spots is None:
        spots, tries = [], 0
        while len(spots) < n and tries < 20000:
            tries += 1
            x, y = r.uniform(area[0], area[2]), r.uniform(area[1], area[3])
            if any((x - a) ** 2 + (y - b) ** 2 < 7.5 for a, b, *_ in spots) or any(math.hypot(x - a, y - b) < c for a, b, c in keep):
                continue
            spots.append([x, y, r.uniform(-50, 50)])
    for i, sp_ in enumerate(spots):
        x, y, yaw = sp_[:3]
        z = sp_[3] if len(sp_) > 3 else 0.0
        o = bpy.data.objects.new("crowd", None)
        o.instance_type, o.instance_collection = "COLLECTION", protos[i % len(protos)]
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location, o.rotation_euler = k.root, (x, y, z), (0, 0, math.radians(yaw))
        s = r.uniform(0.9, 1.08)
        o.scale = (s,) * 3
        ph, sp = r.uniform(0, TAU), r.uniform(0.8, 1.2) * speed
        if bob:
            for f in range(1, END, 2):
                t = (f - 1) / fps()
                o.location = (x, y, z + bob * abs(math.sin(t * sp + ph)))
                o.rotation_euler = (0, math.radians(3 * math.sin(t * sp + ph)), math.radians(yaw + 5 * math.sin(t * sp * 0.5 + ph)))
                key(o, "location", "rotation_euler", f=f)


def hearts(k, at=(0.0,), n=7, color="#f5204f", s=0.25, up=3.2):
    m = T.clay("heart" + color, color, 0.2, 0.05, 0.6, 0.6, bump=0)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = S.hexcol(color)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.10
    r = random.Random(7)
    for a0 in at:
        for i in range(int(n)):
            t0 = float(a0) + 0.10 * i
            e = empty("heart", (0, 0, 0), k.root)
            B = K.FB("heart")
            hp = lambda a: Vector((16 * math.sin(a) ** 3, 0, 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) / 16
            B.grid(lambda u, v: (hp(TAU * u) * math.sin(math.pi * v) + Vector((0, 0.42 * math.cos(math.pi * v), 0.1 * math.sin(math.pi * v))))[:], 36, 10, m)
            B.build(e)
            x, w, q = r.uniform(-1.4, 1.4), r.uniform(2, 4), s * r.uniform(0.7, 1.25)
            for f in range(1, END, 1):
                t = (f - 1) / fps() - t0
                sc = q * min(1, max(0, t) / 0.15) * (1 if t < 1.3 else max(0, 1 - (t - 1.3) / 0.3))
                e.scale = (sc,) * 3
                e.location = (x * min(1, max(0, t) * 1.5) + 0.2 * math.sin(t * w), 0.3, up * max(0, t) / 1.4)
                e.rotation_euler = (0, 0.25 * math.sin(t * w), 0)
                key(e, "scale", "location", "rotation_euler", f=f)


def sink(k, keys=None):
    o = bpy.data.objects.get("bog_house")
    if not o:
        return
    b, br, ks = tuple(o.location), tuple(o.rotation_euler), fl(keys or [[0, [0, 0, 0]]])
    for f in range(1, END):
        t = (f - 1) / fps()
        dz, rx, ry = lerpk(ks, t)
        o.location = (b[0], b[1], b[2] + dz)
        o.rotation_euler = (br[0] + math.radians(rx), br[1] + math.radians(ry), br[2])
        key(o, "location", "rotation_euler", f=f)


def rope_post(k, lines=("HELLO",), size=0.7, w=4.0, h=1.5, post=3.2, tilt=4, color="#5a1d12"):
    W.sign(W.mats(), k.root, list(lines), w, h, post, (0, 0, 0), 0, tilt, size, color)


# ------------------------------------------------------------------ people in the air

def _size(who):
    import fairykit
    return float(fairykit.DESIGNS[who.replace("fairy_", "")]["size"])


def flyer(k, who="nosey", at=0.5, load=None, z0=1.22, v=(0, -4, 34), g=30.0, spin=(300, 40, 0), faces=None, start=(0, 0, 0), floor=None, calm=False, end=None, stand=None, fall=None, seed=0, arms=None):
    """fall = [x, y, z]: no pad, the person is already in the air there at second `at` and flies with v."""
    who = who.replace("fairy_", "")
    r = XP.toon(k, who, None, faces)
    J, root = r["joints"], r["root"]
    h = 2.55 * _size(who)
    lk, at, v, g = fl(load or [[0, 0]]), float(at), [float(q) for q in v], float(g)
    c0 = Vector([float(q) for q in fall]) if fall else None
    from mathutils import Euler
    for f in range(1, END):
        t = (f - 1) / fps()
        q = t - at
        if fall is None and q < 0:                               # standing on the plate
            ld = lerpk(lk, t)
            z = 0.95 * (1 - 0.62 * ld) + z0 - 0.95
            root.location, root.rotation_euler = (0, 0, z), [math.radians(a) for a in start]
            sq = 1 - 0.10 * ld
            root.scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
            A = dict(ra=[10 + 45 * ld, 0, 14 + 20 * ld], la=[10 + 45 * ld, 0, -14 - 20 * ld], rl=[0, 0, 0], ll=[0, 0, 0], head=[0, 0, 0])
            if stand:
                A.update({a: lerpk(fl(w), t) for a, w in stand.items()})
        else:
            q = max(0.0, q)
            c = (c0 if fall else Vector((0, 0, z0 + h))) + Vector((v[0] * q, v[1] * q, v[2] * q - 0.5 * g * q * q))
            e = Euler([math.radians(start[i] + spin[i] * q) for i in range(3)])
            root.location, root.rotation_euler = c - e.to_matrix() @ Vector((0, 0, h)), e
            st = 1 + (0.28 * math.exp(-q * 7) if fall is None else 0.0)
            root.scale = (1 / math.sqrt(st), 1 / math.sqrt(st), st)
            w = 23 + seed
            if calm:
                A = dict(ra=[6, 0, 14], la=[6, 0, -14], rl=[0, 0, 0], ll=[0, 0, 0], head=[0, 0, 0])
            else:
                A = dict(ra=[120 + 48 * math.sin(t * w), 0, 26 + 16 * math.cos(t * w)], la=[120 + 48 * math.sin(t * w + 2.4), 0, -26 - 16 * math.cos(t * w + 2.4)], rl=[34 * math.sin(t * w * 0.8), 0, 8], ll=[-34 * math.sin(t * w * 0.8), 0, -8], head=[-8, 0, 6 * math.sin(t * 9)])
            if arms and calm:
                A.update({a: [float(z) for z in w_] for a, w_ in arms.items()})
            if (floor is not None and c.z < float(floor) and q > 0.1) or (end is not None and t > float(end)):
                root.scale = (0, 0, 0)
        for a, e_ in A.items():
            J[XP.JN[a]].rotation_euler = [math.radians(z) for z in e_]
            key(J[XP.JN[a]], "rotation_euler", f=f)
        key(root, "location", "rotation_euler", "scale", f=f)
    return r


def mudpool(k, rx=3.0, ry=2.0, bubbles=9, color="#6b4526", ripple=None):
    mm = T.clay("mudpool" + color, color, 0.10, 0.03, 0.7, 0.8, bump=0.02, scale=3)
    B, r = K.FB("mudpool"), random.Random(int(rx * 10))
    edge = lambda a: 1 + 0.10 * math.sin(3 * a + 1) + 0.06 * math.sin(5 * a + rx)
    B.grid(lambda u, v: (rx * v * edge(TAU * u) * math.cos(TAU * u), ry * v * edge(TAU * u) * math.sin(TAU * u), 0.10 + 0.13 * math.exp(-((v - 0.90) / 0.07) ** 2) - 0.34 * T.smooth(0.92, 1.0, v) + 0.03 * noise.noise((v * 4 * math.cos(TAU * u), v * 4 * math.sin(TAU * u), rx))), 64, 26, mm, flip=True)
    B.build(k.root)
    for i in range(int(bubbles)):                                # bubbles swell and pop
        a, q, s, ph, pr = r.uniform(0, TAU), 0.8 * math.sqrt(r.random()), r.uniform(0.12, 0.30), r.random(), r.uniform(0.8, 1.6)
        e = empty("bub", (rx * q * math.cos(a), ry * q * math.sin(a), 0.09), k.root)
        B = K.FB("bub")
        ball(B, (0, 0, 0), s, mm, 14, (1, 1, 0.8))
        B.build(e)
        for f in range(1, END, 1):
            u = ((f - 1) / fps() / pr + ph) % 1.0
            z = math.sin(math.pi * 0.5 * min(1, u / 0.9)) if u < 0.93 else 0.0
            e.scale = (z,) * 3
            key(e, "scale", f=f)


def lilypad(k, r=1.0, flower=None, pose=None, seed=3):
    e = empty("lpad", (0, 0, 0), k.root)
    for me in W.pad_mesh(int(seed), W.mats(), float(r), flower):
        o = S._link(bpy.data.objects.new("lpad", me))
        o.parent = e
    put_pose(e, pose)


def shroom(k, h=1.2, r=0.8, cap="cap_r", pose=None, bite=None, seed=4):
    e = empty("shroom", (0, 0, 0), k.root)
    B = K.FB("shroom")
    W.mushroom(B, (0, 0, 0), h, r, cap, W.mats(), int(seed))
    B.build(e)
    if bite is not None:                                         # chomp: it jumps smaller at every bite
        ts = [float(t) for t in bite]
        for f in range(1, END):
            t = (f - 1) / fps()
            q = max(0.0, 1 - 0.26 * sum(1 for a in ts if a <= t))
            e.scale = (q, q, max(0.2, q))
            key(e, "scale", f=f)
    put_pose(e, pose)


def bather(k, who="v1", faces=None, pose=None, color="#e8574a", turban=True, name=None):
    import fairykit
    who = who.replace("fairy_", "")
    BK.DESIGNS.update(fairykit.DESIGNS)
    if turban:
        BK.DESIGNS[who + "_bath"] = dict(fairykit.DESIGNS[who], hat_style=None)
        who += "_bath"
    r = XP.toon(k, who, pose, faces)
    D, P = r["data"], r["parts"]
    hd = P["Head"]
    hub = next((o for o in bpy.data.objects if "_hub" in o.name and o.name.startswith(who) and o.parent == hd.parent), hd)
    tw, td = D.get("tw", 2.0), D.get("td", 1.0)
    m, m2 = T.coat_mat("bt" + color, color, 0.8), T.coat_mat("bt_w", "#fff2dc", 0.8)
    To = P["Torso"]
    o = T._obj("bt_wrap", BK.rbox((tw + 0.30, td + 0.34, 2.5), 0.12, 4), m, To, r["collection"], (0, 0, -0.75))
    for z in (0.20, -1.72):
        T._obj("bt_str", BK.rbox((tw + 0.33, td + 0.37, 0.20), 0.05), m2, To, r["collection"], (0, 0, z))
    if turban:
        B = K.FB("turban")
        for i in range(5):
            B.tube([((0.66 - 0.10 * i) * math.cos(TAU * j / 28), -0.02 + (0.66 - 0.10 * i) * math.sin(TAU * j / 28), 0.42 + 0.20 * i + 0.09 * math.cos(TAU * j / 28 + i)) for j in range(29)], 0.17, m if i % 2 == 0 else m2, 10)
        ball(B, (0.0, 0.0, 0.75), 0.52, m, 18)
        B.tube([(0.0, 0.62, 0.55), (0.12, 0.74, 0.80), (0.05, 0.62, 1.05), (0, 0.30, 1.25)], [0.10, 0.20, 0.18, 0.06], m, 10)
        T._fb_objs(B, hub, r["collection"])
    return r


def garland(k, a=(-8, 0, 8), b=(8, 0, 8), sag=1.6, n=14, lights=False):
    a, b = Vector([float(q) for q in a]), Vector([float(q) for q in b])
    f = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    m = W.mats()
    cols = [T.coat_mat("gl%d" % i, c, 1.0) for i, c in enumerate(("#f05a78", "#ffd24a", "#4fb0f0", "#fff6e6"))]
    B = K.FB("garland")
    B.tube([f(i / 24) for i in range(25)], 0.045, m["rope"], 5)
    gl = [K.glow("gl_flame%d" % i, c, 3.0) for i, c in enumerate(("#ffd070", "#ff9a6a", "#a0e8ff"))]
    for i in range(int(n)):
        t = (i + 0.5) / n
        p, d = f(t), (f(min(1, t + 0.01)) - f(max(0, t - 0.01))).normalized()
        if lights:
            B.tube([p, p - Vector((0, 0, 0.18))], 0.05, m["iron"], 6)
            ball(B, p - Vector((0, 0, 0.32)), 0.19, gl[i % 3], 12, (1, 1, 1.25))
        else:
            w = (b - a).length / n * 0.40
            for y in (0.0, -0.02):
                vs = [(p - d * w + Vector((0, y, 0)))[:], (p + d * w + Vector((0, y, 0)))[:], (p + Vector((0, 0.05 + y, -1.15)))[:]]
                B.add(vs, [(0, 1, 2) if y == 0 else (2, 1, 0)], [[(0, 0), (1, 0), (.5, 1)]], cols[i % 4])
    B.build(k.root)


def ptable(k, w=7.0, d=2.4, h=2.3):
    m = W.mats()
    B = K.FB("ptable")
    for i in range(4):
        B.box((0, -d / 2 + d * (i + .5) / 4, h), (w + 0.2 * math.sin(i * 3), d / 4 * 0.94, 0.20), m["planks"], ch=0.03, jit=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.tube([(sx * (w / 2 - 0.5), sy * (d / 2 - 0.35), -0.4), (sx * (w / 2 - 0.6), sy * (d / 2 - 0.4), h)], [0.20, 0.16], m["post"], 8)
        B.box((sx * (w / 2 - 0.55), 0, h - 0.7), (0.18, d - 0.7, 0.24), m["wall2"], ch=0.03)
    B.build(k.root)


def confetti(k, at=(0.0,), n=70, r=5.0, up=9.0, z=0.0):
    rg = random.Random(11)
    cols = [T.clay("cf%d" % i, c, 0.5, 0) for i, c in enumerate(("#f05a78", "#ffd24a", "#4fb0f0", "#8ad04a", "#ffffff"))]
    for a0 in at:
        for i in range(int(n)):
            a, q = rg.uniform(0, TAU), rg.uniform(0.2, 1)
            e = empty("cf", (0, 0, 0), k.root)
            B = K.FB("cf")
            B.box((0, 0, 0), (0.22, 0.02, 0.32), cols[i % 5])
            B.build(e)
            vx, vy, vz, w, ph = math.cos(a) * r * q, math.sin(a) * r * q * 0.6, up * rg.uniform(0.6, 1.1), rg.uniform(4, 11), rg.uniform(0, 6)
            for f in range(1, END, 1):
                t = (f - 1) / fps() - float(a0)
                if t < 0 or t > 4:
                    e.scale = (0, 0, 0)
                else:
                    e.scale = (1, 1, 1)
                    d = 1 - math.exp(-t * 2.2)
                    e.location = (vx * d + 0.25 * math.sin(t * w * 0.6 + ph), vy * d, z + vz * d - 1.9 * t)
                    e.rotation_euler = (t * w + ph, t * w * 0.7, ph)
                key(e, "scale", "location", "rotation_euler", f=f)


SWAMP = dict(mirror=mirror, boing=boing, frog=frog, tub=tub, splat=splat, pan=pan, towels=towels, wcake=wcake, mudpie=mudpie, crowd=crowd, hearts=hearts, sink=sink, rope_post=rope_post, flyer=flyer, mudpool=mudpool, lilypad=lilypad, shroom=shroom, bather=bather, garland=garland, ptable=ptable, confetti=confetti)
