"""saltcrest: the harbor of Saltcrest, a pirate-age island town (saved set; metadata in saltcrest.json).

The actors stand on a wide wooden dock (plank floor at z 0). Behind them (-y) the dock ends at y -14 in a row of
posts and rope bollards, and the open sea runs to the horizon: a red-and-white lighthouse on a rock (screen-left),
small sailboats, green islands far away. A narrow pier runs out to sea on screen-right with a moored rowboat.
Colourful harbor houses (yellow, coral, teal, white, red and blue roofs) climb a hill on both sides, a notice board
with WANTED posters stands at the dock edge, festival bunting hangs over the dock, crates, barrels and nets.
The sea surface is at z -1.4: a person in the water stands past the dock edge (y < -15) and "sink"s 2-3 studs.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane

SEA_Z = -1.4
EDGE_Y = -14.0


def _house(B, x, y, w, d, h, wall, roof, trim, win, door, yaw=0.0):
    """A harbor house: coloured walls on a stone base, white trim, a pointed roof (4-sided cone), windows, door."""
    B.box((x, y, 0.5), (w + 0.6, d + 0.6, 1.0), trim)
    B.box((x, y, h / 2 + 0.6), (w, d, h), wall, yaw)
    B.cone((x, y, h + 0.6), max(w, d) * 0.78, 0.0, max(w, d) * 0.45, roof, 4, math.radians(yaw + 45))
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    for side in (-1, 1):                                                      # windows front and back
        for k in (-1, 1):
            ox, oy = k * w * 0.25, side * (d / 2 + 0.05)
            B.box((x + ox * c - oy * s, y + ox * s + oy * c, h * 0.62), (1.6, 0.12, 1.8), win, yaw)
            ox, oy = k * w * 0.25, side * (d / 2 + 0.1)
            B.box((x + ox * c - oy * s, y + ox * s + oy * c, h * 0.62 - 1.05), (2.0, 0.3, 0.25), trim, yaw)
    ox, oy = 0.0, d / 2 + 0.06
    B.box((x + ox * c - oy * s, y + ox * s + oy * c, 2.2), (1.8, 0.12, 3.2), door, yaw)


def _barrel(B, x, y, wood, band):
    B.cone((x, y, 0), 0.9, 1.0, 1.1, wood, 12)
    B.cone((x, y, 1.1), 1.0, 0.9, 1.1, wood, 12)
    for z in (0.35, 1.85):
        B.cone((x, y, z), 0.98, 0.98, 0.15, band, 12)


def _crate(B, x, y, z, s, wood, dark):
    B.box((x, y, z + s / 2), (s, s, s), wood)
    B.box((x, y, z + s / 2), (s + 0.04, s * 0.18, s + 0.04), dark)
    B.box((x, y, z + s / 2), (s * 0.18, s + 0.04, s + 0.04), dark)


def _sailboat(B, x, y, s, hull, sailm, wood):
    B.box((x, y, SEA_Z + 0.4 * s), (2.4 * s, 7.0 * s, 1.4 * s), hull)
    B.box((x, y + 3.6 * s, SEA_Z + 0.5 * s), (1.4 * s, 1.6 * s, 1.2 * s), hull, 0)
    B.box((x, y, SEA_Z + 5.0 * s), (0.25 * s, 0.25 * s, 8.0 * s), wood)
    B.box((x + 0.1, y - 0.6 * s, SEA_Z + 5.0 * s), (0.12, 3.6 * s, 6.0 * s), sailm)


def build(rng, lk):
    sea = _noise_mat("sc_sea", "#1d6fa8", "#2a8cc7", scale=9.0, rough=0.12, bump=0.25)
    plane("sc_sea", -3000, -3000, 3000, 3000, SEA_Z, sea)
    planks = _noise_mat("sc_planks", "#9a6b43", "#b07d50", scale=14.0, rough=0.8, bump=0.1)
    gap = mat("sc_gap", "#4a3220", 0.9)
    post = mat("sc_post", "#5b3a24", 0.85)
    stone = _noise_mat("sc_stone", "#a8a29e", "#c7c2bb", scale=20.0, rough=0.85, bump=0.15)
    grass = _noise_mat("sc_grass", "#4f9a3f", "#6bb553", scale=30.0, rough=0.9, bump=0.1)
    sand = _noise_mat("sc_sand", "#e7d3a1", "#f2e3bb", scale=25.0, rough=0.95)
    rope = mat("sc_rope", "#c9a66b", 0.9)
    iron = mat("sc_iron", "#2b2b2b", 0.5)
    trim = mat("sc_trim", "#f5f1e8", 0.7)
    walls = [mat("sc_w_yellow", "#f6c945", 0.75), mat("sc_w_coral", "#f08a6c", 0.75),
             mat("sc_w_teal", "#4fb8b0", 0.75), mat("sc_w_white", "#f2efe8", 0.75),
             mat("sc_w_sky", "#7cc4f0", 0.75), mat("sc_w_pink", "#f4a6c1", 0.75)]
    roofs = [mat("sc_r_red", "#c0392b", 0.6), mat("sc_r_blue", "#2e5aa8", 0.6), mat("sc_r_brown", "#8a4b2a", 0.6)]
    win = mat("sc_win", "#2b4a6b", 0.2, spec=0.8)
    door = mat("sc_door", "#6b3e22", 0.7)
    flags = [mat("sc_f%d" % i, c, 0.7) for i, c in enumerate(("#ef4444", "#facc15", "#3b82f6", "#22c55e", "#f97316"))]
    paper = mat("sc_paper", "#efe3c2", 0.9)
    white, redm = mat("sc_lh_white", "#f5f5f0", 0.6), mat("sc_lh_red", "#c62828", 0.6)
    lamp = emit_mat("sc_lamp", "#fff1b8", 3.0)
    rock = _noise_mat("sc_rock", "#7d7468", "#958b7d", scale=8.0, rough=0.9, bump=0.3)
    isle = mat("sc_isle", "#4d8a4a", 0.9)
    far = mat("sc_far", "#7fa9c2", 0.9)

    # the dock: planks with dark gaps, edge beam, posts down into the water
    D = Batch("sc_dock")
    D.box((0, 0, -0.3), (48.0, 2 * 14.0, 0.6), planks)
    for i in range(-11, 12):
        D.box((i * 2.1, 0, 0.005), (0.08, 28.0, 0.02), gap)
    D.box((0, EDGE_Y + 0.3, 0.15), (48.0, 0.6, 0.5), post)
    for i in range(-11, 12, 2):
        x = i * 2.1
        D.box((x, EDGE_Y - 0.2, -1.0), (0.8, 0.8, 3.4), post)
        D.cone((x, EDGE_Y - 0.2, 0.7), 0.42, 0.42, 0.3, rope, 10)
    for x in (-16.0, -6.0, 6.0):                                              # iron bollards with rope
        D.cone((x, EDGE_Y + 1.0, 0), 0.5, 0.42, 1.2, iron, 12)
        D.cone((x, EDGE_Y + 1.0, 1.2), 0.62, 0.62, 0.25, iron, 12)
    # the pier on screen-right, out to sea, with a rowboat
    D.box((19.0, EDGE_Y - 14.0, -0.3), (5.0, 28.0, 0.6), planks)
    for j in range(8):
        for sx in (-1, 1):
            D.box((19.0 + sx * 2.3, EDGE_Y - 2.0 - j * 3.6, -1.0), (0.6, 0.6, 3.0), post)
            D.box((19.0 + sx * 2.3, EDGE_Y - 2.0 - j * 3.6, 0.9), (0.18, 0.18, 1.8), post)
    D.box((26.0, EDGE_Y - 12.0, SEA_Z + 0.5), (3.0, 7.0, 1.2), mat("sc_boat", "#2e5aa8", 0.6))
    D.box((26.0, EDGE_Y - 12.0, SEA_Z + 1.0), (2.4, 6.4, 0.3), planks)
    D.build()

    # the quay: stone on both sides and behind the camera, grassy hills climbing behind the houses
    Q = Batch("sc_quay")
    for sx in (-1, 1):
        Q.box((sx * 60.0, 30.0, -0.8), (72.0, 88.0, 1.6), stone)
        Q.box((sx * 60.0, EDGE_Y - 0.6, -0.7), (72.0, 1.2, 1.6), stone)
    Q.box((0, 40.0, -0.8), (48.0, 52.0, 1.6), stone)
    for (x, y, r, h) in ((-70, 10, 40, 18), (75, 5, 42, 20), (-95, 60, 60, 30), (100, 60, 60, 32), (0, 120, 70, 34)):
        Q.cone((x, y, 0), r, r * 0.4, h, grass, 14, 0.3)
    Q.build()

    # houses climbing both sides of the harbor (kept out of the camera lane)
    H = Batch("sc_houses")
    spots = [(32, -6, 0), (34, 6, 0), (46, -2, 6), (44, 14, 8), (58, 6, 12), (36, 22, 0), (56, -10, 4),
             (70, 0, 16), (68, 18, 18)]
    for sx in (-1, 1):
        for i, (x, y, lift) in enumerate(spots):
            xx = sx * x + rng.uniform(-1.5, 1.5)
            if not S._lane_ok(xx, y, 16.0, 22.0):
                continue
            w, d, h = rng.uniform(7, 9.5), rng.uniform(7, 9), rng.uniform(7, 11)
            if lift:
                H.box((xx, y, lift / 2), (w + 1.5, d + 1.5, lift), stone)
            _house(H, xx, y, w, d, h + lift, walls[(i + (sx > 0) * 3) % len(walls)], roofs[(i + sx) % 3], trim,
                   win, door, yaw=0.0)
    # the town on the hill: the left shore of the bay curves out behind the dock
    for (x0, y0, x1, y1, z) in ((-200, -110, -26, 14, 0.0),):
        H.box(((x0 + x1) / 2, (y0 + y1) / 2, z - 0.8), (x1 - x0, y1 - y0, 1.6), stone)
    for r in range(5):                                                        # terraces stepping up the hill
        lift = r * 4.5
        xr = -34.0 - r * 12.0
        H.box((xr - 60.0, -50.0, lift / 2), (120.0 + 0.1, 120.0, max(lift, 0.1)), grass)
        for j in range(6):
            y = -24.0 - j * 13.0 + rng.uniform(-2, 2) + r * 3.0
            if y > -16 and r == 0:
                continue
            w, d, h = rng.uniform(7, 9.5), rng.uniform(7, 9), rng.uniform(7, 10)
            _house(H, xr + rng.uniform(-2, 2), y, w, d, h + lift, walls[(r * 2 + j) % len(walls)],
                   roofs[(r + j) % 3], trim, win, door, yaw=90.0)
    H.build()

    # dock dressing: barrels, crates, nets, lamp posts, the notice board with WANTED posters
    P = Batch("sc_dressing")
    for (x, y) in ((-20.5, -9.0), (-19.0, -11.5), (-21.5, -11.8), (21.5, 4.0), (20.0, 6.0)):
        _barrel(P, x, y, door, iron)
    for (x, y, z, s) in ((-21.0, -2.0, 0, 2.2), (-21.0, -2.0, 2.2, 1.6), (21.0, -6.0, 0, 2.0), (18.8, -6.5, 0, 1.6)):
        _crate(P, x, y, z, s, planks, post)
    for x in (-23.0, 23.0):                                                   # lamp posts
        P.box((x, -12.0, 3.0), (0.4, 0.4, 6.0), iron)
        P.box((x, -12.0, 6.4), (1.0, 1.0, 1.0), lamp)
        P.box((x, -12.0, 7.0), (1.3, 1.3, 0.25), iron)
    BX, BY = -12.0, -12.6                                                     # notice board, faces +y
    for sx in (-1, 1):
        P.box((BX + sx * 3.2, BY, 2.6), (0.4, 0.4, 5.2), post)
    P.box((BX, BY, 3.6), (7.0, 0.3, 3.6), door)
    P.box((BX, BY, 5.6), (7.6, 0.8, 0.4), post)
    for k, px in enumerate((-2.2, 0.0, 2.2)):
        P.box((BX + px, BY + 0.2, 3.5), (1.9, 0.06, 2.8), paper)
        P.box((BX + px, BY + 0.24, 3.3), (1.3, 0.04, 1.2), mat("sc_face%d" % k, ("#5b3a29", "#1f2937", "#7c2d12")[k], 0.8))
    P.build()
    for px in (-2.2, 0.0, 2.2):
        K.text("WANTED", (BX + px, BY + 0.27, 4.5), 0.42, "#3b1d0e")
        K.text("$$$", (BX + px, BY + 0.27, 2.45), 0.36, "#3b1d0e")

    # festival bunting across the dock
    F = Batch("sc_bunting")
    for (y, z0) in ((-9.0, 14.0),):
        for sx in (-1, 1):
            F.box((sx * 24.0, y, z0 / 2), (0.5, 0.5, z0 + 0.8), post)
        n = 16
        for i in range(n):
            x = -24.0 + 48.0 * (i + 0.5) / n
            z = z0 - 1.6 * (1 - (x / 24.0) ** 2)
            F.box((x, y, z), (1.4, 0.08, 0.08), rope)
            F.cone((x, y, z - 0.05), 0.55, 0.0, -1.1, flags[i % len(flags)], 3, 0.0)
    F.build()

    # out at sea: lighthouse on a rock, sailboats, islands
    S2 = Batch("sc_sea_far")
    LX, LY = 44.0, -70.0
    S2.cone((LX, LY, SEA_Z - 1), 14.0, 7.0, 8.0, rock, 10, 0.4)
    for i in range(6):
        S2.cone((LX, LY, 6.6 + i * 3.2), 3.6 - i * 0.25, 3.35 - i * 0.25, 3.2, white if i % 2 == 0 else redm, 16)
    S2.cone((LX, LY, 25.8), 2.6, 2.6, 3.0, lamp, 16)
    S2.cone((LX, LY, 28.8), 3.2, 0.0, 3.0, redm, 16)
    for (x, y, s, c) in ((30, -110, 1.6, "#f8fafc"), (-10, -160, 1.4, "#fde68a"), (70, -190, 1.2, "#f8fafc"),
                         (-80, -140, 1.3, "#fecaca")):
        _sailboat(S2, x, y, s, door, mat("sc_sail_%d" % int(x), c, 0.8), post)
    for (x, y, r, h, m) in ((-160, -420, 90, 40, isle), (60, -520, 120, 55, isle), (260, -380, 70, 30, isle),
                            (-420, -900, 260, 110, far), (420, -1000, 300, 130, far)):
        S2.cone((x, y, SEA_Z), r, r * 0.3, h, m, 12, 0.2)
        if m is isle:
            S2.cone((x, y, SEA_Z - 0.2), r * 1.08, r * 1.0, 0.6, sand, 12, 0.2)
    S2.build()
