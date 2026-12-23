"""hollow_village: a moonlit mountain village at the edge of a pine forest, a lantern at every door (film look: path
traced, see render/filmkit.py). Characters stand on the cobbled lane at y 0; cottages, fence, forest and mountains are
behind them (-y), the forest edge starts at y -95. Look "film_night" (default), "film_dawn" (grey-pink morning).

Look keys: "view": "window" puts the village 15 studs lower and 26 further back (seen from an upstairs room);
"dark_house": index of a house whose lantern and windows are out. Built for "The Hollow" (2026-12).
"""
import math
import random

from mathutils import Vector, noise

import filmkit as K
import sets as S


def ground(x, y):
    """Height of the land."""
    d = max(0.0, -y - 24.0)
    h = 0.115 * d + 9.0 * max(0.0, d - 70.0) / 130.0
    side = max(0.0, abs(x) - 70.0)
    h += 0.06 * side
    amp = min(1.0, (max(0.0, -y - 9.0) + max(0.0, y - 9.0) + side) / 40.0)
    h += amp * (3.6 * noise.noise(Vector((x * 0.022, y * 0.022, 3.1))) + 0.8 * noise.noise(Vector((x * 0.09, y * 0.09, 1.7))))
    if y > 24:
        h -= 0.10 * (y - 24)
    return h


# x, y, yaw, width, depth, height
HOUSES = [(-17, -19, 12, 15, 12, 9.0), (19, -22, -14, 16, 12, 9.5), (-41, -25, 20, 14, 12, 8.5), (44, -30, -22, 15, 12, 9.0),
          (2, -47, 3, 15, 12, 9.0), (-27, -52, 14, 14, 11, 8.5), (30, -55, -10, 14, 12, 9.0), (-58, -50, 25, 14, 11, 8.5),
          (60, -58, -25, 15, 12, 9.0), (-10, -74, 6, 14, 11, 8.5), (17, -80, -6, 13, 11, 8.5), (-42, -80, 15, 14, 11, 8.5),
          (47, -84, -15, 14, 11, 8.5), (-72, -78, 24, 13, 11, 8.0), (76, -86, -24, 13, 11, 8.0), (-68, -20, 38, 14, 11, 8.5),
          (72, -28, -36, 14, 11, 8.5)]


def _more(n=40):
    """The rest of the village: exactly forty houses."""
    r, out = random.Random(77), list(HOUSES)
    for _ in range(40000):
        if len(out) >= n:
            break
        x, y = r.uniform(-124, 124), r.uniform(-114, -32)
        if abs(x + 4) < 27 and y < -84:                                # open meadow where the Hollow comes out
            continue
        if all(math.hypot(x - h[0], y - h[1]) > 19.0 for h in out):
            out.append((x, y, -x * 0.32 + r.uniform(-9, 9), r.uniform(12.5, 14.5), 11, r.uniform(8.0, 9.0)))
    return out


HOUSES = _more()


def mountains(z0=0.0):
    # mountains: far ridges in two layers
    for R, hh, sd in ((620, 210, 1.3), (980, 400, 7.7)):
        def mt(u, v, R=R, hh=hh, sd=sd):
            a = math.radians(200 + 140 * u)
            q = Vector((math.cos(a) * 3.2 + sd, math.sin(a) * 3.2, v * 1.6))
            r = noise.ridged_multi_fractal(q, 0.9, 2.1, 7, 1.0, 2.0) / 2.6
            hz = hh * (v ** 0.9) * (0.35 + 0.75 * r)
            rr = R + 260 * v + 30 * noise.noise(q * 3)
            return (rr * math.cos(a), rr * math.sin(a), hz - 12 + z0)
        g = K.FB("hv_mount")
        g.grid(mt, 200, 40, K.film_mat("hv_mountain%d" % R, "rock", 170.0, "#8fa0b8", 0.6, 1.0, bump=1.0, rough=0.95, uv=False))
        g.build()


def build(rng, lk, z0=0.0, y0=0.0, near=True, lights=2):
    m = K.mats()
    snow = lk.get("snow")
    if snow:                                                             # winter: see snow_village.py
        m = dict(K.winter_mats())
        m["ground"] = m["snow"]
        m["cobble"] = K.snow_mat("fk_snow_lane", 1.0, "#d5dfee")
        K.XMAS["on"] = True
    rng = random.Random(11)
    dark = lk.get("dark_house", -1)
    lit_all = not lk.get("lights_out")

    def gz(x, y):
        return ground(x, y - y0) + z0

    K.terrain("hv_ground", gz, -260, -320, 260, 130, 4.0, m["ground"])
    if near:
        K.terrain("hv_near", lambda x, y: gz(x, y) + 0.02 + 0.10 * noise.noise(Vector((x * 0.5, y * 0.5, 7))), -46, -14, 46, 26, 0.8, m["ground"])
        K.terrain("hv_lane", lambda x, y: gz(x, y) + 0.13 - 0.02 * abs(y - 0.8) ** 1.5 + 0.05 * noise.noise(Vector((x * 0.8, y * 0.8, 2))),
                  -60, -4.6 + 0, 60, 6.4, 0.7, m["cobble"])

    H = K.FB("hv_houses", 4)
    for i, (x, y, yaw, w, d, h) in enumerate(HOUSES):
        lit = lit_all and i != dark
        r = random.Random(100 + i)
        near_h = i < lights
        K.cottage(H, m, x, y + y0, gz(x, y + y0) + 0.1, yaw, r, w, d, h, lit=lit, lantern_on=lit, light=near_h and lit, detail=i < 10 and near,
                  door_open=72 if i == lk.get("open_house", -1) else 0)
    if near:
        F = K.FB("hv_props", 9)
        K.fence(F, m, [(-46, -8.5), (-28, -7.6), (-24.5, -7.4)], gz)
        K.fence(F, m, [(-9.5, -7.6), (4, -7.2), (9, -7.4)], gz)
        K.fence(F, m, [(29, -8.2), (48, -9.5)], gz)
        for (x, y) in ((-26.5, -10.5), (-24.4, -9.6), (10.6, -12.4)):
            K.barrel(F, m, (x, y, gz(x, y)))
        K.woodpile(F, m, (29.5, -13.5, gz(29.5, -13.5)), 8, 7, 4)
        K.woodpile(F, m, (-31.5, -14.5, gz(-31.5, -14.5)), -14, 5, 3)
        K.dead_tree(F, m["bark"], (-6.5, -13.5, gz(-6.5, -13.5) - 0.4), 22, 5, 0.85, (0.12, 0.05))
        F.build()
    H.build()

    needles = K.pine_mat()
    pines = [K.pine_mesh(s, h, r, needles, m["bark"]) for s, h, r in ((1, 44, 8.4), (2, 37, 7.6), (3, 50, 8.8), (4, 30, 6.8))]
    spots = []

    def ok(x, y, r):
        return all(math.hypot(x - hx, y - hy) > r for hx, hy, *_ in HOUSES)
    for _ in range(2600):
        x, y = rng.uniform(-250, 250), rng.uniform(-300, -14)
        edge = -118 + 14 * noise.noise(Vector((x * 0.03, 0.4, 0))) + 0.42 * max(0, abs(x) - 85)
        if y > edge or y > -12:
            if not (abs(x) > 118 or rng.random() < 0.02) or y > -12:
                continue
        if not ok(x, y, 12.5):
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < (5.6 + 0.02 * -b) ** 2 for a, b, _z in spots):
            continue
        spots.append((x, y, 0))
    spots = [(x, y + y0, gz(x, y + y0) - 0.5) for x, y, _ in spots]
    if near:                                                              # the other side of the lane, for shots looking back
        r2 = random.Random(31)
        for _ in range(170):
            x, y = r2.uniform(-120, 120), 46 + 48 * r2.random() ** 0.8
            if all((x - a) ** 2 + (y - b) ** 2 > 42 for a, b, _z in spots):
                spots.append((x, y, gz(x, y) - 0.5))
    K.scatter(pines, spots, rng, (0.8, 1.28))

    rocks = [K.rock_mesh(s, m["rock"]) for s in (1, 2, 3)]
    rs = []
    for _ in range(70):
        x, y = rng.uniform(-120, 120), rng.uniform(-140, -9)
        if ok(x, y, 11):
            rs.append((x, y + y0, gz(x, y + y0)))
    if near:
        rs += [(x, y, gz(x, y)) for x, y in ((-12, -8.8), (7, 9.5), (-10, 10.5), (17, -8.6), (24, 10), (-22, 9.5))]
    K.scatter(rocks, rs, rng, (0.6, 2.2))
    if near and not snow:
        gm = S.mat("hv_grass", "#3d4c2a", 0.8, 0, 0.2)
        tufts = [K.grass_mesh(s, gm) for s in (1, 2, 3, 4)]
        gs = []
        for _ in range(1500):
            x, y = rng.uniform(-44, 44), rng.uniform(-15, 22)
            if -5.0 < y < 6.8 and not (rng.random() < 0.1 and (y < -3.6 or y > 5.6)):
                continue
            if noise.noise(Vector((x * 0.12, y * 0.12, 9))) > -0.12 and ok(x, y, 9.0):
                gs.append((x, y, gz(x, y)))
        K.scatter(tufts, gs, rng, (0.6, 1.5))

    mountains(z0)
    if lk.get("mist", 1.0):
        k = lk.get("mist_card") or {}
        K.mist_cards(rng, [(-40, -36 + y0, gz(-40, -36 + y0) - 1), (30, -40 + y0, gz(30, -40 + y0) - 1), (0, -64 + y0, gz(0, -64 + y0) - 1),
                           (-60, -88 + y0, gz(-60, -88 + y0) - 1), (55, -92 + y0, gz(55, -92 + y0) - 1), (0, -97 + y0, gz(0, -97 + y0) - 1)],
                     k.get("color", "#5f82b4"), k.get("strength", 0.42), 90, 16, k.get("alpha", 0.55))
