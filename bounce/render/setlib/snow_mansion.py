"""snow_mansion: a grand old brick mansion on Christmas Eve: two towers, a columned entrance with a wreath, arched lit
windows, thick snow on every roof, coloured lights, a big lit tree, iron gates, pine forest behind, snow falling.
Characters stand on the snowy drive around y 0 (stage x -10..10, y -6..8); the front door is at (0, -31), the gates at
y -9. Look "film_snow". lk["lights_out"]: all windows and lights off. Built for "That's Not Santa"."""
import math
import random

from mathutils import Vector, noise

import filmkit as K
import sets as S
from setlib import hollow_village as HV

CY = -44.0                                          # centre of the house; its front wall is 9 studs nearer
W2, D2, H = 30.0, 9.0, 24.0                         # half width, half depth, wall height
TX, TR, TH = 15.6, 4.7, 30.0                        # towers
BX, BY, BH = 8.0, 13.0, 25.0                        # middle bay


def ground(x, y):
    side = max(0.0, abs(x) - 7.5)
    a = min(1.0, side / 9.0) * (1.0 if y > -28 else max(0.0, 1 - (-28 - y) / 4))
    h = a * (0.55 + 0.7 * noise.noise((x * 0.11, y * 0.11, 2.0)))
    d = max(0.0, -y - 60.0)
    h += 0.10 * d + 0.05 * max(0.0, abs(x) - 60) + min(1.0, d / 40) * 4 * noise.noise((x * 0.02, y * 0.02, 5.0))
    return h - max(0.0, y - 24) * 0.05


def mats(lk):
    m = dict(K.winter_mats())
    dark = lk.get("lights_out")
    m.update(brick=K.film_mat("sm_brick", "brick", 6.0, bump=0.9, rough=0.85), trim=K.film_mat("sm_trim", "plaster", 7.0, "#efe3cd", 0.9, 1.35, bump=0.25, rough=0.8, sat=0.3),
             slate=K.film_mat("sm_slate", "shingles", 7.0, "#8a93ad", 0.8, 0.9, bump=1.0, rough=0.7, wet=0.3), frame=K.flat("sm_frame", "#e9e2d2", 0.5, 0.4),
             gdoor=K.film_mat("sm_door", "planks", 4.0, "#2f7a55", 1.0, 2.2, bump=0.4, rough=0.45, sat=0.2), gold=K.flat("sm_gold", "#d9a441", 0.28, 0.6, 0.9),
             hedge=S.mat("sm_hedge", "#1f4226", 0.9, 0, 0.1), pane=m["dark"] if dark else m["window"])
    if dark:
        for i in range(5):
            m["bulb%d" % i] = m["dark"]
    return m


# ------------------------------------------------------------------ pieces (front = local +y)

def window(B, m, c, w, h, arch=True, yaw=0.0, wreath=False, lit=True):
    B.push(c, (0, 0, yaw))
    r = w / 2
    zt = h / 2 - (r if arch else 0)
    n = 12
    top = [(r * math.cos(math.pi * i / n), zt + r * math.sin(math.pi * i / n)) for i in range(n + 1)] if arch else [(r, zt), (-r, zt)]
    pts = [(-r, -h / 2), (r, -h / 2)] + top
    B.add([(x, 0.03, z) for x, z in pts], [tuple(range(len(pts)))[::-1]], [[(x + 3, z + 3) for x, z in pts][::-1]], m["pane"] if lit else m["dark"])
    fr, tr = m["frame"], m["trim"]
    for s in (-1, 1):
        B.box((s * r, 0.10, (zt - h / 2) / 2), (0.20, 0.22, zt + h / 2), fr, ch=0.03)
        B.box((s * (r + 0.34), 0.12, (zt - h / 2) / 2), (0.52, 0.42, zt + h / 2), tr, grain="z", ch=0.06)
    if arch:
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            L = math.pi * (r + 0.36) / n * 1.06
            B.box(((r + 0.34) * math.cos(a), 0.12, zt + (r + 0.34) * math.sin(a)), (L, 0.42, 0.56), tr, (0, 90 - math.degrees(a), 0), ch=0.05)
            B.box((r * math.cos(a), 0.10, zt + r * math.sin(a)), (L * r / (r + 0.3), 0.22, 0.18), fr, (0, 90 - math.degrees(a), 0), ch=0.02)
        B.box((0, 0.22, zt + r + 0.42), (0.55, 0.55, 0.85), tr, ch=0.06)
        for a in (45, 90, 135):
            q = math.radians(a)
            B.box((r / 2 * math.cos(q), 0.09, zt + r / 2 * math.sin(q)), (0.09, 0.12, r), fr, (0, 90 - a, 0), ch=0.01)
    else:
        B.box((0, 0.14, h / 2 + 0.28), (w + 1.5, 0.55, 0.60), tr, ch=0.06)
    B.box((0, 0.09, (zt - h / 2) / 2), (0.13, 0.14, zt + h / 2), fr, ch=0.02)
    for i in range(int((zt + h / 2) / 1.25) + 1):
        B.box((0, 0.09, zt - 1.25 * i), (w, 0.13, 0.10), fr, ch=0.02)
    B.box((0, 0.30, -h / 2 - 0.20), (w + 1.7, 0.85, 0.36), tr, ch=0.06)
    snow_pad(B, m, (0, 0.36, -h / 2 - 0.02), w + 1.5, 0.7, 0.30)
    if wreath:
        K.wreath(B, m, (0, 0.30, -0.1), min(0.72, w * 0.30), int(abs(c[0]) * 7 + c[2]))
    B.pop()


def snow_pad(B, m, c, w, d, h):
    """Soft pile of snow on a ledge."""
    def f(u, v):
        a, b = 2 * u - 1, 2 * v - 1
        k = (1 - abs(a) ** 6) * (1 - abs(b) ** 4)
        return (c[0] + a * w / 2, c[1] + b * d / 2, c[2] + h * k ** 0.6 * (1 + 0.35 * noise.noise((a * w * 0.6 + c[0], c[1], b + c[2]))))
    B.grid(f, max(8, int(w * 2.5)), 7, m["snow"])


def band(B, m, x0, x1, y, z, t=0.55, out=0.45, teeth=True):
    """Stone cornice along x on a wall facing +y, with little blocks under it."""
    L = x1 - x0
    B.box(((x0 + x1) / 2, y + out / 2, z), (L + 0.2, out + 0.3, t), m["trim"], ch=0.08)
    B.box(((x0 + x1) / 2, y + out * 0.3, z - t * 0.75), (L, out * 0.7, t * 0.5), m["trim"], ch=0.05)
    if teeth:
        n = int(L / 0.95)
        for i in range(n):
            B.box((x0 + (i + 0.5) * L / n, y + 0.20, z - t * 1.35), (0.42, 0.40, 0.40), m["trim"], ch=0.04)


def quoins(B, m, x, y, z0, z1, s=1):
    n = int((z1 - z0) / 1.1)
    for i in range(n):
        w = 1.5 if i % 2 else 1.0
        B.box((x - s * (w / 2 - 0.12), y, z0 + 1.1 * (i + 0.5)), (w, 0.34, 1.02), m["trim"], ch=0.08)


def roof(B, m, a, b, c, d, seed=0.0, thick=0.75, ice=14, lights=True, start=0):
    """Snowy slate slope: a, b eave (left, right seen from outside), c, d the edge above b, a."""
    a, b, c, d = map(Vector, (a, b, c, d))
    n = (b - a).cross(d - a).normalized()
    Lx, Ly = (b - a).length, ((d + c) / 2 - (a + b) / 2).length
    r = random.Random(int(seed * 10) + 3)

    def base(u, v):
        return a.lerp(b, u).lerp(d.lerp(c, u), v)
    B.grid(lambda u, v: base(u, v), 2, 2, m["slate"], lambda u, v: (u * Lx, v * Ly), smooth=False)
    B.grid(lambda u, v: base(u, 0) - n * 0.02 + Vector((0, 0, -0.45 * v)) - n * 0.0, 2, 1, m["trim"], lambda u, v: (u * Lx, v), flip=True, smooth=False)

    def sn(u, v):
        q = min(1.0, v / 0.08)
        e = min(1.0, u * Lx * 0.9 + 0.10, (1 - u) * Lx * 0.9 + 0.10)
        t = thick * (0.65 + 0.45 * noise.noise((u * Lx * 0.30 + seed, v * Ly * 0.35, seed))) * math.sin(math.pi / 2 * e)
        p = base(u, max(0.0, (v - 0.08) / 0.92))
        if v < 0.08:                                         # rounded lip hanging over the edge
            return p + n * t * q + (n * 0.25 + Vector((0, 0, -0.75 - 0.35 * noise.noise((u * Lx * 0.8, seed, 1.0))))) * (1 - q) * (0.4 + 0.6 * math.sin(math.pi / 2 * e))
        return p + n * t
    B.grid(sn, max(10, int(Lx * 1.2)), max(12, int(Ly * 1.2)), m["snow"])
    h = Vector((n.x, n.y, 0)).normalized()
    for _ in range(ice):
        p = a.lerp(b, r.uniform(0.02, 0.98)) + n * 0.22 + Vector((0, 0, -0.45))
        L = r.uniform(0.4, 1.7)
        B.tube([p, p + Vector((0, 0, -L * 0.4)), p + Vector((0, 0, -L))], [0.10, 0.06, 0.006], m["ice"], 6)
    if lights:
        k = max(2, int(Lx / 3.2))
        pts = [a.lerp(b, i / (6 * k)) + h * 0.55 + Vector((0, 0, -0.55 - 0.45 * abs(math.sin(math.pi * i / 6)))) for i in range(6 * k + 1)]
        K.bulbs_along(B, m, pts, 1.0, 0.17, start)


def tower(B, m, x, y, lit=True):
    B.push((x, y, 0))
    n = 40
    circ = 2 * math.pi * TR
    B.grid(lambda u, v: (TR * math.cos(6.2832 * u), TR * math.sin(6.2832 * u), -2 + (TH + 2) * v), n, 1, m["brick"], lambda u, v: (u * round(circ / 6) * 6, v * (TH + 2)), smooth=True)
    B.grid(lambda u, v: ((TR + 0.35) * math.cos(6.2832 * u), (TR + 0.35) * math.sin(6.2832 * u), -2 + 4.2 * v), n, 1, m["stone"], lambda u, v: (u * circ, v * 4.2))

    def ring(z, h, out):
        prof = [(0.0, 0), (out * 0.6, 0.0), (out, h * 0.35), (out, h), (0.0, h)]
        B.grid(lambda u, v: ((TR + prof[round(v * 4)][0]) * math.cos(6.2832 * u), (TR + prof[round(v * 4)][0]) * math.sin(6.2832 * u), z + prof[round(v * 4)][1]), n, 4, m["trim"], lambda u, v: (u * circ, v * 2), smooth=False)
    for z, h, o in ((2.1, 0.4, 0.5), (9.4, 0.7, 0.45), (18.0, 0.7, 0.45), (27.6, 0.6, 0.35), (29.0, 1.2, 0.95)):
        ring(z, h, o)
    for i in range(30):
        a = 2 * math.pi * i / 30
        B.box(((TR + 0.35) * math.cos(a), (TR + 0.35) * math.sin(a), 28.6), (0.5, 0.45, 0.65), m["trim"], (0, 0, math.degrees(a) + 90), ch=0.05)
    for z, h in ((5.8, 5.2), (14.0, 6.0), (23.0, 6.0)):
        for a in (90, 90 - 52, 90 + 52):
            q = math.radians(a)
            window(B, m, ((TR + 0.02) * math.cos(q), (TR + 0.02) * math.sin(q), z), 1.9, h, True, a - 90, lit=lit and not (z > 20 and a != 90))
    zc, hc, rc = TH + 0.1, 17.0, TR + 1.5

    def cone(u, v, t=0.0):
        a, k = 6.2832 * u, v
        r = rc * (1 - k) ** 1.12 + 0.12
        return ((r + t) * math.cos(a), (r + t) * math.sin(a), zc + hc * k + t * 0.35)
    B.grid(lambda u, v: cone(u, v), n, 10, m["slate"], lambda u, v: (u * 36, v * 18))
    B.grid(lambda u, v: (rc * (1 - 0.3 * v) * math.cos(6.2832 * u), rc * (1 - 0.3 * v) * math.sin(6.2832 * u), zc - 0.05), n, 1, m["trim"], flip=True)

    def sn(u, v):
        a = 6.2832 * u
        c = noise.noise((math.cos(a) * 1.6 + x, math.sin(a) * 1.6, v * 5))
        if v < 0.06:
            q = v / 0.06
            p = Vector(cone(u, 0, 0.55 * q + 0.15))
            p.z -= (0.8 + 0.6 * noise.noise((math.cos(a) * 3 + x, math.sin(a) * 3, 0))) * (1 - q)
            return p
        k = (v - 0.06) / 0.94
        return cone(u, k, max(0.05, (0.62 + 0.4 * c) * (1 - 0.65 * k)))
    B.grid(sn, 64, 30, m["snow"])
    B.tube([(0, 0, zc + hc - 0.4), (0, 0, zc + hc + 0.6), (0, 0, zc + hc + 0.9), (0, 0, zc + hc + 1.3), (0, 0, zc + hc + 3.4)], [0.22, 0.14, 0.42, 0.12, 0.02], m["gold"], 12)
    K.bulbs_along(B, m, [((rc + 0.2) * math.cos(a), (rc + 0.2) * math.sin(a), zc - 0.55 - 0.45 * abs(math.sin(4 * a))) for a in [math.radians(6 * i) for i in range(61)]], 1.0, 0.17, 2)
    r = random.Random(int(x))
    for _ in range(26):
        a, L = r.uniform(0, 6.28), r.uniform(0.4, 1.5)
        p = Vector((rc * math.cos(a), rc * math.sin(a), zc - 0.35))
        B.tube([p, p + Vector((0, 0, -L * 0.4)), p + Vector((0, 0, -L))], [0.10, 0.06, 0.006], m["ice"], 6)
    B.pop()


def chimney(B, m, x, y, z0, z1, w=3.4):
    B.box((x, y, (z0 + z1) / 2), (w, w * 0.8, z1 - z0), m["brick"], grain="z", ch=0.08)
    for z, o in ((z1 - 0.2, 0.7), (z1 - 1.6, 0.35)):
        B.box((x, y, z), (w + o, w * 0.8 + o, 0.55), m["trim"], ch=0.1)
    snow_pad(B, m, (x, y, z1 + 0.05), w + 0.6, w * 0.8 + 0.6, 0.55)
    for q in (-0.8, 0.8):
        B.tube([(x + q, y, z1), (x + q, y, z1 + 1.5), (x + q, y, z1 + 1.6)], [0.5, 0.42, 0.5], m["dark"], 12)


def column(B, m, x, y, z0, z1, r=0.55):
    h = z1 - z0
    fl = 20

    def f(u, v):
        a = 6.2832 * u
        k = r * (1 - 0.14 * v) * (1 - 0.05 * (0.5 + 0.5 * math.cos(fl * a)))
        return (x + k * math.cos(a), y + k * math.sin(a), z0 + 0.5 + (h - 1.3) * v)
    B.grid(f, 120, 6, m["trim"], lambda u, v: (u * 4, v * h))
    B.box((x, y, z0 + 0.15), (r * 3.0, r * 3.0, 0.32), m["trim"], ch=0.05)
    B.tube([(x, y, z0 + 0.3), (x, y, z0 + 0.42), (x, y, z0 + 0.6)], [r * 1.35, r * 1.4, r * 1.05], m["trim"], 28)
    B.tube([(x, y, z1 - 0.85), (x, y, z1 - 0.55), (x, y, z1 - 0.35)], [r * 0.9, r * 1.3, r * 1.45], m["trim"], 28)
    B.box((x, y, z1 - 0.18), (r * 3.1, r * 3.1, 0.36), m["trim"], ch=0.05)
    k = []
    for i in range(80):                                      # lights wound around it
        a, t = i * 0.42, i / 79
        k.append((x + (r + 0.12) * math.cos(a), y + (r + 0.12) * math.sin(a), z0 + 0.8 + (h - 1.9) * t))
    K.bulbs_along(B, m, k, 0.62, 0.095, int(abs(x)))


def door(B, m, y, open_=0.0):
    """Tall green double doors with gold handles, an arched light above, wreaths."""
    z0 = 2.4
    window(B, m, (0, y + 0.02, z0 + 7.0), 5.0, 5.0, True)
    B.box((0, y + 0.05, z0 + 2.7), (6.6, 0.5, 5.7), m["trim"], grain="z", ch=0.1)
    for s in (-1, 1):
        B.push((s * 2.5, y + 0.34, z0), (0, 0, s * open_))
        B.box((-s * 1.23, 0, 2.6), (2.42, 0.26, 5.2), m["gdoor"], grain="z", ch=0.05)
        for z, h in ((1.25, 1.7), (3.75, 2.3)):
            B.box((-s * 1.23, 0.13, z), (1.70, 0.12, h), m["gdoor"], grain="z", ch=0.10)
            B.box((-s * 1.23, 0.18, z), (1.20, 0.10, h - 0.5), m["gdoor"], grain="z", ch=0.08)
        B.tube([(-s * 2.2, 0.16, 2.45), (-s * 2.2, 0.36, 2.45), (-s * 2.2, 0.46, 2.45)], [0.06, 0.13, 0.05], m["gold"], 14)
        K.wreath(B, m, (-s * 1.23, 0.22, 3.75), 0.62, 5 + s)
        B.pop()
    if open_:
        B.box((0, y + 0.31, z0 + 2.6), (5.0, 0.04, 5.2), m["pane"], ch=0)


def house(m, lk, open_=0.0):
    B = K.FB("mansion", 7)
    B.push((0, CY, 0))
    for (x0, x1, y1, h) in ((-W2, W2, D2, H), (-BX, BX, BY, BH)):          # brick boxes on a stone foot
        yb = -D2 if y1 == D2 else 0.0
        B.box(((x0 + x1) / 2, (y1 + yb) / 2, h / 2), (x1 - x0, y1 - yb, h), m["brick"], grain="z", ch=0.02)
        B.box(((x0 + x1) / 2, (y1 + yb) / 2, 0.2), (x1 - x0 + 0.8, y1 - yb + 0.8, 4.0), m["stone"], grain="z", ch=0.12)
        B.box(((x0 + x1) / 2, (y1 + yb) / 2, 2.35), (x1 - x0 + 1.1, y1 - yb + 1.1, 0.35), m["trim"], ch=0.08)
    for s in (-1, 1):
        x0, x1 = sorted((s * (TX + TR - 0.6), s * W2))
        for z in (9.7, 17.2):
            band(B, m, x0, x1, D2, z, 0.5, 0.4, False)
        band(B, m, x0, x1, D2, H - 0.1, 0.8, 0.8)
        quoins(B, m, s * W2, D2 + 0.06, 2.5, H - 1.3, s)
        quoins(B, m, s * BX, BY + 0.06, 2.5, BH - 1.0, s)
        for x in (22.6, 27.0):
            window(B, m, (s * x, D2 + 0.02, 6.0), 2.4, 5.0, True, wreath=True)
            window(B, m, (s * x, D2 + 0.02, 13.6), 2.3, 4.6, True)
            window(B, m, (s * x, D2 + 0.02, 20.4), 2.2, 3.4, False, lit=(x + s) % 2 > 1)
        window(B, m, (s * 5.6, BY + 0.02, 14.6), 2.0, 5.6, True)
        window(B, m, (s * 5.5, BY + 0.02, 21.6), 1.8, 3.4, False)
    window(B, m, (0, BY + 0.02, 15.2), 4.6, 7.4, True)
    window(B, m, (0, BY + 0.02, 22.0), 3.0, 3.6, False)
    for z in (10.4, 19.4):
        band(B, m, -BX, BX, BY, z, 0.5, 0.4, z > 11)
    # roofs
    E, R = 1.2, 13.0
    roof(B, m, (W2 + E, D2 + E, H), (-W2 - E, D2 + E, H), (-W2 + 5, 0, H + R), (W2 - 5, 0, H + R), 1.0, 0.95, 40, True)
    for s in (-1, 1):
        a, b = (s * (W2 + E), -s * (D2 + E), H), (s * (W2 + E), s * (D2 + E), H)
        roof(B, m, a, b, (s * (W2 - 5), 0.01 * s, H + R), (s * (W2 - 5), -0.01 * s, H + R), 3.0 + s, 0.8, 10, True)
    G = 10.5                                                 # gable over the middle bay
    tri = [(-BX, BY, BH), (BX, BY, BH), (0, BY, BH + G)]
    B.add(tri, [(2, 1, 0)], [[(p[0], p[2]) for p in tri[::-1]]], m["brick"])
    window(B, m, (0, BY + 0.03, BH + 3.6), 3.0, 3.6, True)
    for s in (-1, 1):
        e, t = Vector((s * (BX + 1.3), 0, BH - 1.7)), Vector((0, 0, BH + G + 0.1))
        f, k = Vector((0, BY + 1.4, 0)), Vector((0, -3.0, 0))
        q = (e + k, e + f, t + f, t + k) if s > 0 else (e + f, e + k, t + k, t + f)
        roof(B, m, *q, 6.0 + s, 0.85, 8, False)
        L = (t - e).length
        B.box(((e.x + t.x) / 2, BY + 1.15, (e.z + t.z) / 2 - 0.25), (L, 0.45, 0.95), m["trim"], (0, s * math.degrees(math.atan2(t.z - e.z, abs(e.x))), 0), ch=0.08)
        nn = Vector((s * (t.z - e.z), 0, abs(e.x))).normalized()          # thick snow edge along the front of the gable

        def edge(u, v, e=e, t=t, nn=nn, s=s):
            a = math.pi * v
            k = (0.55 + 0.25 * noise.noise((u * 7, s * 3.0, 1.0))) * min(1.0, 0.25 + u * 12)
            p = e.lerp(t, u * 1.02 - 0.01) + Vector((0, BY + 1.0, 0)) + nn * 0.18
            return p + nn * (1.25 * k * math.sin(a)) + Vector((0, 0.62 * math.cos(a) * (0.7 + 0.5 * k), 0))
        B.grid(edge, 40, 10, m["snow"], flip=s > 0)
        pts = [e.lerp(t, i / 24) + Vector((0, BY + 1.75, -0.75 - 0.4 * abs(math.sin(math.pi * i / 6)))) for i in range(25)]
        K.bulbs_along(B, m, pts, 1.0, 0.17, 1)
    B.tube([(0, BY + 1.2, BH + G + 0.4), (0, BY + 1.2, BH + G + 1.6), (0, BY + 1.2, BH + G + 2.0), (0, BY + 1.2, BH + G + 3.8)], [0.2, 0.4, 0.14, 0.02], m["gold"], 12)
    for s in (-1, 1):                                        # dormers
        x = s * 25.0
        B.box((x, 6.4, H + 3.6), (4.2, 5.0, 5.2), m["trim"], grain="z", ch=0.08)
        window(B, m, (x, 8.92, H + 3.7), 2.0, 3.2, True)
        for q in (-1, 1):
            e, t = Vector((x + q * 2.9, 0, H + 5.6)), Vector((x, 0, H + 8.6))
            f, k = Vector((0, 9.6, 0)), Vector((0, 2.0, 0))
            roof(B, m, *((e + k, e + f, t + f, t + k) if q > 0 else (e + f, e + k, t + k, t + f)), 9.0 + s + q, 0.6, 3, False)
    tower(B, m, TX, D2)
    tower(B, m, -TX, D2)
    chimney(B, m, 9.6, -2.0, H, H + R + 7.5, 4.2)
    chimney(B, m, -22.0, -1.0, H, H + R + 4.5)
    chimney(B, m, 22.0, -1.0, H, H + R + 4.5)
    # entrance: steps, columns, balcony, doors
    for i in range(6):
        B.box((0, BY + 6.0 + 0.95 * (5 - i) * 0.5 + 0.4, 0.2 + 0.4 * i - 0.2), (13.5 - 0.5 * i, 2.0 + 0.95 * (5 - i), 0.42), m["trim"], ch=0.06)
    B.box((0, BY + 3.0, 1.1), (12.0, 7.0, 2.6), m["trim"], ch=0.08)
    for x in (-5.0, -3.3, 3.3, 5.0):
        column(B, m, x, BY + 5.4, 2.4, 10.4)
    B.box((0, BY + 3.0, 10.85), (12.6, 6.6, 0.9), m["trim"], ch=0.1)
    B.box((0, BY + 3.1, 11.45), (13.4, 7.4, 0.35), m["trim"], ch=0.08)
    snow_pad(B, m, (0, BY + 3.1, 11.6), 13.0, 7.0, 0.5)
    for i in range(23):
        x = -6.1 + 12.2 * i / 22
        B.tube([(x, BY + 6.3, 11.6), (x, BY + 6.3, 12.0), (x, BY + 6.3, 12.5), (x, BY + 6.3, 13.2)], [0.10, 0.19, 0.10, 0.14], m["trim"], 10)
    B.box((0, BY + 6.3, 13.3), (12.8, 0.6, 0.3), m["trim"], ch=0.06)
    snow_pad(B, m, (0, BY + 6.3, 13.42), 12.6, 0.6, 0.35)
    K.bulbs_along(B, m, [(-6.5 + 13.0 * i / 48, BY + 6.95, 11.2 - 0.7 * abs(math.sin(math.pi * i / 12))) for i in range(49)], 0.85, 0.15, 0)
    door(B, m, BY + 0.05, open_)
    for s in (-1, 1):
        K.lantern(B, m, (s * 4.15, BY + 6.7, 9.6), 1.5, not lk.get("lights_out"))
    B.pop()
    B.build()


def garden(m, lk, rng):
    F = K.FB("sm_garden", 3)
    lit = not lk.get("lights_out")
    for s in (-1, 1):                                        # gate pillars, open iron gates, railings
        x = s * 8.2
        F.box((x, -9.0, 2.6), (1.9, 1.9, 7.2), m["brick"], grain="z", ch=0.05)
        F.box((x, -9.0, 0.5), (2.3, 2.3, 1.6), m["stone"], ch=0.1)
        F.box((x, -9.0, 6.3), (2.5, 2.5, 0.45), m["trim"], ch=0.1)
        snow_pad(F, m, (x, -9.0, 6.5), 2.4, 2.4, 0.6)
        K.lantern(F, m, (x, -9.0, 9.0), 1.7, lit)
        K.wreath(F, m, (x, -8.0, 4.0), 0.66, 20 + s)
        n = 26
        for i in range(n):
            X = s * (9.7 + 0.95 * i)
            zg = ground(X, -9.0)
            F.tube([(X, -9.0, zg - 0.5), (X, -9.0, zg + 4.2), (X, -9.0, zg + 4.4), (X, -9.0, zg + 4.95)], [0.07, 0.07, 0.15, 0.01], m["iron"], 6)
        for zz in (0.9, 3.8):
            F.tube([(s * (9.0 + 0.95 * i), -9.0, ground(s * (9.0 + 0.95 * i), -9.0) + zz) for i in range(n + 1)], 0.07, m["iron"], 6)
        K.bulbs_along(F, m, [(s * (9.2 + 0.4 * i), -8.85, ground(s * (9.2 + 0.4 * i), -9.0) + 4.0 - 0.6 * abs(math.sin(i * 0.42))) for i in range(60)], 0.95, 0.13, 1)
        for i in range(4):                                   # little cone trees with lights along the drive
            y = -13.5 - 4.6 * i
            px = s * 8.6
            zg = ground(px, y)
            F.box((px, y, zg + 0.6), (1.7, 1.7, 1.5), m["trim"], ch=0.1)
            top = []

            def cone(u, v, px=px, y=y, zg=zg):
                a = 6.2832 * u
                r = 1.25 * (1 - v) ** 0.9 * (1 + 0.10 * noise.noise((math.cos(a) * 5 + px, math.sin(a) * 5 + y, v * 9))) + 0.02
                return (px + r * math.cos(a), y + r * math.sin(a), zg + 1.4 + 4.6 * v)
            F.grid(cone, 40, 24, m["hedge"])
            for j in range(70):
                a, v = j * 0.42, j / 69
                r = 1.25 * (1 - v) ** 0.9 + 0.10
                top.append((px + r * math.cos(a), y + r * math.sin(a), zg + 1.6 + 4.4 * v))
            K.bulbs_along(F, m, top, 0.7, 0.10, i)
    F.build()
    # the big tree on the lawn
    for x, y, h, r0 in ((19.5, -20.0, 22.0, 6.4),):
        needles = K.pine_mat()
        zg = ground(x, y)
        K.scatter([K.pine_mesh(9, h, r0, needles, m["bark"])], [(x, y, zg - 0.3)], random.Random(2), (1.0, 1.0))
        T = K.FB("sm_tree", 5)
        pts = []
        for j in range(260):
            a, v = j * 0.30, j / 259
            r = r0 * 0.93 * (1 - v) ** 0.95 + 0.15
            pts.append((x + r * math.cos(a), y + r * math.sin(a), zg + 2.6 + (h - 3.2) * v))
        K.bulbs_along(T, m, pts, 1.25, 0.21, 0, wire=False)
        c = Vector((x, y + 0.1, zg + h + 0.8))               # star
        st = K.glow("sm_flamestar", "#ffd257", 0.0 if lk.get("lights_out") else 7.0)
        P = [(math.sin(math.pi * i / 5) * (1.3 if i % 2 == 0 else 0.55), math.cos(math.pi * i / 5) * (1.3 if i % 2 == 0 else 0.55)) for i in range(10)]
        V = [tuple(c + Vector((p[0], 0, p[1]))) for p in P] + [tuple(c + Vector((0, 0.35, 0))), tuple(c - Vector((0, 0.35, 0)))]
        T.add(V, [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)], [[(0, 0)] * 3] * 20, st)
        T.build()


def build(rng, lk, open_=0.0, **kw):
    m = mats(lk)
    rng = random.Random(11)
    K.terrain("sm_ground", ground, -200, -260, 200, 110, 4.0, m["snow"])
    K.terrain("sm_near", lambda x, y: ground(x, y) + 0.03 + 0.10 * noise.noise((x * 0.5, y * 0.5, 7)), -44, -34, 44, 26, 0.7, m["snow"])
    lane = K.snow_mat("sm_drive", 1.1, "#ccd7ea")

    def drive(x, y):                                         # packed snow, two wheel tracks
        t = min(abs(x - 2.0), abs(x + 2.0))
        return 0.20 - 0.10 * math.exp(-(t / 0.55) ** 2) + 0.05 * noise.noise((x * 0.9, y * 0.9, 2)) - 0.02 * max(0, abs(x) - 5.2) ** 3
    K.terrain("sm_drive", drive, -7, -26, 7, 30, 0.35, lane)
    house(m, lk, open_)
    garden(m, lk, rng)
    pines = [K.pine_mesh(s, h, r, K.pine_mat(), m["bark"]) for s, h, r in ((1, 44, 8.4), (2, 37, 7.6), (3, 50, 8.8), (4, 30, 6.8))]
    spots = []
    for _ in range(1500):
        x, y = rng.uniform(-150, 150), rng.uniform(-190, 40)
        if (abs(x) < 42 and y > -66) or (y > -12 and abs(x) < 52):
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 46 for a, b, _z in spots):
            continue
        spots.append((x, y, ground(x, y) - 0.5))
    K.scatter(pines, spots, rng, (0.8, 1.3))
    HV.mountains(0.0)
    K.snow_cover(lk.get("snow_amount", 0.62), "sm_flame")
    if not lk.get("lights_out"):
        for x, y, z, e in ((0, CY + BY + 3.4, 9.6, 900), (-4.2, CY + BY + 7.6, 8.6, 260), (4.2, CY + BY + 7.6, 8.6, 260), (-11.5, -24.0, 1.6, 700), (11.5, -24.0, 1.6, 700),
                           (-25, -27.0, 1.6, 700), (25, -27.0, 1.6, 700), (-8.2, -7.2, 7.6, 260), (8.2, -7.2, 7.6, 260), (19.5, -12.5, 5.0, 260)):
            K.lamp((x, y, z), e, "#ffb066", 0.5)
    if lk.get("snowfall", 1):
        K.snowfall()
    if lk.get("mist", 1.0):
        c = lk.get("mist_card") or {}
        K.mist_cards(rng, [(-48, -40, 0), (48, -42, 0), (0, -72, 4)], c.get("color", "#5f82b4"), c.get("strength", 0.42), 60, 14, c.get("alpha", 0.55))
