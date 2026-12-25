"""mirror_gate: the gate square of Prettyville, a too-perfect fairy-tale town: white walls, blue pointed roofs, pastel houses,
round hedges, roses, bunting and a castle on the hill. Characters stand on the cobbles around y 0 (x -13..13, y -7..9); the
gate (0, -17) leads into the town street. The magic mirror and the launch pad are props (render/swampprops.py). Look
"film_town". Look keys: "party": the gate has the EVERYBODY WELCOME banner. Built for "Too Ugly? Boing!"."""
import math
import random

import bpy
from mathutils import Vector, noise

import filmkit as K
import sets as S
import swampkit as W
import toonkit as T

TAU = 2 * math.pi


def ground(x, y):
    d = max(0.0, -y - 90.0)
    h = 26.0 * T.smooth(0, 60, d) * math.exp(-(x / 60.0) ** 2) + 0.05 * max(0.0, abs(x) - 60)
    return h + (0.9 * noise.noise((x * 0.05, y * 0.05, 3)) if abs(x) > 24 or y < -100 else 0)


def mats():
    m = dict(W.mats())
    w = lambda n, c: K.film_mat("mg_" + n, "plaster", 8.0, c, 1.0, 1.75, bump=0.30, rough=0.85, sat=0.15)
    r = lambda n, c: K.film_mat("mg_" + n, "shingles", 6.0, c, 1.0, 2.7, bump=1.0, rough=0.6, sat=0.10)
    m.update(pink=w("pink", "#f7b6c2"), mint=w("mint", "#a9e0c4"), sky=w("sky", "#a8d2f2"), lemon=w("lemon", "#fbe19a"), lilac=w("lilac", "#cdb8f0"), cream=w("cream", "#fff1dc"),
             rblue=r("rblue", "#4f86d8"), rpink=r("rpink", "#e06a86"), rteal=r("rteal", "#38a89d"), rviolet=r("rviolet", "#8a68d0"),
             wall=K.film_mat("mg_wall", "stonewall", 6.0, "#ffe9cf", 0.9, 3.6, bump=0.8, rough=0.8, sat=0.25), trim=K.film_mat("mg_trim", "plaster", 7.0, "#fffaf0", 0.9, 1.8, bump=0.2, rough=0.7, sat=0.1),
             beam=K.film_mat("mg_beam", "planks", 5.0, "#b5794a", 0.9, 1.9, bump=0.6, rough=0.7, sat=0.5), cobble=K.film_mat("mg_cobble", "cobble", 7.5, "#ffe3c4", 0.9, 3.5, bump=0.8, rough=0.7, uv=False, sat=0.35),
             lawn=K.film_mat("mg_lawn", "ground", 6.0, "#7ccf3e", 1.0, 2.0, bump=0.7, rough=0.9, uv=False, sat=0.15), dark=K.flat("mg_glass", "#5f93c4", 0.08, 0.7), hedge=W.leaf_mat("mg_hedge", [(0, "#1f6a2a"), (0.6, "#3f9a35"), (1, "#8cd04a")], 0.3),
             rose=W.leaf_mat("mg_rose", [(0, "#d02a4a"), (0.6, "#f0567a"), (1, "#ffb0c4")], 0.3), wrose=W.leaf_mat("mg_wrose", [(0, "#ffd9e2"), (0.6, "#fff4ee"), (1, "#ffffff")], 0.3),
             silver=K.flat("mg_silver", "#cfd6de", 0.2, 0.6, 0.9), flag0=T.coat_mat("mg_flag0", "#f05a78", 1.0), flag1=T.coat_mat("mg_flag1", "#ffd24a", 1.0), flag2=T.coat_mat("mg_flag2", "#4fb0f0", 1.0), flag3=T.coat_mat("mg_flag3", "#fff6e6", 1.0))
    return m


# ------------------------------------------------------------------ pieces

def window(B, m, c, w, h, yaw=0.0):
    """Round-topped window with a white frame, facing local +y."""
    B.push(c, (0, 0, yaw))
    r, n = w / 2, 10
    zt = h / 2 - r
    pts = [(-r, -h / 2), (r, -h / 2)] + [(r * math.cos(math.pi * i / n), zt + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    B.add([(x, 0.05, z) for x, z in pts], [tuple(range(len(pts)))[::-1]], [[(x, z) for x, z in pts][::-1]], m["dark"])
    B.tube([(r * math.cos(math.pi * i / n), 0.08, zt + r * math.sin(math.pi * i / n)) for i in range(n + 1)], 0.16, m["trim"], 6)
    for s in (-1, 1):
        B.box((s * r, 0.08, (zt - h / 2) / 2), (0.30, 0.28, zt + h / 2), m["trim"], ch=0.04)
    B.box((0, 0.10, 0), (0.12, 0.16, h), m["trim"], ch=0.02)
    B.box((0, 0.10, -h * 0.08), (w, 0.16, 0.12), m["trim"], ch=0.02)
    B.box((0, 0.24, -h / 2 - 0.12), (w + 0.8, 0.6, 0.28), m["trim"], ch=0.05)
    B.pop()


def cone_roof(B, m, c, r, h, mat, flag=None, ball=True):
    c = Vector(c)
    B.grid(lambda u, v: (c.x + r * (1 - v) ** 1.12 * math.cos(TAU * u), c.y + r * (1 - v) ** 1.12 * math.sin(TAU * u), c.z + h * v - 0.35 * (1 - v) ** 6), 28, 14, mat, lambda u, v: (u * TAU * r, v * h), smooth=False)
    B.tube([(c.x + r * 0.99 * math.cos(TAU * i / 28), c.y + r * 0.99 * math.sin(TAU * i / 28), c.z - 0.33) for i in range(29)], 0.18, m["trim"], 6)
    B.tube([c + Vector((0, 0, h - 0.3)), c + Vector((0, 0, h + 1.0 + r * 0.25))], [0.12, 0.05], m["gold"], 8)
    if ball:
        B.tube([c + Vector((0, 0, h + z)) for z in (0.0, 0.1, 0.35, 0.6, 0.7)], [0.05, 0.26, 0.36, 0.26, 0.05], m["gold"], 12)
    if flag:
        z = c.z + h + 0.9 + r * 0.25
        B.grid(lambda u, v: (c.x - 0.1 - 2.4 * u * r / 3.6, c.y + 0.25 * math.sin(u * 7), z - (0.55 - v * 1.1) * (1 - 0.75 * u) * r / 3.6), 12, 2, m[flag])


def tower(B, m, x, y, r, h, wall, roof, z=0.0, flag=None, wins=(), rh=None):
    n = 26
    B.grid(lambda u, v: (x + r * (1 + 0.10 * (1 - v) ** 5) * math.cos(TAU * u), y + r * (1 + 0.10 * (1 - v) ** 5) * math.sin(TAU * u), z - 1 + (h + 1) * v), n, 6, m[wall], lambda u, v: (u * TAU * r, v * h))
    for zz, rr, t in ((h, r + 0.45, 0.45), (h - 1.4, r + 0.10, 0.25), (1.0, r + 0.35, 0.35)):
        B.tube([(x + rr * math.cos(TAU * i / n), y + rr * math.sin(TAU * i / n), z + zz) for i in range(n + 1)], t, m["trim"], 8)
    for i in range(18):
        a = TAU * i / 18
        B.box((x + (r + .32) * math.cos(a), y + (r + .32) * math.sin(a), z + h - 0.75), (0.5, 0.36, 0.8), m["trim"], (0, 0, 90 + math.degrees(a)), ch=0.06)
    cone_roof(B, m, (x, y, z + h + 0.5), r + 1.0, rh or r * 2.7, m[roof], flag)
    for a, zz, w, hh in wins:
        q = math.radians(a)
        window(B, m, (x + (r + 0.02) * math.sin(q), y + (r + 0.02) * math.cos(q), z + zz), w, hh, -a)


def roses(B, m, c, s, seed, mat="rose", n=34):
    r = random.Random(seed)
    c = Vector(c)
    W.leaf_cloud(B, c + Vector((0, 0, 0.55 * s)), 1.0 * s, 300, r, m["hedge"], 0.34 * s ** 0.5, 0.8)
    for _ in range(n):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0.5, 0.8)))).normalized()
        p = c + Vector((d.x * s, d.y * s, 0.55 * s + d.z * 0.82 * s))
        for k in range(10):
            a = 2.4 * k
            q = d.orthogonal().normalized()
            t = d.cross(q)
            o = q * math.cos(a) + t * math.sin(a)
            W.leaf(B, p + d * 0.02 * k, o * (0.5 + 0.05 * k) + d * (0.15 + 0.10 * k), d, 0.21 - 0.010 * k, 0.17, m[mat], r.uniform(0.2, 0.9), 0.3)


def topiary(B, m, c, seed, balls=(1.5, 1.1, 0.75), pot=True):
    r = random.Random(seed)
    x, y, z = c
    if pot:
        B.tube([(x, y, z), (x, y, z + 0.15), (x, y, z + 1.3), (x, y, z + 1.35), (x, y, z + 1.65), (x, y, z + 1.6)], [0.75, 0.80, 1.05, 1.20, 1.20, 0.9], m["trim"], 18)
        z += 1.4
    B.tube([(x, y, z), (x, y, z + 2 * sum(balls) + 0.8)], 0.14, m["beam"], 7)
    z += 0.9
    for b in balls:
        z += b
        W.leaf_cloud(B, (x, y, z), b, int(520 * b), r, m["hedge"], 0.30, 1.0)
        z += b * 0.95


def bunting(B, m, a, b, sag=1.6, n=14):
    a, b = Vector(a), Vector(b)
    f = lambda t: a.lerp(b, t) - Vector((0, 0, sag * 4 * t * (1 - t)))
    B.tube([f(i / 24) for i in range(25)], 0.04, m["trim"], 5)
    for i in range(n):
        t = (i + 0.5) / n
        p, d = f(t), (f(min(1, t + 0.01)) - f(max(0, t - 0.01))).normalized()
        w = (b - a).length / n * 0.40
        B.add([(p - d * w)[:], (p + d * w)[:], (p + Vector((0, 0.05, -1.15)))[:]], [(0, 1, 2)], [[(0, 0), (1, 0), (.5, 1)]], m["flag%d" % (i % 4)])


def cloud_mesh(seed, mat):
    r = random.Random(seed)
    B = K.FB("cloud%d" % seed)
    for i in range(16):
        x = r.gauss(0, 6.5)
        q = max(1.6, 5.2 - abs(x) * 0.34) * r.uniform(0.75, 1.15)
        c, o = Vector((x, r.gauss(0, 2.0), q * 0.45 + r.uniform(-.3, 1.6))), r.uniform(0, 90)

        def f(u, v, c=c, q=q, o=o):
            d = Vector((math.cos(TAU * u) * math.sin(math.pi * v), math.sin(TAU * u) * math.sin(math.pi * v), math.cos(math.pi * v)))
            p = c + d * q * (1 + 0.16 * noise.noise(d * 1.8 + Vector((o, 0, 0))) + 0.07 * noise.noise(d * 5 + Vector((0, o, 0))))
            p.z = max(p.z, -0.4 + 0.15 * p.z)
            return p[:]
        B.grid(f, 26, 14, mat, flip=True)
    return W.unlink(B.build())


def castle(B, m, x, y, z):
    B.box((x, y, z + 9), (46, 22, 26), m["cream"], grain="z")
    for sx in (-1, 1):
        tower(B, m, x + sx * 23, y + 9, 5.0, 30, "cream", "rblue", z, "flag0", [(0, 22, 2.2, 4), (0, 12, 2.2, 4)])
        tower(B, m, x + sx * 11, y + 6, 4.2, 44, "cream", "rpink" if sx > 0 else "rviolet", z, "flag1", [(0, 36, 2.0, 4), (0, 26, 2.0, 4)])
        tower(B, m, x + sx * 34, y + 2, 4.0, 22, "cream", "rteal", z, "flag2", [(0, 15, 2.0, 4)])
    tower(B, m, x, y - 4, 6.4, 58, "cream", "rblue", z, "flag0", [(0, 48, 3, 6), (0, 36, 3, 6)], 24)
    for i in range(5):
        window(B, m, (x - 16 + 8 * i, y + 11.05, z + 15), 2.6, 5.5)
    for i in range(24):
        B.box((x - 23 + 2 * i, y + 11, z + 22.8), (1.1, 0.9, 1.6), m["trim"], ch=0.05)


def build(rng, lk):
    m = mats()
    r = random.Random(4)
    K.terrain("mg_lawn", lambda x, y: ground(x, y) - 0.06, -170, -230, 170, 60, 3.0, m["lawn"])
    K.terrain("mg_square", lambda x, y: 0.02 + 0.04 * noise.noise((x * .4, y * .4, 1)), -21, -17, 21, 26, 0.7, m["cobble"])
    K.terrain("mg_street", lambda x, y: 0.03 + ground(x, y) + 0.04 * noise.noise((x * .4, y * .4, 1)), -5.2, -96, 5.2, -16, 0.8, m["cobble"])
    B = K.FB("mg_gate", 3)
    # the town wall with its gate
    GY = -17.0
    for sx in (-1, 1):
        B.box((sx * 42, GY, 5.0), (62, 3.0, 12), m["wall"], grain="z", ch=0.1)
        B.box((sx * 42, GY, 11.2), (62, 3.9, 0.7), m["trim"], ch=0.1)
        for i in range(26):
            B.box((sx * (12.6 + 2.35 * i), GY + 1.4, 12.4), (1.35, 0.9, 1.9), m["trim"], ch=0.08)
        tower(B, m, sx * 8.6, GY + 0.6, 3.5, 17.5, "cream", "rblue", 0, "flag0" if sx < 0 else "flag1", [(0, 13.0, 1.7, 3.2), (0, 6.6, 1.7, 3.2)])
        tower(B, m, sx * 36, GY + 0.5, 3.4, 14.5, "cream", "rpink", 0, "flag2", [(0, 10.6, 1.6, 3.0)])
    AW, AH = 4.6, 6.0                                                            # arch: half width, straight height
    n = 18

    def lintel(yy, flip):
        vs = [(AW * math.cos(math.pi * i / n), yy, AH + AW * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(6.4 * math.cos(math.pi * i / n) * 1.0, yy, 14.0) for i in range(n + 1)]
        B.add(vs, [((i, i + 1, n + 2 + i, n + 1 + i) if flip else (n + 1 + i, n + 2 + i, i + 1, i)) for i in range(n)], [[(vs[j][0], vs[j][2]) for j in ((i, i + 1, n + 2 + i, n + 1 + i) if flip else (n + 1 + i, n + 2 + i, i + 1, i))] for i in range(n)], m["cream"])
    lintel(GY + 1.6, False)
    lintel(GY - 1.6, True)
    B.grid(lambda u, v: (AW * math.cos(math.pi * u), GY + 1.6 - 3.2 * v, AH + AW * math.sin(math.pi * u)), n, 2, m["wall"], lambda u, v: (u * 14, v * 3), smooth=False)
    for i in range(n + 1):
        a = math.pi * i / n
        B.box(((AW + .1) * math.cos(a), GY + 1.75, AH + (AW + .1) * math.sin(a)), (0.92, 0.6, 1.1), m["trim"], (0, 90 - math.degrees(a), 0), ch=0.10)
    for sx in (-1, 1):
        for i in range(6):
            B.box((sx * (AW + 0.1), GY + 1.75, 0.5 + 1.0 * i), (1.1, 0.6, 0.94), m["trim"], ch=0.10)
    B.box((0, GY + 0.2, 14.4), (13.4, 4.2, 0.8), m["trim"], ch=0.12)
    for i in range(6):
        B.box((-5.0 + 2.0 * i, GY + 1.8, 15.5), (1.2, 0.8, 1.6), m["trim"], ch=0.08)
    B.build()
    se = T._empty("mg_sign", bpy.context.scene.collection, None, (0, GY + 2.2, 12.5))        # the painted name board
    B = K.FB("mg_board")
    B.box((0, 0, 0), (9.6, 0.36, 1.9), m["flag0"] if not lk.get("party") else m["flag2"], ch=0.10)
    for z in (-1.0, 1.0):
        B.box((0, 0.05, z), (10.0, 0.5, 0.24), m["gold"], ch=0.06)
    for sx in (-1, 1):
        B.box((sx * 4.9, 0.05, 0), (0.24, 0.5, 2.2), m["gold"], ch=0.06)
    B.build(se)
    W.text("PRETTYVILLE", 1.28, K.flat("mg_ink", "#fff8ea", 0.4, 0.3), se, (0, 0.20, -0.04), depth=0.04)
    # houses along the street and behind the wall
    H = K.FB("mg_houses", 4)
    cols, roofs = ["pink", "mint", "sky", "lemon", "lilac"], ["rpink", "rteal", "rblue", "rviolet"]
    hs = [(sx * (13.5 + 0.4 * (i % 2)), -30 - 15.5 * i, -sx * 90 + sx * 14) for i in range(4) for sx in (-1, 1)] + [(sx * (31 + 17 * j), -33 - 13 * (j % 2) - 21 * k, -sx * (10 + 5 * k)) for j in range(4) for k in range(3) for sx in (-1, 1)]
    for i, (x, y, yaw) in enumerate(hs):
        rr = random.Random(50 + i)
        K.cottage(H, m, x, y, ground(x, y), yaw, rr, rr.uniform(12, 14.5), 11, rr.uniform(9, 12.5), lit=False, lantern_on=False, light=False, detail=i < 14, chimney=True, roof=m[roofs[(i * 3 + 1) % 4]], wall=m[cols[i % 5]])
    H.build()
    C = K.FB("mg_castle", 5)
    castle(C, m, 0, -150, ground(0, -150) - 1)
    C.build()
    # hedges, roses, pots, bunting
    G = K.FB("mg_garden", 6)
    for sx in (-1, 1):
        topiary(G, m, (sx * 5.9, -11.2, 0), 3 + sx)
        topiary(G, m, (sx * 17.5, -5.0, 0), 13 + sx, (1.7, 1.2, 0.8))
        for i in range(5):
            roses(G, m, (sx * (12.0 + 2.2 * i), -13.2 + 0.4 * math.sin(i * 2), 0), 1.25, 20 + i + 9 * sx, "rose" if i % 2 else "wrose")
        for i in range(6):
            roses(G, m, (sx * (20.0 + 0.4 * math.sin(i * 3)), -10.5 + 3.4 * i, 0), 1.35, 40 + i + 9 * sx, "wrose" if i % 2 else "rose")
        bunting(G, m, (sx * 5.6, -14.6, 15.6), (sx * 24, -2, 11.0), 2.4, 16)
        G.tube([(sx * 24, -2, -1), (sx * 24, -2, 11.4)], [0.22, 0.16], m["trim"], 9)
        G.tube([(sx * 24, -2, 11.3 + z) for z in (0, 0.1, 0.4, 0.7, 0.8)], [0.05, 0.28, 0.40, 0.28, 0.05], m["gold"], 12)
    bunting(G, m, (-8.6, -29, 11), (8.6, -29, 11), 1.6, 14)
    bunting(G, m, (-8.6, -44, 12), (8.6, -44, 12), 1.6, 14)
    G.build()
    # round trees on the hill and outside, clouds
    B = K.FB("mg_tree", 8)
    B.tube([(0, 0, -1), (0, 0, 7)], [0.7, 0.5], m["beam"], 8)
    W.leaf_cloud(B, (0, 0, 10), 5.0, 1500, random.Random(3), m["hedge"], 1.0, 0.95)
    tr = W.unlink(B.build())
    ts = []
    for _ in range(900):
        x, y = r.uniform(-150, 150), r.uniform(-215, -20)
        if abs(x) < 24 + 0.0 * y and y > -100 or (abs(x) < 46 and -168 < y < -132) or (y > -92 and abs(x) < 92) or any((x - a) ** 2 + (y - b) ** 2 < 85 for a, b, _z in ts) or (abs(x) < 8 and y > -140):
            continue
        ts.append((x, y, ground(x, y)))
    K.scatter([tr], ts[:120], r, (0.7, 1.3))
    cm = T.clay("mg_cloud", "#ffffff", 1.0, 0, 0.0, bump=0)
    cm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = S.hexcol("#dcecff")
    cm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.42
    cm["no_fog"] = True
    cl = [cloud_mesh(s, cm) for s in (1, 2, 3)]
    for i, (x, y, z, s) in enumerate(((-90, -330, 120, 3.2), (70, -360, 150, 3.6), (150, -300, 80, 2.6), (-170, -300, 70, 2.8), (10, -420, 200, 4.0), (-40, -300, 230, 3.0), (-240, -260, 150, 3.4), (240, -260, 170, 3.4), (110, -260, 240, 2.6), (-130, -240, 260, 2.8))):
        for me in cl[i % 3]:
            o = S._link(bpy.data.objects.new("cloud", me))
            o.location, o.scale, o.rotation_euler = (x, y, z), (s, s, s), (0, 0, 0.4 * math.sin(i * 2))
            o.visible_shadow = False
