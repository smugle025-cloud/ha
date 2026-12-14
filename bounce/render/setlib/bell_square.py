"""bell_square: the old town square at midnight, under the clock tower (saved set; metadata in bell_square.json).

Night by default. Dark cobblestones; the clock tower itself is NOT part of the set: place it per beat as a prop
({"prop": "clock_tower", "name": "tower", "pos": [0, -30, 0]}), and the bell ("tower_bell") inside its belfry at
z 41.4 to swing it. Around the square: crooked old houses with a few warm lit windows, iron lamp posts with a
soft glow (faces stay readable), a dry stone fountain on screen-left, a bare tree on screen-right, low mist.
Built for "the 301st bell" (2026-12).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, _noise_mat


def _house(B, x, y, w, d, h, wall, roof, trim, dark, lit, rng, yaw=0.0):
    """A tall narrow old house: dark walls, steep roof, two or three rows of windows (some lit), a door."""
    B.box((x, y, h / 2), (w, d, h), wall, yaw)
    B.cone((x, y, h), max(w, d) * 0.74, 0.0, max(w, d) * 0.7, roof, 4, math.radians(yaw + 45))
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    rows = int(h // 4.5)
    for r in range(rows):
        for k in (-1, 1):
            ox, oy = k * w * 0.24, d / 2 + 0.06
            m = lit if rng.random() < 0.28 else dark
            B.box((x + ox * c - oy * s, y + ox * s + oy * c, 3.2 + r * 4.4), (1.5, 0.12, 2.0), m, yaw)
            ox, oy = k * w * 0.24, d / 2 + 0.12
            B.box((x + ox * c - oy * s, y + ox * s + oy * c, 2.1 + r * 4.4), (1.9, 0.25, 0.22), trim, yaw)
    ox, oy = 0.0, d / 2 + 0.07
    B.box((x + ox * c - oy * s, y + ox * s + oy * c, 1.5), (1.7, 0.12, 3.0), trim, yaw)


def build(rng, lk):
    night = lk.get("name") in ("night", "night_out") or lk.get("night")
    cob = _noise_mat("bs_cobble", "#4b4652", "#5d5866", scale=16.0, rough=0.9, bump=0.35)
    plane("bs_ground", -400, -400, 400, 400, 0.0, cob)
    walls = [mat("bs_w%d" % i, c, 0.85) for i, c in enumerate(("#4a3f52", "#3d4a52", "#55433a", "#3f3f4f",
                                                                "#4f4a3a"))]
    roofs = [mat("bs_r%d" % i, c, 0.7) for i, c in enumerate(("#231c26", "#2a1f1a", "#1d2329"))]
    trim, dark = mat("bs_trim", "#2a2530", 0.8), mat("bs_dark", "#121018", 0.3, spec=0.6)
    lit = emit_mat("bs_lit", "#ffc46b", 4.0 if night else 0.6)
    iron = mat("bs_iron", "#1b1b1f", 0.5)
    glow = emit_mat("bs_glow", "#ffd48a", 7.0)
    stone = _noise_mat("bs_stone", "#6b6573", "#7d7785", scale=10.0, rough=0.9, bump=0.2)
    bark = mat("bs_bark", "#231a15", 0.9)

    H = Batch("bs_houses")
    for i in range(14):                                       # a ring of houses round the square (not in the lane)
        a = math.radians(-160 + i * 25.0)
        R = 34.0 + rng.uniform(-2, 3)
        x, y = R * math.cos(a), -6.0 + R * math.sin(a) * 0.9
        if y > 6.0 and abs(x) < 26.0:
            continue
        if abs(x) < 10.0:
            continue                                          # behind the tower spot
        yaw = math.degrees(math.atan2(-y - 6.0, -x)) - 90.0
        _house(H, x, y, rng.uniform(7, 9.5), rng.uniform(7, 9), rng.uniform(12, 20), walls[i % 5], roofs[i % 3],
               trim, dark, lit, rng, yaw)
    for (x, y) in ((-22, -60), (22, -62), (-40, -70), (40, -74), (0, -80)):
        _house(H, x + rng.uniform(-3, 3), y, 9, 8, rng.uniform(16, 24), walls[int(abs(x)) % 5], roofs[1], trim, dark,
               lit, rng, 0.0)
    H.build()

    P = Batch("bs_dressing")
    lamps = ((-14.0, -6.0), (14.0, -6.0), (-16.0, 8.0), (16.0, 8.0))
    for (x, y) in lamps:                                      # iron lamp posts
        P.cone((x, y, 0), 0.5, 0.3, 0.8, iron, 8)
        P.box((x, y, 3.6), (0.28, 0.28, 6.4), iron)
        P.box((x, y, 7.1), (0.9, 0.9, 1.1), glow)
        P.cone((x, y, 7.6), 0.8, 0.0, 0.8, iron, 4, math.radians(45))
    P.cone((-21.0, -14.0, 0), 4.2, 4.2, 1.2, stone, 16)       # dry fountain
    P.cone((-21.0, -14.0, 1.2), 3.6, 3.6, 0.3, mat("bs_water", "#1d2733", 0.1, spec=0.8), 16)
    P.cone((-21.0, -14.0, 1.2), 0.8, 0.6, 3.0, stone, 10)
    P.cone((-21.0, -14.0, 4.2), 1.8, 0.4, 0.6, stone, 12)
    P.box((22.0, -14.0, 4.5), (1.2, 1.2, 9.0), bark)          # bare tree
    for k, (dx, dz, rot) in enumerate(((1.6, 7.5, -35), (-1.5, 8.2, 30), (1.0, 9.6, -15), (-0.8, 6.0, 50))):
        P.box((22.0 + dx, -14.0, dz), (0.45, 0.45, 4.0), bark, rot)
    P.build()
    try:
        import bpy
        for (x, y) in lamps:
            L = bpy.data.lights.new("bs_lamp", "POINT")
            L.energy = 700.0 if night else 0.0
            L.color = (1.0, 0.82, 0.55)
            L.shadow_soft_size = 1.5
            ob = bpy.data.objects.new("bs_lamp", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = (x, y, 6.5)
        if night:                                             # cold moonlit front fill so faces read
            for (x, y, z, e) in ((-7.0, 12.0, 7.0, 1300.0), (7.0, 12.0, 7.0, 1300.0), (0.0, 4.0, 9.0, 600.0),
                                 (0.0, -18.0, 30.0, 2500.0)):
                L = bpy.data.lights.new("bs_fill", "POINT")
                L.energy = e
                L.color = (0.72, 0.78, 1.0)
                L.shadow_soft_size = 6.0
                L.use_shadow = False
                ob = bpy.data.objects.new("bs_fill", L)
                bpy.context.scene.collection.objects.link(ob)
                ob.location = (x, y, z)
    except Exception:
        pass
