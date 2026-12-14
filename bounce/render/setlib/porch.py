"""porch: Grandpa's front porch at midnight, looking out over the town (saved set; metadata in porch.json).

Night by default. The actors stand on a wooden porch deck (z 0, x -12..10, y -7..9). The house is on screen-left:
its wall runs along y at x -12.4 (facing +x) with the front door at y 1.5 and two DARK windows (y -3.5 and 6.5);
a porch light fixture on the wall at (-12.2, 4.2, 6.2) (put a "porch_glow" prop at (-11.7, 4.2, 6.0) to light or
flicker it). A low railing runs along the front edge (y -7.4) with the steps down at x 0..4. Below the porch the
lawn slopes to a picket fence and the dark town: rooftops with a few lit windows and, far away, the place to put
the clock tower prop (e.g. pos [26, -150, -14], scale 1.3) so it stands over the town. Two rocking chairs.
Built for "the 301st bell" (2026-12).
"""
import math

import proplib
import sets as S
from sets import Batch, mat, emit_mat, plane, _noise_mat

WALL_X = -12.4


def _lib(name, x, y, z=0.0, yaw=0.0, scale=1.0):
    r = proplib.build(name)
    r.location = (x, y, z)
    r.rotation_euler = (0, 0, math.radians(yaw))
    r.scale = (scale, scale, scale)
    return r


def _town_house(B, x, y, z, w, d, h, wall, roof, dark, lit, rng):
    B.box((x, y, z + h / 2), (w, d, h), wall)
    B.cone((x, y, z + h), max(w, d) * 0.74, 0.0, max(w, d) * 0.55, roof, 4, math.radians(45))
    for k in (-1, 1):
        for r in range(int(h // 4.5)):
            B.box((x + k * w * 0.25, y + d / 2 + 0.06, z + 2.8 + r * 4.2), (1.5, 0.12, 1.8),
                  lit if rng.random() < 0.3 else dark)


def build(rng, lk):
    night = lk.get("name") in ("night", "night_out") or lk.get("night")
    planks = _noise_mat("po_planks", "#6e5640", "#7d644b", scale=12.0, rough=0.8, bump=0.1)
    gap = mat("po_gap", "#2e2318", 0.9)
    siding = _noise_mat("po_siding", "#5d6b78", "#66737f", scale=30.0, rough=0.85)
    trim = mat("po_trim", "#d9d4c7", 0.7)
    dark = mat("po_dark", "#0c0e14", 0.25, spec=0.7)
    lit = emit_mat("po_lit", "#ffc46b", 3.5 if night else 0.6)
    door = mat("po_door", "#3a2418", 0.7)
    grass = _noise_mat("po_grass", "#26402a", "#2f4d33", scale=25.0, rough=0.95)
    road = _noise_mat("po_road", "#24242a", "#2c2c33", scale=20.0, rough=0.9)
    walls = [mat("po_tw%d" % i, c, 0.85) for i, c in enumerate(("#4a3f52", "#3d4a52", "#55433a", "#3f3f4f"))]
    roof = mat("po_roof", "#1d1b22", 0.7)
    pine = mat("po_pine", "#14281f", 0.9)
    moon = emit_mat("po_moon", "#e8ecff", 3.0)

    # the yard and the hill down to town
    plane("po_ground", -500, -500, 500, 500, -2.0, grass)
    D = Batch("po_deck")
    D.box((-1.0, 1.0, -1.0), (22.8, 16.8, 2.0), planks)                    # deck slab (top at z 0)
    for i in range(-5, 6):
        D.box((i * 2.0 - 1.0, 1.0, 0.005), (0.07, 16.8, 0.02), gap)
    D.box((-1.0, -7.45, -1.0), (22.8, 0.3, 2.0), trim)                     # skirt
    for i in range(3):                                                     # steps down at x 0..4
        D.box((2.0, -8.3 - i * 1.0, -0.7 - i * 0.65), (4.0, 1.0, 0.3), planks)
    for x in list(range(-12, 0)) + list(range(5, 10)):                     # railing balusters
        D.box((x + 0.5, -7.1, 0.75), (0.18, 0.18, 1.5), trim)
    D.box((-6.2, -7.1, 1.55), (12.4, 0.35, 0.22), trim)
    D.box((7.4, -7.1, 1.55), (5.2, 0.35, 0.22), trim)
    for x in (0.0, 4.0, 9.8):
        D.box((x, -7.1, 0.9), (0.4, 0.4, 1.8), trim)
    D.build()

    # the house on screen-left: wall facing +x with the door, two dark windows, the porch light fixture
    Hs = Batch("po_house")
    Hs.box((WALL_X - 9.0, 1.0, 7.0), (18.0, 26.0, 18.0), siding)
    Hs.cone((WALL_X - 9.0, 1.0, 16.0), 15.0, 0.0, 9.0, roof, 4, math.radians(45))
    Hs.box((WALL_X + 0.08, 1.5, 2.6), (0.14, 3.0, 5.2), door)
    Hs.box((WALL_X + 0.1, 1.5, 2.6), (0.12, 3.6, 5.8), trim)
    Hs.box((WALL_X + 0.15, 1.5, 2.6), (0.1, 2.8, 5.0), door)
    Hs.box((WALL_X + 0.2, 2.6, 2.6), (0.2, 0.25, 0.25), mat("po_knob", "#c9a227", 0.3))
    for y in (-3.5, 6.5):
        Hs.box((WALL_X + 0.1, y, 4.2), (0.12, 3.6, 4.0), trim)
        Hs.box((WALL_X + 0.16, y, 4.2), (0.1, 3.0, 3.4), dark)
        Hs.box((WALL_X + 0.2, y, 4.2), (0.1, 0.18, 3.4), trim)
    Hs.box((WALL_X + 0.25, 4.2, 6.2), (0.3, 0.6, 0.9), mat("po_fixture", "#1b1b1f", 0.5))
    Hs.box((WALL_X - 0.5, 1.0, 9.0), (1.2, 26.0, 0.6), trim)               # eave
    Hs.build()
    _lib("rocking_chair", -9.0, -4.5, 0.0, 120.0)
    _lib("rocking_chair", 8.0, 6.0, 0.0, -150.0)

    # down the hill: picket fence, a street, the town's dark rooftops, pines, the moon
    T = Batch("po_town")
    for k in range(-30, 31):
        T.box((k * 1.6, -24.0, -1.0), (0.3, 0.3, 2.0), trim)
    T.box((0, -24.0, -0.6), (98.0, 0.2, 0.25), trim)
    T.box((0, -32.0, -2.4), (400.0, 8.0, 0.8), road)
    for i in range(26):
        x = -90.0 + i * 7.2 + rng.uniform(-1.5, 1.5)
        y = -48.0 - (i % 3) * 14.0 + rng.uniform(-3, 3)
        z = -6.0 - (i % 3) * 3.0
        _town_house(T, x, y, z, rng.uniform(6, 8), rng.uniform(6, 8), rng.uniform(8, 16), walls[i % 4], roof,
                    dark, lit, rng)
    for i in range(18):
        x = rng.choice((-1, 1)) * rng.uniform(16, 90)
        y = rng.uniform(-110, -30)
        T.cone((x, y, -8.0), 3.5, 0.0, rng.uniform(10, 16), pine, 7)
    T.box((-140.0, -600.0, 150.0), (36.0, 1.0, 36.0), moon)
    T.build()
    try:
        import bpy
        if night:
            for (x, y, z, e) in ((-6.0, 12.0, 7.0, 1300.0), (8.0, 12.0, 7.0, 1300.0), (0.0, 4.0, 9.0, 600.0),
                                 (-9.0, 1.0, 6.0, 300.0)):
                L = bpy.data.lights.new("po_fill", "POINT")
                L.energy = e
                L.color = (0.72, 0.78, 1.0) if e > 400 else (1.0, 0.8, 0.5)
                L.shadow_soft_size = 6.0
                L.use_shadow = False
                ob = bpy.data.objects.new("po_fill", L)
                bpy.context.scene.collection.objects.link(ob)
                ob.location = (x, y, z)
    except Exception:
        pass
