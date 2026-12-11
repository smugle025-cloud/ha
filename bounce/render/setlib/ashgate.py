"""ashgate: the town plaza of Ashgate (saved set; metadata in ashgate.json).

A stone-tiled plaza around the origin. Behind the actors (-y) stands the great gate of Ashgate (thick dark-red
pillars, two crossbeams, a tiled roof and an ASHGATE board), with white plaster walls with dark tiled caps running
off to both sides. Behind the wall rise a five-roof watch tower (screen-left) and a bell house (screen-right).
White-walled houses with dark wood beams and slate-blue stepped roofs line both sides, stone lanterns stand on the
plaza edges, pink blossom trees, red paper lanterns strung across the gate, green hills far away.
Windows and lanterns glow, so the night look reads as a lit town.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane


def _stepped_roof(B, cx, cy, z, w, d, roof, n=3, over=1.2, step=0.9):
    """A hip-like roof from stacked slabs that shrink toward the top, with an overhanging eave."""
    for i in range(n):
        k = 1 - i / (n + 0.4)
        B.box((cx, cy, z + 0.35 + i * step), ((w + 2 * over) * k, (d + 2 * over) * k, step), roof)
    B.box((cx, cy, z + 0.35 + n * step + 0.2), ((w + 2 * over) * 0.18, (d + 2 * over) * 0.5, 0.4), roof)


def _house(B, cx, cy, w, d, h, wall, beam, roof, glow, rng):
    B.box((cx, cy, 0.4), (w + 0.6, d + 0.6, 0.8), beam)                       # stone footing
    B.box((cx, cy, h / 2 + 0.6), (w, d, h), wall)
    for sx in (-1, 1):                                                       # corner posts
        for sy in (-1, 1):
            B.box((cx + sx * w / 2, cy + sy * d / 2, h / 2 + 0.6), (0.5, 0.5, h + 0.2), beam)
    B.box((cx, cy, h * 0.55), (w + 0.2, d + 0.2, 0.35), beam)                  # mid beam
    B.box((cx, cy, h + 0.55), (w + 0.3, d + 0.3, 0.4), beam)                   # top beam
    nwin = max(1, int(w // 4))
    for i in range(nwin):                                                    # glowing paper windows, front + back
        x = cx - w / 2 + (i + 0.5) * w / nwin
        for side in (-1, 1):
            if rng.random() < 0.8:
                B.box((x, cy + side * (d / 2 + 0.06), h * 0.78), (1.8, 0.1, 1.5), glow)
                B.box((x, cy + side * (d / 2 + 0.1), h * 0.78), (0.12, 0.1, 1.6), beam)
    _stepped_roof(B, cx, cy, h + 0.6, w, d, roof)


def _tower(B, cx, cy, wall, beam, roof, glow, tiers=5):
    w = 9.0
    z = 0.0
    for t in range(tiers):
        h = 5.0 if t == 0 else 3.6
        B.box((cx, cy, z + h / 2), (w, w, h), wall if t % 2 == 0 else beam)
        for side in (-1, 1):
            B.box((cx, cy + side * (w / 2 + 0.06), z + h * 0.6), (w * 0.4, 0.1, h * 0.4), glow)
        z += h
        B.box((cx, cy, z + 0.3), (w + 3.4, w + 3.4, 0.6), roof)               # flared eave
        B.box((cx, cy, z + 0.8), (w + 1.6, w + 1.6, 0.5), roof)
        z += 1.0
        w *= 0.84
    B.cone((cx, cy, z), w * 0.5, 0.0, 4.5, roof, 8, 0.39)
    B.box((cx, cy, z + 5.0), (0.3, 0.3, 3.0), beam)                           # spire


def _lantern(B, x, y, stone, glow):
    B.box((x, y, 0.3), (1.6, 1.6, 0.6), stone)
    B.box((x, y, 1.6), (0.6, 0.6, 2.2), stone)
    B.box((x, y, 2.9), (1.5, 1.5, 0.4), stone)
    B.box((x, y, 3.6), (1.1, 1.1, 1.0), glow)
    B.box((x, y, 4.35), (1.9, 1.9, 0.4), stone)
    B.box((x, y, 4.75), (0.6, 0.6, 0.4), stone)


def _blossom(B, x, y, s, trunk, pinks, rng):
    B.box((x, y, 2.2 * s), (1.0 * s, 1.0 * s, 4.4 * s), trunk)
    B.box((x + 0.9 * s, y, 4.2 * s), (2.2 * s, 0.6 * s, 0.6 * s), trunk)
    for i in range(9):
        dx, dy, dz = rng.uniform(-2.6, 2.6), rng.uniform(-2.6, 2.6), rng.uniform(4.6, 7.4)
        c = pinks[i % len(pinks)]
        sz = rng.uniform(2.2, 3.4)
        B.box((x + dx * s, y + dy * s, dz * s), (sz * s, sz * s, sz * 0.8 * s), c)


def build(rng, lk):
    grass = S.grass_mat("ag_grass")
    plane("ag_grass", -900, -900, 900, 900, 0.0, grass)
    stone_floor = _noise_mat("ag_tiles", "#b9b3a8", "#cfc8bc", scale=18.0, rough=0.75, bump=0.12)
    grout = mat("ag_grout", "#8f887c", 0.9)
    wall = _noise_mat("ag_plaster", "#f2eee6", "#e6e0d4", scale=12.0, rough=0.8, bump=0.05)
    beam = mat("ag_beam", "#3b2a22", 0.7)
    roof = mat("ag_roof", "#2f3d5c", 0.55)
    red = mat("ag_red", "#9b1c1c", 0.5)
    gold = mat("ag_gold", "#e0b43a", 0.3)
    stone = mat("ag_stone", "#8d8a83", 0.85)
    if lk.get("lights_out"):                                                  # "every light in town went out"
        glow, paper = mat("ag_window_off", "#1c2333", 0.6), mat("ag_paper_off", "#4a1d16", 0.7)
    else:
        glow = emit_mat("ag_window", "#ffd59a", 2.4)
        paper = emit_mat("ag_paper", "#ff6b4a", 2.6)
    trunk = mat("ag_trunk", "#5b3a29", 0.8)
    pinks = [mat("ag_pink1", "#f9a8d4", 0.7), mat("ag_pink2", "#f472b6", 0.7), mat("ag_pink3", "#fbcfe8", 0.7)]
    hill = mat("ag_hill", "#5f8f5a", 0.9)

    # plaza: stone tiles with grout lines, a raised rim
    G = Batch("ag_plaza")
    G.box((0, -6.0, 0.04), (52.0, 44.0, 0.08), stone_floor)
    for i in range(-13, 14):
        G.box((i * 2.0, -6.0, 0.085), (0.08, 44.0, 0.01), grout)
    for j in range(-11, 12):
        G.box((0, -6.0 + j * 2.0, 0.085), (52.0, 0.08, 0.01), grout)
    G.build()

    B = Batch("ag_town")
    # the great gate at y -22
    GY = -22.0
    for x in (-8.0, 8.0):
        B.box((x, GY, 0.6), (3.2, 3.2, 1.2), stone)
        B.box((x, GY, 7.5), (2.0, 2.0, 14.0), red)
    B.box((0, GY, 12.6), (22.0, 1.6, 1.2), red)
    B.box((0, GY, 14.6), (26.0, 2.2, 1.4), beam)
    B.box((0, GY + 1.2, 10.2), (7.0, 0.4, 2.6), beam)                         # name board
    B.box((0, GY + 1.0, 10.2), (7.6, 0.3, 3.2), gold)
    _stepped_roof(B, 0, GY, 15.3, 24.0, 3.0, roof, n=2, over=1.6, step=0.8)
    for x in (-10.0, -6.0, -2.0, 2.0, 6.0, 10.0):                               # paper lanterns under the beam
        B.box((x, GY + 1.2, 11.4), (0.06, 0.06, 1.0), beam)
        B.box((x, GY + 1.2, 10.4), (1.0, 1.0, 1.3), paper)
    # walls either side of the gate, white plaster with a dark cap
    for side in (-1, 1):
        cx = side * (10.0 + 30.0)
        B.box((cx, GY - 1.0, 3.5), (60.0, 2.0, 7.0), wall)
        B.box((cx, GY - 1.0, 7.3), (61.0, 3.2, 0.6), roof)
        B.box((cx, GY - 1.0, 0.4), (60.4, 2.4, 0.8), stone)
    B.build()
    K.text("ASHGATE", (0, GY + 1.45, 10.2), 1.5, "#2a1a10")

    T = Batch("ag_skyline")
    _tower(T, -26.0, -52.0, wall, beam, roof, glow)
    _house(T, 24.0, -44.0, 14.0, 10.0, 7.0, wall, beam, roof, glow, rng)         # bell house
    T.box((24.0, -38.4, 6.0), (2.0, 0.6, 2.6), gold)
    for i in range(14):                                                        # town roofs behind the wall
        x = -70 + i * 10.5 + rng.uniform(-2, 2)
        if abs(x + 26) < 8:
            continue
        _house(T, x, -36.0 - rng.uniform(0, 14), rng.uniform(7, 10), rng.uniform(7, 9), rng.uniform(5, 8),
               wall, beam, roof, glow, rng)
    for (x, y, r, h) in ((-120, -160, 60, 34), (-30, -190, 70, 44), (80, -170, 64, 38), (170, -120, 50, 28),
                         (-190, -90, 50, 26)):
        T.cone((x, y, 0), r, r * 0.25, h, hill, 9, 0.2)
    T.build()

    H = Batch("ag_sides")
    for side in (-1, 1):                                                       # houses down both sides of the plaza
        for (x, y, w, d, h) in ((31.0, -12.0, 10.0, 12.0, 7.5), (31.0, 4.0, 10.0, 12.0, 6.5),
                                (44.0, -4.0, 9.0, 10.0, 8.5), (33.0, 20.0, 10.0, 10.0, 6.0)):
            if S._lane_ok(side * x, y, 16.0, 22.0):
                _house(H, side * x, y, w, d, h, wall, beam, roof, glow, rng)
    H.build()

    L = Batch("ag_lanterns")
    for (x, y) in ((-13.0, -13.0), (13.0, -13.0), (-19.0, -2.0), (19.0, -2.0)):
        _lantern(L, x, y, stone, glow)
    for (x, y, s) in ((-18.0, -16.0, 1.0), (18.0, -16.5, 1.1), (-40.0, 10.0, 1.2), (40.0, 12.0, 1.1),
                      (-30.0, -30.0, 1.3), (32.0, -29.0, 1.2)):
        _blossom(L, x, y, s, trunk, pinks, rng)
    L.build()
