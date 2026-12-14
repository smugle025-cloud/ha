"""classroom: a school classroom in daytime (saved set; metadata in classroom.json).

Rows of desks facing the camera (+y): 3 columns (x -7, 0, 7) x 3 rows. Each seat is a chair at (x, y_row) with its
desk just in front (+y) of it; propinfo seats "seat1".."seat9" (seat1-3 = front row y 1, 4-6 = middle y -4.5,
7-9 = back y -10; left to right). A kid sits facing the camera and the kid "behind" sits one row back.
Back wall (y -14.5): a cork board with papers, a wall clock, cubbies. Left wall: tall windows (daylight).
Right wall: the door. Indoor: walls and ceiling are cutaways. Built for "the 301st bell" (2026-12).
"""
import math
import random

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

X0, X1, Y0, Y1, H = -16.0, 16.0, -14.5, 12.0, 13.0
COLS = (-7.0, 0.0, 7.0)
ROWS = (1.0, -4.5, -10.0)


def build(rng, lk):
    rng = random.Random(301)
    try:
        floor = _noise_mat("cr_floor", "#c9c2b3", "#bdb5a5", scale=5.0, rough=0.6, bump=0.05)
    except Exception:
        floor = mat("cr_floor", "#c9c2b3", 0.6)
    plane("cr_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wallc, low = mat("cr_wall", "#d8e3d0", 0.85), mat("cr_low", "#6b8f71", 0.7)
    cork, paper = mat("cr_cork", "#b9895a", 0.9), [mat("cr_p%d" % i, c, 0.85) for i, c in
                                                     enumerate(("#fef3c7", "#dbeafe", "#fce7f3", "#ffffff"))]
    glass = emit_mat("cr_glass", "#cfe8ff", 1.6)
    frame = mat("cr_frame", "#f5f5f0", 0.6)
    doorm = mat("cr_door", "#8b5a2b", 0.7)

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.5), (size[0], size[1], 3.0), low)
        B.box((cx, cy, 3.0 + (H - 3.0) / 2), (size[0], size[1], H - 3.0), wallc)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        B.box((-6.0, Y0 + 0.1, 7.0), (12.0, 0.1, 5.0), cork)
        for _ in range(12):
            B.box((rng.uniform(-11, -1), Y0 + 0.17, rng.uniform(5.2, 8.8)), (1.4, 0.05, 1.7), rng.choice(paper))
        B.cone((7.0, Y0 + 0.1, 9.5), 1.3, 1.3, 0.2, mat("cr_clock", "#ffffff", 0.5), 20, 0.0)
        for k in range(5):                                                    # cubbies
            B.box((3.0 + k * 2.4, Y0 + 0.8, 1.6), (2.2, 1.4, 3.0), mat("cr_cub", "#e0b36a", 0.7))
            B.box((3.0 + k * 2.4, Y0 + 1.52, 1.6), (1.7, 0.04, 2.4), mat("cr_cubin", "#5b3a1e", 0.8))

    def left(B):
        for y in (-8.0, -1.0, 6.0):
            B.box((X0 + 0.1, y, 7.2), (0.12, 5.0, 6.4), frame)
            B.box((X0 + 0.18, y, 7.2), (0.1, 4.4, 5.8), glass)
            B.box((X0 + 0.24, y, 7.2), (0.08, 0.2, 5.8), frame)

    def right(B):
        B.box((X1 - 0.12, -8.0, 3.5), (0.12, 3.6, 7.0), doorm)
        B.box((X1 - 0.18, -8.0 + 1.2, 3.4), (0.1, 0.3, 0.3), mat("cr_knob", "#c9a227", 0.3))
        B.box((X1 - 0.16, -8.0, 5.4), (0.06, 1.6, 1.6), glass)

    wall_group("cr_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("cr_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0),
               lambda B: B.box((0, Y1 - 0.1, 7.5), (16.0, 0.1, 5.0), mat("cr_board", "#1f3b2d", 0.6)))
    wall_group("cr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("cr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0), right)

    D = Batch("cr_desks")
    top, leg, seat = mat("cr_top", "#d9b98a", 0.5), mat("cr_leg", "#6b7280", 0.4), mat("cr_seat", "#3b82f6", 0.5)
    for y in ROWS:
        for x in COLS:
            dy = y + 1.9                                                       # desk in front of the chair
            D.box((x, dy, 2.75), (3.2, 2.0, 0.22), top)
            for (lx, ly) in ((-1.4, -0.8), (1.4, -0.8), (-1.4, 0.8), (1.4, 0.8)):
                D.box((x + lx, dy + ly, 1.33), (0.18, 0.18, 2.66), leg)
            D.box((x, dy + 0.9, 2.0), (3.0, 0.12, 1.1), top)                    # front panel
            D.box((x, y, 1.42), (1.9, 1.9, 0.25), seat)                         # chair
            for (lx, ly) in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)):
                D.box((x + lx, y + ly, 0.65), (0.16, 0.16, 1.3), leg)
            D.box((x, y - 0.95, 2.6), (1.9, 0.2, 2.1), seat)
    D.build()

    C = Batch("cr_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("cr_ceiling", "#f1f1ee", 0.8))
    for y in (-8.0, 2.0):
        C.box((0, y, H - 0.15), (10.0, 1.2, 0.2), emit_mat("cr_tube", "#ffffff", 5.0))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, 0.0, H - 0.4), (14.0, 12.0), 520.0, "#fff6ea", shadow=False, square=True)
    S.point((0, 8.0, 7.0), "#ffffff", 200.0, 1.0)
    S.point((X0 + 2.0, -1.0, 7.0), "#d6ecff", 300.0, 2.0)
