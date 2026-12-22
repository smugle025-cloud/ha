"""hollow_room: a one-room timber cottage at night (film look). Open toward the camera (+y). Bed on the left with a
patchwork quilt (head at the back wall), window in the back wall looking down over hollow_village, doorway right of it
(use the "room_door" prop at [5.4, -7.9, 0]), lantern hook in the window (film_lantern at [0.8, -6.9, 7.9]).
Looks: film_room; film_finch (Mr. Finch's house: brown quilt, armchair); film_finch_dawn (morning, bed empty)."""
import math
import random

from mathutils import noise

import filmkit as K
import sets as S
from setlib import hollow_village as HV

W, BACK, FRONT, H = 11.0, -8.0, 9.0, 9.6
WX, WZ, WW, WH = 0.8, 5.3, 4.8, 4.6          # window centre and size
DX, DW, DH = 7.35, 4.0, 7.3                  # doorway


def build(rng, lk):
    m = K.mats()
    finch, empty = lk.get("room") == "finch", lk.get("empty")
    r = random.Random(5)
    B = K.FB("room", 2)
    fl = K.film_mat("rm_floor", "planks", 5.0, bright=1.55, bump=0.8, rough=0.55, spec=0.4)
    wd = K.film_mat("rm_wall", "planks", 5.0, "#ffe9d0", 0.5, 1.9, bump=0.8, rough=0.8)
    bm = K.film_mat("rm_beam", "planks", 5.0, "#a07c5e", 0.8, 1.5, bump=0.7, rough=0.8)
    n = 17
    for i in range(n):                                                   # floor boards
        y = BACK + (FRONT - BACK) * (i + 0.5) / n
        c = r.uniform(-5, 5)
        for a, b in ((-W, c), (c, W)):
            B.box(((a + b) / 2, y, -0.15 + r.uniform(-.015, .015)), (b - a - 0.03, (FRONT - BACK) / n - 0.035, 0.3), fl, ch=0.03)
    B.box((0, 0, -0.6), (2 * W + 1, 19, 0.5), m["dark"], ch=0)

    def wall(x0, x1, z0, z1):                                            # upright boards, back wall
        k = max(1, round((x1 - x0) / 0.95))
        for i in range(k):
            w = (x1 - x0) / k
            B.box((x0 + w * (i + 0.5), BACK - 0.15 + r.uniform(-.02, .02), (z0 + z1) / 2), (w - 0.02, 0.3, z1 - z0), wd, ch=0.035)
        B.box(((x0 + x1) / 2, BACK - 0.55, (z0 + z1) / 2), (x1 - x0, 0.5, z1 - z0), m["plaster"], grain="z", ch=0)
    wx0, wx1, wz0, wz1 = WX - WW / 2, WX + WW / 2, WZ - WH / 2, WZ + WH / 2
    dx0, dx1 = DX - DW / 2, DX + DW / 2
    wall(-W, wx0, 0, H + 5)
    wall(wx0, wx1, 0, wz0)
    wall(wx0, wx1, wz1, H + 5)
    wall(wx1, dx0, 0, H + 5)
    wall(dx0, dx1, DH, H + 5)
    wall(dx1, W, 0, H + 5)
    for x in (wx0 - 0.15, wx1 + 0.15, dx0 - 0.15, dx1 + 0.15):           # window and door frames
        dr = x > wx1 + 0.3
        B.box((x, BACK - 0.1, DH / 2 if dr else WZ), (0.42, 0.95, DH if dr else WH + 0.7), bm, jit=0.02)
    B.box((WX, BACK - 0.1, wz1 + 0.18), (WW + 1.1, 0.95, 0.42), bm, jit=0.02)
    B.box((WX, BACK + 0.12, wz0 - 0.15), (WW + 1.4, 1.5, 0.32), bm, jit=0.02)
    B.box((DX, BACK - 0.1, DH + 0.18), (DW + 1.1, 0.95, 0.42), bm, jit=0.02)
    B.box((WX, BACK - 0.15, WZ), (0.16, 0.2, WH), bm, ch=0.03)           # mullions
    B.box((WX, BACK - 0.15, WZ + 0.35), (WW, 0.2, 0.14), bm, ch=0.03)
    for s in (-1, 1):                                                    # side walls: planks below, plaster above
        for i in range(17):
            B.box((s * (W + 0.1), BACK + 0.5 + i, 2.1), (0.3, 0.97, 4.2), wd, ch=0.03)
        B.box((s * (W + 0.35), 0.5, 7.0), (0.5, 17.5, 14.0), m["plaster"], grain="z", ch=0)
        B.box((s * (W - 0.05), 0.5, 4.3), (0.5, 17.5, 0.35), bm, jit=0.03)
        for y in (BACK + 0.3, -2.6, 3.0, 8.6):
            B.box((s * (W - 0.1), y, 5), (0.7, 0.7, 10), bm, jit=0.05)
            B.box((s * (W - 1.3), y, H - 1.2), (3.6, 0.4, 0.4), bm, (0, s * 45, 0), jit=0.03)
    for y in (BACK + 0.45, -2.6, 3.0, 8.6):                              # tie beams, then the pitched roof
        B.box((0, y, H), (2 * W + 0.6, 0.75, 0.8), bm, jit=0.06)
        for s in (-1, 1):
            B.box((s * W / 2, y, H + 2.65), (12.6, 0.5, 0.6), bm, (0, s * 25, 0), jit=0.04)
    for s in (-1, 1):
        for i in range(12):
            t = (i + 0.5) / 12
            B.box((s * W * t, 0.5, H + 5.45 - 5.1 * t), (1.02, 18, 0.2), wd, (0, s * 25, 0), ch=0.03)

    if lk.get("front"):
        K.lamp((-2.2, BACK - 4.2, 6.2), 420.0, "#a9c0ee", 0.9)            # moonlight on the face at the window
    if lk.get("front"):                                                  # closed room (seen from outside, through the window)
        B.box((0, FRONT + 0.6, 7), (2 * W + 1, 0.4, 15), wd, grain="z", ch=0)
        for i in range(24):
            B.box((-W + 0.46 + 0.92 * i, FRONT + 0.3, 7), (0.9, 0.3, 14.5), wd, ch=0.035)
        B.box((0, FRONT + 0.1, 4.3), (2 * W, 0.4, 0.4), bm, jit=0.03)

    # bed: head at the back wall, x -9.9 .. -4.5
    bx, bw, by0, by1 = -7.2, 5.2, BACK + 0.35, 1.9
    for x in (bx - bw / 2, bx + bw / 2):
        for y, h in ((by0 + 0.2, 5.4), (by1, 3.6)):
            B.box((x, y, h / 2), (0.55, 0.55, h), bm, jit=0.03)
            B.tube([(x, y, h), (x, y, h + 0.12), (x, y, h + 0.34), (x, y, h + 0.6), (x, y, h + 0.72)], [0.2, 0.16, 0.33, 0.24, 0.04], bm, 10)
        B.box((x, (by0 + by1) / 2, 1.55), (0.3, by1 - by0, 0.75), bm, jit=0.02)
    for i in range(6):
        B.box((bx - bw / 2 + 0.45 + (bw - 0.9) * i / 5, by0 + 0.2, 3.6), (0.72, 0.18, 2.5), wd, ch=0.03)
    B.box((bx, by0 + 0.2, 4.95), (bw, 0.4, 0.45), bm, jit=0.02)
    B.box((bx, by1, 2.35), (bw, 0.3, 1.9), wd, grain="z", ch=0.05)
    linen = K.film_mat("rm_linen", "cloth", 1.1, "#d9cfbd", 1.0, 1.35, bump=0.35, rough=0.95, spec=0.1, sat=0.3)
    quilt = K.film_mat("rm_quilt", "quilt", 7.0, "#8a6a55" if finch else "#ffffff", 0.75 if finch else 0.0, 0.9 if finch else 1.0, bump=0.6, rough=0.95, spec=0.1)
    B.box((bx, (by0 + by1) / 2, 2.0), (bw - 0.5, by1 - by0 - 0.5, 0.9), linen, ch=0.2)

    def soft(cx, cy, cz, sx, sy, sz, seed):                              # pillow
        def f(u, v):
            a, e = 2 * math.pi * u, math.pi * (v - 0.5)
            q = lambda c, p: math.copysign(abs(c) ** p, c)
            x, y, z = q(math.cos(a), .45) * q(math.cos(e), .5), q(math.sin(a), .45) * q(math.cos(e), .5), q(math.sin(e), .9)
            k = 1 + 0.10 * noise.noise((x * 2 + seed, y * 2, z * 2))
            dent = 0.35 * math.exp(-((x / 0.45) ** 2 + (y / 0.6) ** 2)) if z > 0 else 0
            return (cx + sx * x * k, cy + sy * y * k, cz + sz * (z - dent) * k)
        return f
    B.grid(soft(bx, by0 + 1.45, 2.62, 1.75, 0.95, 0.40, 3), 48, 24, linen, lambda u, v: (u * 6, v * 3))

    # quilt: over a sleeper's body, or thrown back / dragged to the floor when the bed is empty
    def q_full(u, v):
        x, y = (u - 0.5) * (bw + 2.6), by0 + 2.55 + (by1 - 0.25 - by0 - 2.55) * v
        ax = abs(x)
        edge = bw / 2 + 0.24
        top = 2.52 + (1.5 if finch else 1.36) * math.exp(-(x / 2.6) ** 10) * (1 - 0.35 * v) + 0.16 * noise.noise((x * 0.9, y * 0.9, 2)) + 0.05 * noise.noise((x * 3, y * 3, 5))
        if ax > edge:
            d = ax - edge
            return (bx + math.copysign(edge + 0.12 + 0.10 * math.sin(y * 3.1), x), y, max(0.4, 2.3 - d * 1.35 + 0.05 * math.sin(y * 4)))
        return (bx + x, y, top - 0.35 * max(0, ax - edge + 0.5))

    def q_drag(u, v):                                                    # pulled off the bed toward the door
        x = -5.8 + 10.2 * v
        y = -2.2 + (u - 0.5) * (4.6 - 1.8 * v) - 2.3 * v
        z = 0.12 + 2.55 * max(0, 1 - v / 0.22) + (0.32 + 0.3 * noise.noise((x * .8, y * .8, 3))) * abs(math.sin(x * 1.5 + 1.2 * noise.noise((x * .5, y, 0)))) + 0.10 * abs(math.sin(u * 13 + x))
        return (x, y, z)
    B.grid(q_drag if empty else q_full, 70, 60, quilt, lambda u, v: (u * 8, v * 7.5), flip=not empty)
    B.grid(lambda u, v: tuple(a - b for a, b in zip((q_drag if empty else q_full)(u, v), (0, 0, 0.07))), 70, 60, linen, lambda u, v: (u * 8, v * 7), flip=empty)

    # furniture
    def table(x, y, w, d, h):
        B.box((x, y, h), (w, d, 0.22), wd, jit=0.01)
        for sx in (-1, 1):
            for sy in (-1, 1):
                B.box((x + sx * (w / 2 - 0.25), y + sy * (d / 2 - 0.25), h / 2), (0.28, 0.28, h), bm, jit=0.02)
    table(-3.2, BACK + 1.25, 1.9, 1.7, 2.6)
    B.tube([(-3.4, BACK + 1.2, 2.7), (-3.4, BACK + 1.2, 3.3)], 0.16, linen, 10)
    B.tube([(-3.4, BACK + 1.2, 2.71), (-3.4, BACK + 1.2, 2.78)], 0.36, m["brass"], 14)
    for i, (w, c) in enumerate(((1.0, "#5b2b2b"), (0.9, "#2f4640"), (0.95, "#6b5631"))):
        B.box((-2.75, BACK + 1.2, 2.83 + 0.2 * i), (w * 0.75, w, 0.18), S.mat("rm_book%d" % i, c, 0.7, 0, 0.2), (0, 0, 8 * i - 8), ch=0.02)
    B.box((bx, 3.6, 0.95), (4.2, 1.8, 1.7), wd, ch=0.06, jit=0.02)        # chest at the foot of the bed
    B.box((bx, 3.6, 1.95), (4.4, 2.0, 0.4), bm, ch=0.12)
    for x in (-1.3, 1.3):
        B.box((bx + x, 3.6, 1.2), (0.22, 1.9, 2.0), m["iron"], ch=0.02)
    for z in (6.6, 8.2):                                                 # shelf with jars, right wall
        B.box((W - 0.9, 0.2, z - 1.4), (1.3, 4.6, 0.18), wd, jit=0.01)
        for j in range(6):
            q = r.uniform(0.22, 0.36)
            y = -1.8 + 0.78 * j
            B.tube([(W - 0.9, y, z - 1.3), (W - 0.9, y, z - 1.25), (W - 0.9, y, z - 0.75), (W - 0.9, y, z - 0.6), (W - 0.9, y, z - 0.45)],
                   [q * .9, q, q, q * .55, q * .6], r.choice([m["plaster2"], m["brass"], m["stone"], m["bark"]]), 12)
    for j in range(5):                                                   # herbs drying on the beam
        x = -2.6 + r.uniform(-.2, .2) + 1.05 * j if j < 2 else 3.2 + 0.9 * (j - 2)
        for q in range(9):
            B.tube([(x, -2.6, H - 0.4), (x + r.uniform(-.12, .12), -2.6 + r.uniform(-.12, .12), H - 1.0), (x + r.uniform(-.3, .3), -2.6 + r.uniform(-.3, .3), H - 1.9)],
                   [0.03, 0.05, 0.02], S.mat("rm_herb", "#4d5a34", 0.95, 0, 0.1) if (j, q) == (0, 0) else B._herb, 4) if hasattr(B, "_herb") else setattr(B, "_herb", S.mat("rm_herb", "#4d5a34", 0.95, 0, 0.1))
    B.tube([(1.9 * math.cos(a) * q + 1.2, 1.5 * math.sin(a) * q + 0.2, 0.05) for q, a in ((1, 0), (1, 0.01))], [0.01, 0.01], linen, 4)
    B.grid(lambda u, v: (1.0 + (u - .5) * 8.5, 0.4 + (v - .5) * 5.5, 0.06 + 0.04 * noise.noise((u * 7, v * 5, 1))), 30, 20,
           K.film_mat("rm_rug", "cloth", 2.2, "#6a2f2a" if not finch else "#39424f", 0.95, 1.1, bump=0.8, rough=1.0, spec=0.05), lambda u, v: (u * 8.5, v * 5.5))
    if finch:                                                            # a peg by the door, for the red coat
        for x in (3.9, 4.6):
            B.tube([(x, BACK, 6.3), (x, BACK + 0.5, 6.45)], 0.09, bm, 7)
    # hook for the lantern in the window
    B.tube([(WX, BACK + 1.1, H - 0.3), (WX, BACK + 1.1, 7.95)], 0.045, m["iron"], 6)
    B.box((WX, BACK + 1.1, H - 0.1), (0.3, 2.3, 0.3), bm, jit=0.01)
    B.build()
    f = lk.get("room_fill") or dict(color="#6f93dc", energy=2700.0)       # soft light from the open side of the room
    for x, y, z, k in ((4.5, 8.0, 7.6, 1.0), (-6.0, 8.0, 6.5, 0.55)):
        K.lamp((x, y, z), f["energy"] * k, f["color"], 2.2)
    if not empty:                                                         # so a face on the pillow reads
        K.lamp((-5.4, -3.4, 8.3), 330.0 if finch else 300.0, "#ffab66" if finch else "#86a6ea", 1.0)
    HV.build(rng, lk, z0=-17.0, y0=-16.0, near=False, lights=0)
