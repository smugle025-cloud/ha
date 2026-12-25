"""The fairy-tale cast of "Too Ugly? Boing!", in the same block style as blockkit.py (classic Roblox bodies and faces, film
quality clothes). Everything here is original.
bogg      a big lavender swamp troll: moss for hair with mushrooms and a flower in it, two tusks, patched dungarees, bare feet
pickles   a small round-eyed frog with a paper crown and a leaf cape
nosey, frizz, fbaker, king, bride, groom, mimi (kisses the frog), and villagers v1..v6"""
import math
import random

from mathutils import Vector

import blockkit as BK
import filmkit as K
import swampkit as W
import toonkit as T

TAU = 2 * math.pi
rbox = BK.rbox


def _wm(k, key, name):
    """A swampkit leaf or flower material (shared)."""
    return W.mats()[name]


# ------------------------------------------------------------------ Bogg

def patch(k, parent, c, w, h, color, rot=0, ax="y"):
    o = k.box(parent, (w, 0.05, h) if ax == "y" else (0.05, w, h), c, k.cloth("patch" + color, color, 0.7), 0.02)
    o.rotation_euler = (0, math.radians(rot), 0) if ax == "y" else (math.radians(rot), 0, 0)
    st = k.clay("stitch", "#f3e6c8", 0.8, 0)
    B = K.FB("stitches")
    for (dx, dz, a) in [(q * w * 0.36, s * h / 2, 90) for q in (-1, 0, 1) for s in (-1, 1)] + [(s * w / 2, q * h * 0.3, 0) for q in (-1, 1) for s in (-1, 1)]:
        L = 0.055
        v = Vector((0, 0, L)) if a == 90 else Vector((L, 0, 0))
        if ax == "x":
            v = Vector((0, v.x, v.z))
        p = Vector((dx, 0.035, dz)) if ax == "y" else Vector((0.035, dx, dz))
        B.tube([p - v, p + v], 0.014, st, 5)
    k.fb(B, o)
    return o


def bogg_torso(k, To, tw, td):
    den, dk = k.cloth("den", "#8a5a34"), k.cloth("den2", "#6b4226")
    k.box(To, (tw + 0.10, td + 0.10, 0.98), (0, 0, -0.53), den, 0.07)                       # dungarees up to the tummy, bib in front
    k.box(To, (tw * 0.62, 0.10, 0.92), (0, td / 2 + 0.05, 0.36), den, 0.04)
    k.box(To, (tw * 0.64, 0.05, 0.10), (0, td / 2 + 0.115, 0.76), dk, 0.02)
    bt = k.clay("button", "#e8b440", 0.3, 0, 0.6, 0.4)
    for s in (-1, 1):                                                                       # straps, one has come loose
        if s > 0:
            k.box(To, (0.30, 0.08, 0.40), (s * tw * 0.25, td / 2 + 0.05, 0.86), den, 0.03)
            k.box(To, (0.30, td + 0.16, 0.08), (s * tw * 0.25, 0, 1.03), den, 0.03)
            k.box(To, (0.30, 0.08, 1.1), (s * tw * 0.25, -td / 2 - 0.05, 0.50), den, 0.03)
        else:
            o = k.box(To, (0.28, 0.08, 0.72), (s * tw * 0.36, td / 2 + 0.12, 0.52), den, 0.03)
            o.rotation_euler = (math.radians(-10), math.radians(-34), 0)
        B = K.FB("btn")
        B.tube([(s * tw * 0.25, td / 2 + 0.08, 0.70), (s * tw * 0.25, td / 2 + 0.15, 0.70), (s * tw * 0.25, td / 2 + 0.17, 0.70)], [0.12, 0.12, 0.08], bt, 20)
        k.fb(B, To)
    k.box(To, (0.66, 0.06, 0.44), (0, td / 2 + 0.12, 0.30), dk, 0.03)                       # pocket with a spare mushroom
    B = K.FB("pocketshroom")
    W.mushroom(B, (0.12, td / 2 + 0.10, 0.36), 0.34, 0.20, "cap_r", W.mats(), 5, (6, 12))
    k.fb(B, To)
    patch(k, To, (-0.78, td / 2 + 0.07, -0.42), 0.52, 0.46, "#c8463a", 8)
    patch(k, To, (0.72, td / 2 + 0.07, -0.62), 0.42, 0.40, "#d9a83a", -10)
    B = K.FB("belt")
    ring = [(math.copysign(min(abs(1.45 * math.cos(a)), tw / 2 + 0.09), math.cos(a)), math.copysign(min(abs(0.95 * math.sin(a)), td / 2 + 0.10), math.sin(a)), -0.10 + 0.02 * math.sin(5 * a)) for a in [TAU * i / 40 for i in range(41)]]
    B.tube(ring, 0.075, W.mats()["rope"], 8)
    B.tube([(-0.20, td / 2 + 0.14, -0.12), (-0.26, td / 2 + 0.17, -0.40), (-0.22, td / 2 + 0.16, -0.66)], [0.07, 0.06, 0.07], W.mats()["rope"], 7)
    k.fb(B, To)


def bogg_arm(k, A, s, w):
    sh = k.m.setdefault("shirt", T.flannel(k.name + "_shirt", "#e0a62e", "#fff0c4", "#8d5a1c"))
    k.box(A, (w * 1.04, 1.04, 0.84), (0, 0, 0.60), sh, 0.09)
    k.box(A, (w * 1.10, 1.10, 0.20), (0, 0, 0.16), k.cloth("cuff", "#b9801f"), 0.05)
    B = K.FB("nails")
    for i in range(3):
        B.box(((i - 1) * 0.28 * w, w * 0.50, -0.86), (0.17, 0.05, 0.14), k.clay("nail", "#efe0b8", 0.4, 0, 0.5), ch=0.02)
    k.fb(B, A)
    B = K.FB("warts")
    for (x, y, z) in ((s * 0.51 * w, 0.18, -0.35), (s * 0.51 * w, -0.12, -0.75), (s * 0.12, 0.50 * w, -0.60)):
        B.push((x, y, z)); B.grid(lambda u, v: (0.085 * math.sin(math.pi * v) * math.cos(TAU * u), 0.085 * math.sin(math.pi * v) * math.sin(TAU * u), 0.085 * math.cos(math.pi * v)), 12, 8, k.clay("wart", "#7a62b0", 0.5, 0.05), flip=True); B.pop()
    k.fb(B, A)


def bogg_leg(k, G, s, w):
    den = k.cloth("den", "#8a5a34")
    k.box(G, (w * 1.05, 1.24, 1.06), (0, 0, 0.44), den, 0.07)
    k.box(G, (w * 1.12, 1.31, 0.20), (0, 0, -0.10), k.cloth("den2", "#6b4226"), 0.05)
    if s > 0:
        patch(k, G, (0.05, 0.64, 0.35), 0.50, 0.50, "#4f8f7a", 12)
    k.box(G, (w * 1.10, 1.66, 0.42), (0, 0.24, -0.78), k.m["skin"], 0.13)                   # big bare feet
    B = K.FB("toes")
    for i in range(3):
        x = (i - 1) * 0.34 * w
        k.box(G, (0.36 * w, 0.40, 0.34), (x, 1.08, -0.81), k.m["skin"], 0.12)
        B.box((x, 1.25, -0.73), (0.20, 0.10, 0.12), k.clay("nail", "#efe0b8", 0.4, 0, 0.5), (-20, 0, 0), ch=0.03)
    k.fb(B, G)


def bogg_hat(k, H):
    """Moss hair with a garden in it, drooping ears, round nose, two tusks."""
    m = W.mats()
    sk, sk2 = k.m["skin"], k.clay("skin2", "#7a62b0", 0.55, 0.08, bump=0.02)
    f = T.on_mesh(H.data, (0, 0, 0))
    base = k.clay("mossbase", "#3f5a1e", 0.95, 0, 0.1, bump=0.3, scale=14)
    B = K.FB("mossbase")

    def g(u, v):
        a = TAU * u
        s_ = math.sin(a)
        lim = 0.78 + 0.95 * T.smooth(0.55, -0.25, s_) + 0.07 * math.sin(a * 7)
        t = max(0.002, lim * v)
        d = Vector((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)))
        return f(d)[0] + d * (0.05 + 0.11 * (1 - v ** 6))
    B.grid(g, 60, 22, base)
    mesh = K.FB("tmp")
    mesh.grid(g, 60, 22, base)
    k.fb(B, H)
    me = W.unlink(mesh.build())[0]
    T.strands(k.name + "_moss", me, T.hair_mat(k.name + "_mossh", "#4d6e22", 0.9, "#a8c84a"), 9000, 0.24, 0.011, H, k.col, k.rng, 0.55, 0.7, clump=0.8)
    B = K.FB("garden")
    W.mushroom(B, (0.26, 0.06, 0.62), 0.42, 0.27, "cap_r", m, 3, (-8, 14))
    W.mushroom(B, (0.46, 0.16, 0.50), 0.24, 0.16, "cap_r", m, 4, (-12, 26))
    W.mushroom(B, (-0.10, -0.25, 0.66), 0.30, 0.20, "cap_o", m, 6, (14, -10))
    c = Vector((-0.42, 0.34, 0.60))                                                         # a daisy
    for i in range(10):
        a = TAU * i / 10
        W.leaf(B, c, (math.cos(a) * 0.9 - 0.2, 0.5, math.sin(a) * 0.9 + 0.35), (-0.3, 0.8, 0.5), 0.20, 0.10, m["petal"], 0.9, 0.1)
    B.push(c + Vector((-0.02, 0.045, 0.02))); B.grid(lambda u, v: (0.07 * math.sin(math.pi * v) * math.cos(TAU * u), 0.07 * math.sin(math.pi * v) * math.sin(TAU * u), 0.07 * math.cos(math.pi * v)), 12, 8, m["cap_o"], flip=True); B.pop()
    r = random.Random(3)
    for i in range(16):
        a = r.uniform(0, TAU)
        d = Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, 0.75)).normalized()
        W.leaf(B, f(d)[0] + d * 0.10, d + Vector((r.gauss(0, .5), r.gauss(0, .5), 0.2)), (r.gauss(0, 1), r.gauss(0, 1), 1), 0.26, 0.13, m["leaf"], r.uniform(.5, 1), 0.2)
    k.fb(B, H)
    for s in (-1, 1):                                                                       # droopy block ears
        o = k.box(H, (0.52, 0.20, 0.34), (s * 0.84, -0.02, 0.00), sk, 0.09, seg=4)
        o.rotation_euler = (0, math.radians(s * 24), math.radians(s * -14))
        o2 = k.box(o, (0.34, 0.05, 0.18), (s * 0.02, 0.095, 0.0), sk2, 0.02)
    o = k.box(H, (0.25, 0.24, 0.20), (0, 0.65, 0.005), sk2, 0.09, seg=5)                      # nose
    B = K.FB("tusks")
    tk = k.clay("tusk", "#fff3d6", 0.35, 0.05, 0.5, 0.3)
    for s in (-1, 1):
        B.tube([(s * 0.265, 0.585, -0.36), (s * 0.275, 0.640, -0.30), (s * 0.285, 0.655, -0.20), (s * 0.275, 0.645, -0.13)], [0.052, 0.056, 0.036, 0.006], tk, 12)
    k.fb(B, H)


# ------------------------------------------------------------------ Pickles

def pickles(name, D):
    k = BK.Kit(name, D)
    gr = k.clay("green", "#57b03a", 0.38, 0.12, 0.5, 0.35, bump=0.03, scale=9)
    dg = k.clay("dgreen", "#3a8a2a", 0.4, 0.08, 0.5, 0.35, bump=0.03, scale=9)
    be = k.clay("belly", "#f0f2b0", 0.45, 0.12, 0.4, 0.2)
    blk, wht = k.clay("black", "#120d0c", 0.15, 0, 0.6, 0.8, bump=0.0), k.m.setdefault("white", K.glow(name + "_flamewhite", "#ffffff", 0.9))
    eye = k.clay("eye", "#fffdf2", 0.15, 0, 0.6, 0.9, bump=0.0)
    b = k.joint("body", k.size, (0, 0, 0.62), rbox((1.02, 0.86, 0.80), 0.17, 5), gr)
    k.box(b, (0.74, 0.12, 0.60), (0, 0.40, -0.05), be, 0.05, seg=4)
    for s, n in ((-1, "L"), (1, "R")):
        g = k.joint("leg" + n, b, (s * 0.44, -0.12, -0.22), rbox((0.36, 0.72, 0.46), 0.13, 4), gr, (s * 0.12, 0.05, -0.05))
        k.box(g, (0.44, 0.60, 0.15), (s * 0.20, 0.38, -0.30), dg, 0.06, seg=4)
        for i in (-1, 0, 1):
            k.box(g, (0.13, 0.24, 0.12), (s * 0.20 + i * 0.16, 0.70, -0.31), dg, 0.05, seg=4)
        a = k.joint("arm" + n, b, (s * 0.50, 0.22, 0.10), rbox((0.20, 0.22, 0.56), 0.08, 4), gr, (s * 0.04, 0.03, -0.24))
        k.box(a, (0.30, 0.32, 0.13), (s * 0.05, 0.08, -0.54), dg, 0.055, seg=4)
    h = k.joint("head", b, (0, 0.04, 0.38), rbox((1.34, 1.02, 0.66), 0.20, 6), gr, (0, 0.06, 0.30))
    k.box(h, (1.10, 0.10, 0.22), (0, 0.475, -0.19), be, 0.045, seg=4)
    for s in (-1, 1):
        e = k.box(h, (0.52, 0.48, 0.50), (s * 0.36, 0.16, 0.46), gr, 0.18, seg=6)
        k.box(e, (0.42, 0.10, 0.40), (0, 0.22, 0.01), eye, 0.048, seg=4)
    J = k.J
    pu = BK._empty(name + "_pupils", k.col, h, (0, 0, 0))
    J["pupils"] = pu
    B = K.FB("pupils")
    for s in (-1, 1):
        B.tube([(s * 0.35, 0.420, 0.465), (s * 0.35, 0.445, 0.465), (s * 0.35, 0.455, 0.465)], [0.135, 0.135, 0.11], blk, 24)
        for (x, z, r) in ((-0.045, 0.055, 0.045), (0.05, -0.05, 0.022)):
            B.tube([(s * 0.35 + x, 0.45, 0.465 + z), (s * 0.35 + x, 0.468, 0.465 + z)], r, wht, 14)
    k.fb(B, pu)
    for s in (-1, 1):                                           # cheeks
        k.box(h, (0.22, 0.03, 0.13), (s * 0.47, 0.535, -0.04), k.clay("cheek", "#ef9a8a", 0.6, 0.1), 0.012)
    sm = BK._empty(name + "_smile", k.col, h, (0, 0, 0))
    op = BK._empty(name + "_open", k.col, h, (0, 0.52, -0.10))
    fr = BK._empty(name + "_frown", k.col, h, (0, 0, 0))
    J["smile"], J["open"], J["frown"] = sm, op, fr
    B = K.FB("smile")
    B.tube([(x, 0.535 - 0.03 * abs(x), -0.06 - 0.075 * math.cos(x * 3.2)) for x in [-0.44 + 0.055 * i for i in range(17)]], 0.020, blk, 7)
    k.fb(B, sm)
    B = K.FB("frown")
    B.tube([(x, 0.535, -0.16 + 0.065 * math.cos(x * 4.4)) for x in [-0.30 + 0.05 * i for i in range(13)]], 0.020, blk, 7)
    k.fb(B, fr)
    k.box(op, (0.62, 0.05, 0.30), (0, 0.0, -0.02), k.clay("mouth", "#5a1020", 0.5, 0), 0.02)
    k.box(op, (0.40, 0.06, 0.11), (0, 0.012, -0.10), k.clay("tongue", "#f07f8c", 0.35, 0, 0.5, 0.3), 0.025, seg=4)
    # paper crown, a bit crooked
    cr = BK._empty(name + "_crown", k.col, h, (0.02, 0.04, 0.60))
    cr.rotation_euler = (math.radians(-4), math.radians(9), 0)
    J["crown"] = cr
    pa = k.clay("paper", "#ffd23e", 0.55, 0.05, 0.3, 0.1, bump=0.03)
    B = K.FB("crown")
    n = 40
    prof = lambda i: 0.22 + 0.24 * (1 - abs((i % 8) / 4 - 1))
    for q, fl in ((0.30, True), (0.27, False)):
        vs = [(q * math.cos(TAU * i / n), q * math.sin(TAU * i / n), 0) for i in range(n)] + [((q + .04) * math.cos(TAU * i / n), (q + .04) * math.sin(TAU * i / n), prof(i)) for i in range(n)]
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        B.add(vs, fs if fl else [x[::-1] for x in fs], [[(0, 0)] * 4] * n, pa)
    for i in range(5):
        a = TAU * (i * 8 + 4) / n
        B.push((0.345 * math.cos(a), 0.345 * math.sin(a), 0.47)); B.grid(lambda u, v: (0.05 * math.sin(math.pi * v) * math.cos(TAU * u), 0.05 * math.sin(math.pi * v) * math.sin(TAU * u), 0.05 * math.cos(math.pi * v)), 10, 7, k.clay("gem", "#e0405a", 0.2, 0, 0.6, 0.6), flip=True); B.pop()
    k.fb(B, cr)
    cape = BK._empty(name + "_cape", k.col, b, (0, -0.36, 0.34))      # a big leaf as a royal cape
    J["cape"] = cape
    B = K.FB("cape")
    lm = W.leaf_mat(name + "_cape", [(0, "#c42f3e"), (1, "#f0604a")], 0.25)
    B.grid(lambda u, v: ((2 * u - 1) * 0.62 * math.sin(math.pi * min(1, 0.30 + 0.72 * v)) ** 0.8, -0.10 - 0.30 * v - 0.05 * math.cos((2 * u - 1) * 6), -0.92 * v), 16, 12, lm, lambda u, v: (0.3 + 0.5 * abs(2 * u - 1), v))
    B.tube([(0, -0.10 - 0.30 * v / 8 - 0.06, -0.92 * v / 8) for v in range(9)], 0.022, k.clay("vein", "#8f1f2c", 0.6, 0), 5)
    k.fb(B, cape)
    return dict(k.rig("frog", "body"))


# ------------------------------------------------------------------ the people of Prettyville

def f_torso(k, To, tw, td):
    D = k.D
    c2 = k.cloth("c2", D["c2"])
    if D.get("dress"):                                                                      # a stiff bell skirt
        B = K.FB("skirt")
        w = D.get("skirt", 1.0)
        T.loft(B, [(0, 0, -0.55), (0, 0, -0.85), (0, 0, -1.5), (0, 0, -2.35), (0, 0, -2.45)], [tw * 0.52, tw * 0.58, tw * 0.76 * w, tw * 0.95 * w, tw * 0.94 * w], [td * 0.56, td * 0.66, td * 1.05 * w, td * 1.42 * w, td * 1.40 * w],
               k.cloth("c1", D["c1"]), nu=60, su=6, sv=1, shape=0.42, sub=5, pleat=lambda s, a, L: 1 + 0.035 * math.cos(a * 14) * min(1, s))
        T.loft(B, [(0, 0, -2.22), (0, 0, -2.52)], [tw * 0.945 * w, tw * 0.955 * w], [td * 1.41 * w, td * 1.425 * w], c2, nu=60, su=6, sv=1, shape=0.42, sub=3, pleat=lambda s, a, L: 1 + 0.035 * math.cos(a * 14))
        k.fb(B, To)
        k.box(To, (tw + 0.06, td + 0.06, 0.24), (0, 0, -0.52), c2, 0.05)
    else:
        k.box(To, (tw + 0.08, td + 0.08, 0.26), (0, 0, -0.62), k.cloth("belt", D.get("belt", "#6b4226")), 0.04)
        k.box(To, (0.36, 0.08, 0.32), (0, td / 2 + 0.07, -0.62), k.clay("buckle", "#e8b440", 0.3, 0, 0.6, 0.4), 0.04)
        k.box(To, (tw + 0.05, td + 0.05, 0.30), (0, 0, -0.88), k.cloth("c1", D["c1"]), 0.05)
    if D.get("apron"):
        ap = k.cloth("apron", "#fff6e8")
        k.box(To, (tw * 0.74, 0.08, 1.62), (0, td / 2 + 0.06, -0.10), ap, 0.03)
        k.box(To, (tw * 0.5, 0.09, 0.5), (0, td / 2 + 0.09, -0.36), ap, 0.03)
        for s in (-1, 1):
            k.box(To, (0.16, 0.07, 0.34), (s * tw * 0.28, td / 2 + 0.05, 0.84), ap, 0.02)
    if D.get("robe"):                                                                       # white fur trim with black spots
        fu = k.clay("fur", "#fffaf0", 0.95, 0.1, 0.1, bump=0.6, scale=14)
        k.box(To, (0.44, 0.14, 2.02), (0, td / 2 + 0.05, 0.0), fu, 0.06)
        k.box(To, (tw + 0.34, td + 0.34, 0.36), (0, 0, 0.90), fu, 0.12)
        B = K.FB("spots")
        for i in range(5):
            B.box((0.10 * (-1) ** i, td / 2 + 0.125, 0.62 - 0.36 * i), (0.06, 0.02, 0.14), k.clay("spot", "#1c1a22", 0.8, 0), ch=0.01)
        k.fb(B, To)
    elif D.get("tie"):
        k.box(To, (0.60, 0.05, 1.0), (0, td / 2 + 0.02, 0.50), k.cloth("shirtw", "#ffffff"), 0.02)
        B = K.FB("bowtie")
        K.bow(B, k.clay("bowt", D["tie"], 0.4, 0, 0.5), (0, td / 2 + 0.10, 0.80), 0.36)
        k.fb(B, To)
    else:                                                                                   # round collar
        B = K.FB("collar")
        T.loft(B, [(0, 0, 0.93), (0, 0, 1.03), (0, 0, 1.12), (0, 0, 1.09)], [0.56, 0.64, 0.58, 0.46], [0.50, 0.56, 0.51, 0.40], c2, nu=48, su=4, sv=1, pleat=lambda s, a, L: 1 + 0.05 * math.cos(a * 12))
        k.fb(B, To)
        if not D.get("apron"):
            B = K.FB("btn")
            for i in range(3):
                z = 0.52 - 0.40 * i
                B.tube([(0, td / 2 - 0.02, z), (0, td / 2 + 0.035, z), (0, td / 2 + 0.05, z)], [0.08, 0.08, 0.055], k.clay("button", "#ffe08a", 0.3, 0, 0.6, 0.4), 18)
            k.fb(B, To)


def f_arm(k, A, s, w):
    D = k.D
    k.box(A, (w * 1.05, 1.05, 0.80), (0, 0, 0.60), k.cloth("c1", D["c1"]), 0.11)             # puffy upper sleeve
    k.box(A, (w * 1.0, 1.0, 0.86), (0, 0, -0.16), k.cloth("c3", D.get("c3", D["c2"])), 0.07)
    k.box(A, (w * 1.06, 1.06, 0.18), (0, 0, -0.56), k.cloth("fur" if D.get("robe") else "c2", "#fffaf0" if D.get("robe") else D["c2"]), 0.05)


def f_leg(k, G, s, w):
    b, so = k.clay("shoe", k.D.get("shoe", "#5a3620"), 0.35, 0, 0.5, 0.3, bump=0.03, scale=12), k.clay("sole", "#17110e", 0.8, 0)
    k.box(G, (w * 1.04, 1.05, 0.44), (0, 0, -0.74), b, 0.08)
    k.box(G, (w * 1.04, 0.46, 0.34), (0, 0.62, -0.78), b, 0.13)
    k.box(G, (w * 1.08, 1.46, 0.10), (0, 0.19, -0.955), so, 0.03)


def crown_mesh(k, H, r=0.50, z=0.50, h=0.34, tilt=0):
    g = K.flat(k.name + "_gold", "#f2b632", 0.22, 0.6, 0.9)
    B = K.FB("kcrown")
    n = 48
    prof = lambda i: h * (0.55 + 0.65 * (1 - abs((i % 8) / 4 - 1)))
    B.push((0, -0.02, z), (tilt, 0, 0))
    for q, fl in ((r, True), (r - 0.05, False)):
        vs = [(q * math.cos(TAU * i / n), q * math.sin(TAU * i / n), 0) for i in range(n)] + [(q * 1.10 * math.cos(TAU * i / n), q * 1.10 * math.sin(TAU * i / n), prof(i)) for i in range(n)]
        fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        B.add(vs, fs if fl else [x[::-1] for x in fs], [[(0, 0)] * 4] * n, g)
    B.tube([(r * 1.02 * math.cos(TAU * i / n), r * 1.02 * math.sin(TAU * i / n), 0.04) for i in range(n + 1)], 0.055, g, 8)
    gm = [k.clay("gem%d" % i, c, 0.12, 0, 0.7, 0.9, bump=0) for i, c in enumerate(("#d8283c", "#2a7fe0", "#35b060"))]
    for i in range(6):
        a = TAU * (i * 8 + 4) / n
        B.push((r * 1.10 * math.cos(a), r * 1.10 * math.sin(a), h * 1.24)); B.grid(lambda u, v: (0.065 * math.sin(math.pi * v) * math.cos(TAU * u), 0.065 * math.sin(math.pi * v) * math.sin(TAU * u), 0.065 * math.cos(math.pi * v)), 12, 8, g, flip=True); B.pop()
        B.push((r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), h * 0.42)); B.grid(lambda u, v: (0.06 * math.sin(math.pi * v) * math.cos(TAU * u), 0.06 * math.sin(math.pi * v) * math.sin(TAU * u), 0.075 * math.cos(math.pi * v)), 12, 8, gm[i % 3], flip=True); B.pop()
    B.pop()
    k.fb(B, H)


def f_hat(k, H):
    D = k.D
    hc = k.clay("hair", D.get("hair", "#5a3a22"), 0.6, 0, 0.3, bump=0.05, scale=40, sheen=0.3)
    st = D.get("style", "short")
    f = T.on_mesh(H.data, (0, 0, 0))
    if st == "frizz":                                                                       # the worst haircut in town
        BK.scalp(k, H, hc)
        h2 = k.clay("hair2", D.get("hair2", "#e8622a"), 0.6, 0, 0.3, bump=0.05, scale=40, sheen=0.3)
        ok = lambda d: d.z > (0.80 if d.y > 0.30 else 0.35 if d.y > -0.1 else -0.6) and not (d.x > 0.05 and d.x < 0.62 and d.y > -0.25 and d.z > 0.3)
        for i, (m, n) in enumerate(((hc, 60), (h2, 60))):
            B = K.FB("curls%d" % i)
            T.curls(B, m, f, k.rng, n, 0.26, 0.085, ok, 0.05 + 0.16 * i, 1.7)
            k.fb(B, H)
        B = K.FB("comb")                                                                    # with the comb still stuck in it
        cb = k.clay("comb", "#38b0c8", 0.25, 0, 0.6, 0.5)
        B.box((-0.52, 0.30, 0.86), (0.62, 0.09, 0.15), cb, (0, 28, 12), ch=0.02)
        for i in range(8):
            B.box((-0.72 + 0.066 * i, 0.30 - 0.012 * i, 0.83 - 0.034 * i), (0.032, 0.06, 0.26), cb, (0, 28, 12), ch=0.008)
        k.fb(B, H)
    else:
        BK.hair_shell(k, H, hc, D.get("hl", 0.18), 0.80, 0.055)
    if st == "bun":
        T._obj(k.name + "_bun", T.ell((0, -0.24, 0.80), (0.28, 0.28, 0.25)), hc, H, k.col).data.polygons.foreach_set("use_smooth", [True] * 392)
    if st == "tails":
        B = K.FB("tails")
        for s in (-1, 1):
            B.tube([(s * 0.60, -0.10, 0.18), (s * 0.80, -0.10, 0.16), (s * 0.92, -0.08, -0.10), (s * 0.90, -0.05, -0.42), (s * 0.84, -0.04, -0.60)], [0.10, 0.17, 0.19, 0.15, 0.02], hc, 12)
            B.tube([(s * 0.62, -0.10, 0.18), (s * 0.70, -0.10, 0.17)], [0.13, 0.13], k.cloth("c2", D["c2"]), 12)
        k.fb(B, H)
    hat = D.get("hat")
    if hat == "feather":                                                                    # felt cap with a long feather
        fe = k.cloth("felt", D.get("hatc", D["c2"]), 0.8)
        B = K.FB("cap")
        T.loft(B, [(0, -0.02, 0.40), (0, -0.05, 0.62), (0, -0.14, 0.88), (0, -0.20, 0.92)], [0.66, 0.60, 0.34, 0.02], [0.68, 0.62, 0.34, 0.02], fe, nu=40, su=4, sv=1)
        B.grid(lambda u, v: ((0.62 + 0.26 * v) * math.cos(TAU * u), (0.64 + (0.22 + 0.26 * max(0, math.sin(TAU * u))) * v) * math.sin(TAU * u) - 0.02, 0.42 + 0.16 * v * v * (1.4 - math.sin(TAU * u))), 40, 6, fe, lambda u, v: (u * 4, v))
        fm = W.leaf_mat(k.name + "_feather", [(0, "#e23b4e"), (1, "#ffb04a")], 0.3)
        q = [Vector((0.55, 0.05 - 0.5 * t, 0.52 + 0.95 * t - 0.45 * t * t)) for t in [i / 14 for i in range(15)]]
        B.tube(q, [0.022 * (1 - i / 16) for i in range(15)], fm, 5)
        for i in range(2, 15):
            for s in (-1, 1):
                W.leaf(B, q[i], (s * 0.75, -0.6, 0.35), (0, 0.3, 1), 0.20, 0.09, fm, i / 15, 0.05)
        k.fb(B, H)
    if hat == "chef":
        wc = k.clay("chef", "#ffffff", 0.9, 0.1, 0.1, bump=0.06, scale=5)
        B = K.FB("chef")
        T.loft(B, [(0, -0.02, 0.40), (0, -0.02, 0.45), (0, -0.02, 0.84), (0, -0.02, 0.88)], [0.62, 0.66, 0.64, 0.56], [0.62, 0.66, 0.64, 0.56], wc, nu=48, su=4, sv=1)
        T.loft(B, [(0, -0.02, 0.80), (0, -0.02, 0.92), (0.03, -0.02, 1.18), (0.05, -0.02, 1.38), (0.05, -0.02, 1.45)], [0.60, 0.80, 0.90, 0.62, 0.02], [0.60, 0.80, 0.90, 0.62, 0.02], wc, nu=60, su=4, sv=1, pleat=lambda s, a, L: 1 + 0.055 * math.cos(a * 11))
        k.fb(B, H)
    if hat == "top":
        tm = k.clay("tophat", "#23222c", 0.35, 0, 0.5, 0.2)
        B = K.FB("top")
        B.tube([(0, -0.02, 0.44), (0, -0.02, 0.50)], [0.90, 0.90], tm, 34)
        B.tube([(0, -0.02, 0.48), (0, -0.02, 1.24), (0, -0.02, 1.28)], [0.56, 0.62, 0.58], tm, 34)
        B.tube([(0, -0.02, 0.51), (0, -0.02, 0.68)], [0.585, 0.60], k.cloth("band", D.get("tie", "#e0405a")), 34)
        k.fb(B, H)
    if hat == "crown":
        crown_mesh(k, H)
    if hat == "cone":                                                                       # princess hat with a veil
        cm = k.cloth("cone", D["c1"], 0.8)
        B = K.FB("cone")
        B.tube([(0, -0.02, 0.36), (0, -0.06, 0.44), (0, -0.55, 1.62)], [0.66, 0.64, 0.03], cm, 32)
        B.tube([(0.68 * math.cos(TAU * i / 32), 0.68 * math.sin(TAU * i / 32) - 0.02, 0.40 - 0.05 * math.sin(TAU * i / 32)) for i in range(33)], 0.07, k.clay("goldband", "#f2c040", 0.3, 0, 0.6, 0.4), 8)
        vm = W.leaf_mat(k.name + "_veil", [(0, "#ffe0ee"), (1, "#ffffff")], 0.6)
        B.grid(lambda u, v: ((0.03 + 0.42 * v) * math.sin((u - .5) * 3), -0.55 - 0.34 * v - 0.1 * math.cos((u - .5) * 3), 1.60 - 1.5 * v + 0.03 * math.sin(u * 20)), 16, 12, vm, lambda u, v: (u, v))
        k.fb(B, H)
    if hat == "veil":
        vm = W.leaf_mat(k.name + "_veil", [(0, "#f4f7ff"), (1, "#ffffff")], 0.6)
        B = K.FB("veil")
        B.grid(lambda u, v: ((0.62 + 0.22 * v) * math.sin((u - .5) * 3.6), -0.12 - (0.52 + 0.3 * v) * math.cos((u - .5) * 3.6), 0.62 - 1.5 * v + 0.03 * math.sin(u * 26) * v), 30, 14, vm, lambda u, v: (u, v))
        r = random.Random(3)
        for i in range(9):
            a = math.radians(-10 + 25 * i)
            c = Vector((0.60 * math.cos(a), 0.52 * math.sin(a), 0.56))
            for j in range(8):
                b = 2.4 * j
                W.leaf(B, c, (math.cos(b), math.sin(b), 0.5), (0, 0, 1), 0.15, 0.11, W.mats()["petal"], r.uniform(.4, 1), 0.2)
        k.fb(B, H)
    if D.get("nose"):                                                                       # a truly magnificent nose
        s = D["nose"]
        nm = k.clay("nose", D.get("nosec", "#e08a6a"), 0.5, 0.15, 0.4)
        B = K.FB("nose")
        B.tube([(0, 0.55, 0.10), (0, 0.62, 0.06), (0, 0.62 + 0.30 * s, -0.02), (0, 0.62 + 0.50 * s, -0.09), (0, 0.62 + 0.60 * s, -0.10), (0, 0.62 + 0.66 * s, -0.10)], [0.03, 0.12 * s ** .5, 0.17 * s ** .5, 0.21 * s ** .5, 0.17 * s ** .5, 0.03], nm, 20)
        k.fb(B, H)
    if D.get("flour"):
        k.box(H, (0.20, 0.17, 0.17), (0, 0.65, -0.05), k.clay("nose", "#e6a888", 0.5, 0.15), 0.075, seg=5)
        fm = k.clay("flour", "#ffffff", 1.0, 0, 0)
        k.box(H, (0.17, 0.10, 0.13), (0.01, 0.705, -0.02), fm, 0.045, seg=4)
        T.strands("flour", T.ell((0.01, 0.72, -0.02), (0.10, 0.06, 0.09)), fm, 260, 0.02, 0.014, H, k.col, k.rng, 0.0, 0.8, segs=2)
    if D.get("stache"):
        B = K.FB("stache")
        for s in (-1, 1):
            B.tube([(0, 0.612, -0.175), (s * 0.10, 0.625, -0.185), (s * 0.22, 0.605, -0.205), (s * 0.34, 0.570, -0.180), (s * 0.43, 0.545, -0.100), (s * 0.40, 0.570, -0.045)], [0.03, 0.062, 0.058, 0.042, 0.028, 0.008], hc, 10)
        k.fb(B, H)
    if D.get("beard"):
        bm = k.clay("beard", D.get("beardc", D.get("hair", "#fff")), 0.7, 0, 0.3, bump=0.08, scale=30)
        me = T.sculpt("beard", [T.cap([(0.52 * math.sin(a), 0.50 * math.cos(a) + 0.02, -0.40 - 0.10 * math.cos(a)) for a in [math.radians(-80 + 16 * i) for i in range(11)]], [0.12 + 0.10 * math.cos(math.radians(-80 + 16 * i)) for i in range(11)], 12),
                                  T.cap([(0, 0.52, -0.50), (0, 0.56, -0.86)], [0.26, 0.10], 14)], 0.035, 3)
        T._obj(k.name + "_beard", me, bm, H, k.col)
    if D.get("glasses"):
        B = K.FB("glasses")
        for s in (-1, 1):
            B.tube([(s * 0.21 + 0.19 * math.cos(a), 0.66, 0.02 + 0.19 * math.sin(a)) for a in [i * math.pi / 12 for i in range(25)]], 0.022, k.clay("rim", "#d9a441", 0.3, 0, 0.6), 6)
        k.fb(B, H)


def _f(size, skin, c1, c2, trs="#5a4a6a", **kw):
    return dict(dict(size=size, skin=skin, faces="town", c1=c1, c2=c2, shirt=lambda k: k.cloth("c1", c1), trouser=lambda k, s: k.cloth("trs", trs), torso=f_torso, arm=f_arm, leg=f_leg, hat=f_hat, rest="happy"), **kw)


DESIGNS = {
    "bogg": dict(size=1.22, tw=2.62, td=1.42, lw=1.18, gw=1.22, hs=1.30, skin="#9a86d6", faces="bogg", shirt=lambda k: k.m.setdefault("shirt", T.flannel(k.name + "_shirt", "#e0a62e", "#fff0c4", "#8d5a1c")),
                 trouser=lambda k, s: k.clay("skin", "#9a86d6"), torso=bogg_torso, arm=bogg_arm, leg=bogg_leg, hat=bogg_hat, rest="sus"),
    "pickles": dict(size=0.95, animal=pickles),
}
_people = dict(
    nosey=(_f(1.02, "#f0bd98", "#3f8f5a", "#f2c14a", "#7a4a2a", nose=1.55, hair="#7a4a24"), "feather"),
    frizz=(_f(1.00, "#f6cdb0", "#e86a9a", "#fff0d8", dress=True, style="frizz", hair="#c2481c", hair2="#e8702c"), None),
    fbaker=(_f(1.06, "#efbf9c", "#e98a4a", "#fff6e8", "#6a5a4a", tw=2.3, td=1.2, apron=True, flour=True, stache=True, hair="#6a4022", c3="#fff6e8"), "chef"),
    king=(_f(1.05, "#f3c6a6", "#b3202e", "#f2c14a", "#6a2a3a", tw=2.4, td=1.25, robe=True, beard=True, hl=-0.08, belly=1, hair="#f2efe8", stache=True, c3="#b3202e", shoe="#c89a3a"), "crown"),
    bride=(_f(0.98, "#e3a982", "#fffdf8", "#f6d6e2", dress=True, style="bun", hair="#4a2a18", c3="#fffdf8", skirt=1.12), "veil"),
    groom=(_f(1.08, "#8a5a38", "#2c2f44", "#e8e4f0", "#2c2f44", tie="#e0405a", hair="#1c1410", c3="#2c2f44", shoe="#17161c"), "top"),
    mimi=(_f(0.96, "#c98a5e", "#8a6ad0", "#ffe08a", dress=True, style="tails", hair="#2c1a12"), "cone"),
    v1=(_f(1.04, "#f0c4a2", "#4f8fd8", "#fff0d0", "#4a4a6a", hair="#d8a548", c3="#fff0d0"), "feather"),
    v2=(_f(0.98, "#9a6440", "#f0a83a", "#fff2d8", dress=True, style="bun", hair="#1f1410"), None),
    v3=(_f(1.10, "#f3cbb0", "#7a5ac0", "#f0d060", "#3a3a5a", tw=2.2, hair="#3a2a20", beard=True, glasses=True), None),
    v4=(_f(0.94, "#e9b48e", "#38b0a0", "#ffe9d0", dress=True, style="tails", hair="#a8481c"), None),
    v5=(_f(1.06, "#7a4e30", "#d84a4a", "#ffe08a", "#4a3a2a", hair="#17100c", stache=True), "feather"),
    v6=(_f(0.99, "#f6d2b8", "#6ac05a", "#fff6e0", dress=True, style="bun", hair="#e8c060", glasses=True), "cone"))
for _n, (_d, _h) in _people.items():
    _d["hat_style"] = _h
    DESIGNS[_n] = _d
_f_hat = f_hat


def _hat(k, H):
    k.D = dict(k.D, hat=k.D.get("hat_style"))
    _f_hat(k, H)


for _n in _people:
    DESIGNS[_n]["hat"] = _hat
