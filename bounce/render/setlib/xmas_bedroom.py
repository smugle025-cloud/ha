"""xmas_bedroom: a kid's bedroom on Christmas Eve (film look), 20 wide, open toward +y. Bed on the left of the picture
(x 6, head at the back wall), snowy window in the middle (x 0.6), a small brick fireplace on the right (x -5, its opening
3.8 wide and 4.6 high, fire floor at [-5, -9.0, 0.3]) with one stocking. Looks: film_bedroom (night), film_bedroom_dawn
(the morning after: empty bed, cold fireplace). Built for "That's Not Santa"."""
import math
import random

import bpy
from mathutils import Vector, noise

import filmkit as K
import sets as S
import toonkit as T
from setlib import mansion_hall as MH
from setlib import snow_mansion as SM

W, BACK, H = 10.0, -8.0, 11.0
FX, FW, FH = -5.0, 1.9, 4.6                                # fireplace: centre, half width, height


def build(rng, lk, **kw):
    m = MH.hmats(lk)
    dawn = lk.get("empty")
    r = random.Random(3)
    m["paper"] = K.film_mat("xb_paper", "wallpaper", 3.6, "#4a6fa0", 0.80, 1.5, bump=0.25, rough=0.9, spec=0.15)
    m["fluff"] = T.clay("mh_fluff", "#f2ece0", 0.95, 0.1, 0.1, bump=0.7, scale=16)
    m["candle"] = T.clay("mh_candle", "#f4e8cf", 0.5, 0.2)
    old = MH.R
    MH.R = -BACK
    try:
        B = K.FB("bedroom", 5)
        # back wall: window hole and fireplace hole
        wx, ww, z0, z1 = 0.9, 3.0, 3.6, 8.8
        MH.wall(B, m, wx + ww / 2, W, 0, H)
        MH.wall(B, m, FX + FW, wx - ww / 2, 0, H)
        MH.wall(B, m, -W, FX - FW, 0, H)
        MH.wall(B, m, wx - ww / 2, wx + ww / 2, 0, z0)
        n, rr = 20, ww / 2
        for i in range(n):
            a, b = wx - rr + ww * i / n, wx - rr + ww * (i + 1) / n
            c = (a + b) / 2 - wx
            MH.wall(B, m, a, b, z1 - rr + math.sqrt(max(0, rr * rr - c * c)) - 0.05, H)
        MH.big_window(B, m, wx, BACK, z0, z1, ww, True, 0.0, 0.35)
        for a, b in ((wx + ww / 2 + 0.3, W), (FX + FW + 1.0, wx - ww / 2 - 0.3), (-W, FX - FW - 1.0)):
            MH.panels(B, m, a, b, BACK, r, 3.0)
        B.box((0, BACK + 0.2, H - 0.2), (2 * W, 0.5, 0.5), m["trim"], ch=0.1)
    finally:
        MH.R = old
    n = 18
    for i in range(n):                                       # floor
        y = BACK + 17.0 * (i + 0.5) / n
        c = r.uniform(-5, 5)
        for a, b in ((-W, c), (c, W)):
            B.box(((a + b) / 2, y, -0.15 + r.uniform(-.008, .008)), (b - a - 0.02, 17.0 / n - 0.025, 0.3), m["floor"], ch=0.02)
    for s in (-1, 1):
        v = [(s * W, BACK, 0), (s * W, 9, 0), (s * W, 9, H), (s * W, BACK, H)]
        B.add(v, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], [[(p[1], p[2]) for p in (v if s < 0 else v[::-1])]], m["paper"])
        B.box((s * (W - 0.1), 0.5, 1.5), (0.25, 17, 3.0), m["oak2"], grain="z", ch=0)
        for i in range(9):
            B.box((s * (W - 0.25), BACK + 1 + 2.0 * i, 1.6), (0.14, 1.5, 2.0), m["oak"], grain="z", ch=0.05)
        B.box((s * (W - 0.25), 0.5, 3.05), (0.35, 17, 0.24), m["oak"], ch=0.05)
    B.box((0, 0.5, H + 0.2), (2 * W, 17, 0.4), m["ceil"], ch=0)
    for y in (-6.5, -2.5, 1.5, 5.5):
        B.box((0, y, H - 0.2), (2 * W, 0.6, 0.6), m["oak"], ch=0.08)
    # fireplace
    dp = 2.8
    for s in (-1, 1):
        B.box((FX + s * (FW + 0.55), BACK + 0.25, FH / 2 + 0.3), (1.1, 1.5, FH + 0.6), m["brick2"] if "brick2" in m else m["brick"], grain="z", ch=0.04)
        B.box((FX + s * (FW + 0.25), BACK - dp / 2 - 0.4, FH / 2 + 0.5), (0.5, dp, FH + 1.6), m["brick"], grain="z", ch=0)
    B.box((FX, BACK + 0.25, FH + 0.65), (2 * FW + 2.2, 1.5, 1.3), m["brick"], ch=0.04)
    B.box((FX, BACK - dp - 0.1, 4), (2 * FW + 1, 0.4, 9.0), m["brick"], grain="z", ch=0)
    B.box((FX, BACK - dp / 2, 0.05), (2 * FW, dp + 0.6, 0.4), m["brick"], ch=0)
    B.box((FX, BACK - 0.7, FH + 3.5), (2 * FW + 1, 0.4, 5.5), m["soot"], ch=0)
    B.box((FX, BACK + 1.4, 0.12), (2 * FW + 2.8, 2.6, 0.26), m["brick"], ch=0.05)
    B.box((FX, BACK + 0.65, FH + 1.45), (2 * FW + 3.0, 2.3, 0.4), m["oak"], ch=0.08)
    B.box((FX, BACK + 0.10, (FH + 1.6 + H) / 2), (2 * FW + 1.6, 1.1, H - FH - 1.6), m["brick"], grain="z", ch=0.03)
    MH.garland(B, m, [(FX + 2.9 * (1 - 2 * i / 30), BACK + 1.7, FH + 1.62 - 0.45 * abs(math.sin(math.pi * i / 10))) for i in range(31)], r, True, 0.36)
    K.wreath(B, m, (FX, BACK + 0.72, 8.7), 0.95, 4)
    x, y, zz = FX + 1.5, BACK + 1.95, FH + 1.55
    B.tube([(x, y, zz - 0.45), (x, y, zz - 1.2), (x, y, zz - 1.75), (x - 0.18, y, zz - 2.15), (x - 0.55, y, zz - 2.35), (x - 0.80, y, zz - 2.35)], [0.30, 0.29, 0.29, 0.30, 0.26, 0.10], m["runner"], 14)
    B.tube([(x, y, zz - 0.25), (x, y, zz - 0.28), (x, y, zz - 0.68), (x, y, zz - 0.72)], [0.28, 0.37, 0.37, 0.28], m["fluff"], 14)
    for x in (FX - 1.9, FX + 0.1):
        B.tube([(x, BACK + 0.8, zz + 0.1), (x, BACK + 0.8, zz + 0.9)], 0.13, m["candle"], 12)
        if not dawn:
            B.tube([(x, BACK + 0.8, zz + 0.9 + q) for q in (0, 0.1, 0.24, 0.45)], [0.03, 0.08, 0.06, 0.005], m["flame"], 8)
    # bed (head at the back wall)
    bx, bw, by0, by1 = 5.9, 5.0, BACK + 0.4, 1.4
    paint = K.film_mat("xb_bed", "planks", 4.0, "#8f2f2c", 1.0, 1.7, bump=0.4, rough=0.45, sat=0.2)
    for x in (bx - bw / 2, bx + bw / 2):
        for y, h in ((by0 + 0.2, 5.2), (by1, 3.2)):
            B.box((x, y, h / 2), (0.5, 0.5, h), paint, grain="z", ch=0.05)
            B.tube([(x, y, h + q) for q in (0, 0.1, 0.3, 0.55, 0.66)], [0.2, 0.15, 0.34, 0.24, 0.03], m["gold"], 16)
        B.box((x, (by0 + by1) / 2, 1.4), (0.3, by1 - by0, 0.8), paint, ch=0.05)
    B.box((bx, by0 + 0.2, 3.3), (bw, 0.3, 3.0), paint, grain="z", ch=0.10)
    B.box((bx, by1, 2.0), (bw, 0.3, 1.8), paint, grain="z", ch=0.10)
    linen = K.film_mat("rm_linen", "cloth", 1.1, "#e6dccb", 1.0, 1.4, bump=0.35, rough=0.95, spec=0.1, sat=0.3)
    quilt = K.film_mat("rm_quilt", "quilt", 6.0, bump=0.6, rough=0.95, spec=0.1)
    B.box((bx, (by0 + by1) / 2, 1.85), (bw - 0.45, by1 - by0 - 0.5, 0.9), linen, ch=0.2)

    def pillow(u, v):
        a, e = 2 * math.pi * u, math.pi * (v - 0.5)
        q = lambda c, p: math.copysign(abs(c) ** p, c)
        x, y, z = q(math.cos(a), .45) * q(math.cos(e), .5), q(math.sin(a), .45) * q(math.cos(e), .5), q(math.sin(e), .9)
        k = 1 + 0.10 * noise.noise((x * 2 + 3, y * 2, z * 2))
        dent = 0.35 * math.exp(-((x / 0.45) ** 2 + (y / 0.6) ** 2)) if z > 0 else 0
        return (bx + 1.7 * x * k, by0 + 1.4 + 0.95 * y * k, 2.5 + 0.42 * (z - dent) * k)
    B.grid(pillow, 48, 24, linen, lambda u, v: (u * 6, v * 3))
    th = 0.12

    def q_full(u, v):
        x, y = (u - 0.5) * (bw + 2.4), by0 + 2.5 + (by1 - 0.3 - by0 - 2.5) * v
        ax, edge = abs(x), bw / 2 + 0.22
        top = 2.45 + 0.16 * noise.noise((x * 0.9, y * 0.9, 2)) + 0.05 * noise.noise((x * 3, y * 3, 5))
        if ax > edge:
            d = ax - edge
            return (bx + math.copysign(edge + 0.12 + 0.10 * math.sin(y * 3.1), x), y, max(0.4, 2.3 - d * 1.35 + 0.05 * math.sin(y * 4)))
        return (bx + x, y, top)

    def q_drag(u, v):                                       # pulled off the bed toward the fireplace
        x = 7.0 - 9.0 * v
        y = -2.3 + (u - 0.5) * (4.4 - 1.6 * v) - 1.2 * v
        z = 0.10 + 2.45 * max(0, min(1, 1 - (v - 0.40) / 0.12)) + (0.10 + 0.30 * min(1, v * 2.2)) * (abs(math.sin(x * 1.6 + 1.2 * noise.noise((x * .5, y, 0)))) + 0.4 * noise.noise((x * .8, y * .8, 3))) + 0.08 * abs(math.sin(u * 13 + x))
        return (x, y, z)
    fn = q_drag if dawn else q_full
    B.grid(fn, 70, 70, quilt, lambda u, v: (u * 7, v * 7.5), flip=not dawn if False else False)
    B.grid(lambda u, v: tuple(a - b for a, b in zip(fn(u, v), (0, 0, th))), 70, 70, linen, lambda u, v: (u * 7, v * 7))
    # rug, toy blocks, night table, small tree on it
    for k, (w, d, mat) in enumerate(((7.4, 5.0, m["rgold"]), (7.0, 4.6, m["runner"]))):
        B.grid(lambda u, v, w=w, d=d, k=k: (-2.0 + w / 2 * v * math.cos(6.2832 * u), -0.6 + d / 2 * v * math.sin(6.2832 * u), 0.03 + 0.015 * k), 44, 4, mat, lambda u, v, w=w, d=d: (v * w * math.cos(6.2832 * u), v * d * math.sin(6.2832 * u)), flip=True)
    B.box((2.85, BACK + 1.0, 1.25), (1.3, 1.5, 2.5), m["oak"], grain="z", ch=0.08)
    B.box((2.85, BACK + 1.0, 2.6), (1.45, 1.7, 0.2), m["oak"], ch=0.05)

    def cone(u, v):
        a = 6.2832 * u
        q = 0.62 * (1 - v) ** 0.9 * (1 + 0.12 * noise.noise((math.cos(a) * 5, math.sin(a) * 5, v * 9))) + 0.02
        return (2.75 + q * math.cos(a), BACK + 1.2 + q * math.sin(a), 2.95 + 1.9 * v)
    B.grid(cone, 30, 18, m["fir2"])
    B.tube([(2.75, BACK + 1.2, 2.7), (2.75, BACK + 1.2, 3.0)], 0.22, m["runner"], 12)
    if not dawn:
        K.bulbs_along(B, m, [(2.75 + (0.62 * (1 - v) + 0.06) * math.cos(v * 26), BACK + 1.2 + (0.62 * (1 - v) + 0.06) * math.sin(v * 26), 3.0 + 1.75 * v) for v in [i / 60 for i in range(61)]], 0.42, 0.075, 0)
    for i, (x, y, a, c) in enumerate(((-7.6, 0.4, 20, "gift1"), (-8.5, 0.8, -15, "gift3"), (-8.0, 0.55, 40, "gift2"))):
        mt = {"gift1": "#c3202c", "gift2": "#d9a441", "gift3": "#2d5fae"}[c]
        B.box((x, y, 0.45 + (0.8 if i == 2 else 0)), (0.8, 0.8, 0.8), T.clay("xb_" + c, mt, 0.5, 0), (0, 0, a), ch=0.07)
    B.build()
    f = lk.get("room_fill") or dict(color="#ffd0a0", energy=2300.0)
    for x, y, z, k in ((4.5, 8.0, 7.6, 1.0), (-6.0, 8.0, 6.5, 0.55)):
        K.lamp((x, y, z), f["energy"] * k, f["color"], 2.2)
    # outside
    K.terrain("xb_snow", lambda x, y: -4 + 0.6 * noise.noise((x * .1, y * .1, 1)) + 0.10 * max(0, -y - 40), -90, -170, 90, -12, 4.0, m["snow"])
    pines = [K.pine_mesh(s, h, w, K.pine_mat(), m["bark"]) for s, h, w in ((1, 40, 8.4), (2, 33, 7.6))]
    sp = []
    q = random.Random(3)
    for _ in range(300):
        x, y = q.uniform(-60, 60), q.uniform(-130, -44)
        if all((x - a) ** 2 + (y - b) ** 2 > 70 for a, b, _z in sp):
            sp.append((x, y, -4.5 + 0.10 * max(0, -y - 40)))
    K.scatter(pines, sp, q, (0.8, 1.2))
    K.snowfall(500, (24, 18, 20), (0, -20.0, 2))
