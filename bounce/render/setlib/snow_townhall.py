"""snow_townhall: the old brick town hall on Christmas Eve: columns, clock tower, big doors in the middle (open: look
"film_townfront", the doors swing with lk["doors_open"]), snowy square in front, cottages and pines around, snow falling.
Stage x -9..9, y -10..8; the steps start at y -14, the doors are at (0, -20). Built for "That's Not Santa"."""
import math
import random

from mathutils import Vector, noise

import filmkit as K
import sets as S
import xmasprops as XP
from setlib import hollow_village as HV
from setlib import snow_mansion as SM

FY = -20.0                                            # front wall


def build(rng, lk, **kw):
    m = SM.mats(lk)
    r = random.Random(4)
    B = K.FB("townhall", 7)
    W2, H = 17.0, 15.0
    B.box((0, FY - 8, H / 2), (2 * W2, 16, H), m["brick"], grain="z", ch=0.02)
    B.box((0, FY - 7.6, 0.6), (2 * W2 + 0.8, 16, 2.6), m["stone"], grain="z", ch=0.12)
    for s in (-1, 1):
        SM.quoins(B, m, s * W2, FY + 0.06, 2.0, H - 1.0, s)
        for x in (8.6, 13.2):
            SM.window(B, m, (s * x, FY + 0.02, 5.4), 2.4, 5.0, True, wreath=True)
            SM.window(B, m, (s * x, FY + 0.02, 11.6), 2.2, 3.6, False)
    SM.band(B, m, -W2, W2, FY, 8.8, 0.5, 0.4, False)
    SM.band(B, m, -W2, W2, FY, H - 0.1, 0.8, 0.8)
    SM.roof(B, m, (W2 + 1.2, FY + 1.2, H), (-W2 - 1.2, FY + 1.2, H), (-W2 + 4, FY - 8, H + 8), (W2 - 4, FY - 8, H + 8), 1.0, 0.9, 30, True)
    for s in (-1, 1):
        SM.roof(B, m, (s * (W2 + 1.2), FY - 8 - s * 9.2, H), (s * (W2 + 1.2), FY - 8 + s * 9.2, H), (s * (W2 - 4), FY - 8 + 0.01 * s, H + 8), (s * (W2 - 4), FY - 8 - 0.01 * s, H + 8), 3.0 + s, 0.8, 8, True)
    # clock tower
    ty, tw = FY - 5.0, 7.0
    B.box((0, ty, 15), (tw, tw, 30), m["brick"], grain="z", ch=0.03)
    for z in (18.0, 27.6, 30.0):
        B.box((0, ty, z), (tw + 1.0, tw + 1.0, 0.6), m["trim"], ch=0.1)
    for s in (-1, 1):
        for i in range(12):
            B.box((s * (tw / 2 - 0.4), ty + tw / 2 + 0.05, 18.6 + 0.75 * i), (1.1 if i % 2 else 0.75, 0.25, 0.7), m["trim"], ch=0.06)
    c = Vector((0, ty + tw / 2, 23.0))
    B.tube([c + Vector((0, 0.0, 0)), c + Vector((0, 0.18, 0))], [2.35, 2.35], K.glow("fk_windowclock", "#ffe2a4", 1.7), 44)
    B.tube([c + Vector((2.45 * math.cos(a), 0.16, 2.45 * math.sin(a))) for a in [i * math.pi / 24 for i in range(49)]], 0.24, m["gold"], 10)
    ink = S.mat("th_ink", "#1c1410", 0.6)
    for i in range(12):
        a = i * math.pi / 6
        B.box(c + Vector((2.0 * math.cos(a), 0.24, 2.0 * math.sin(a))), (0.42, 0.06, 0.14), ink, (0, -math.degrees(a), 0), ch=0.01)
    B.box(c + Vector((0, 0.28, 0.80)), (0.16, 0.06, 1.75), ink, ch=0.01)                                   # seven o'clock
    a = math.radians(-120)
    B.box(c + Vector((0.55 * 1.0, 0.31, -0.95 * 0.65)), (0.20, 0.06, 1.25), ink, (0, -30, 0), ch=0.01)
    apex = 40.0
    e = tw / 2 + 0.9
    for k in range(4):
        q = [(e, e), (-e, e), (-e, -e), (e, -e)]
        p0, p1 = q[k], q[(k + 1) % 4]
        SM.roof(B, m, (p0[0], ty + p0[1], 30.2), (p1[0], ty + p1[1], 30.2), (p1[0] * 0.02, ty + p1[1] * 0.02, apex), (p0[0] * 0.02, ty + p0[1] * 0.02, apex), 5.0 + k, 0.6, 7, k == 0)
    B.tube([(0, ty, apex - 0.3), (0, ty, apex + 0.7), (0, ty, apex + 1.1), (0, ty, apex + 3.2)], [0.25, 0.45, 0.14, 0.02], m["gold"], 12)
    # entrance
    for i in range(5):
        B.box((0, FY + 3.9 - 0.45 * i, 0.2 + 0.4 * i - 0.2), (13.0 - 0.5 * i, 5.4 - 0.9 * i + 0.5, 0.42), m["trim"], ch=0.06)
    B.box((0, FY + 2.2, 0.9), (11.0, 4.6, 2.2), m["trim"], ch=0.08)
    for x in (-4.7, -3.1, 3.1, 4.7):
        SM.column(B, m, x, FY + 3.7, 2.0, 9.6)
    B.box((0, FY + 2.0, 10.1), (11.6, 4.8, 1.2), m["trim"], ch=0.1)
    tri = [(-6.2, FY + 4.3, 10.7), (6.2, FY + 4.3, 10.7), (0, FY + 4.3, 14.2)]
    B.add(tri, [(2, 1, 0)], [[(p[0], p[2]) for p in tri[::-1]]], m["trim"])
    for s in (-1, 1):
        q = [(s * 6.9, FY - 0.2, 10.5), (s * 6.9, FY + 4.9, 10.5), (0, FY + 4.9, 14.6), (0, FY - 0.2, 14.6)]
        SM.roof(B, m, *(q if s > 0 else [q[1], q[0], q[3], q[2]]), 7.0 + s, 0.6, 7, False)
        L = math.hypot(6.9, 4.1)
        B.box((s * 3.45, FY + 4.7, 12.45), (L, 0.4, 0.5), m["trim"], (0, s * math.degrees(math.atan2(4.1, 6.9)), 0), ch=0.08)
        K.bulbs_along(B, m, [(s * 6.9 * (1 - i / 18), FY + 5.05, 10.15 + 4.1 * i / 18 - 0.3 * abs(math.sin(math.pi * i / 4.5))) for i in range(19)], 0.9, 0.15, 0)
        K.lantern(B, m, (s * 3.9, FY + 4.6, 8.7), 1.5, not lk.get("lights_out"))
        K.wreath(B, m, (s * 3.9, FY + 4.35, 6.0), 0.5, 3 + s) if False else None
    K.wreath(B, m, (0, FY + 4.4, 12.1), 0.85, 12)
    # doors: warm light inside when they stand open
    op = lk.get("doors_open", 0.0)
    B.box((0, FY + 0.05, 5.0), (6.8, 0.5, 6.6), m["trim"], grain="z", ch=0.1)
    if op:
        B.box((0, FY + 0.34, 4.8), (5.2, 0.04, 5.9), K.glow("fk_windowdoor", "#ffb45e", 2.2), ch=0)
    for s in (-1, 1):
        B.push((s * 2.6, FY + 0.42, 1.9), (0, 0, s * op))
        B.box((-s * 1.28, 0, 2.95), (2.52, 0.26, 5.9), m["gdoor"], grain="z", ch=0.05)
        for z, h in ((1.45, 2.0), (4.2, 2.6)):
            B.box((-s * 1.28, 0.14, z), (1.8, 0.12, h), m["gdoor"], grain="z", ch=0.10)
        B.tube([(-s * 2.3, 0.16, 2.8), (-s * 2.3, 0.36, 2.8), (-s * 2.3, 0.46, 2.8)], [0.06, 0.13, 0.05], m["gold"], 14)
        K.wreath(B, m, (-s * 1.28, 0.24, 4.2), 0.62, 5 + s)
        B.pop()
    # lamp posts and little trees on the square
    for s in (-1, 1):
        for x, y in ((9.2, -9.0), (12.5, 1.5)):
            B.tube([(s * x, y, 0.0), (s * x, y, 0.5), (s * x, y, 0.6), (s * x, y, 6.4)], [0.42, 0.34, 0.14, 0.11], m["iron"], 10)
            K.lantern(B, m, (s * x, y, 8.6), 1.7, True)
            SM.snow_pad(B, m, (s * x, y, 8.75), 1.2, 1.2, 0.35)
            garl = [(s * x + 0.2 * math.cos(i * 0.6), y + 0.2 * math.sin(i * 0.6), 0.8 + 5.4 * i / 60) for i in range(61)]
            K.bulbs_along(B, m, garl, 0.55, 0.09, 1)
    B.build()
    XP.text_ob("TOWN HALL", 0.98, (0, FY + 4.46, 10.1), (90, 0, 180), m["gold"], None, 0.05)
    # ground, houses, trees
    def g(x, y):
        d = max(0.0, abs(x) - 16) * 0.05
        return 0.10 * noise.noise((x * 0.4, y * 0.4, 7)) + 0.5 * noise.noise((x * 0.05, y * 0.05, 2)) * min(1, max(0, (math.hypot(x, y + 8) - 14) / 16)) + d - max(0, y - 24) * 0.05
    K.terrain("th_far", lambda x, y: g(x, y) - 0.05, -160, -200, 160, 90, 4.0, m["snow"])
    K.terrain("th_near", g, -30, -30, 30, 24, 0.6, m["snow"])
    m2 = dict(K.winter_mats())
    C = K.FB("th_cottages", 9)
    for x, y, yaw in ((-31, -24, 32), (31, -22, -34), (-34, -46, 14), (36, -44, -20), (-28, -2, 78), (30, 0, -80)):
        K.cottage(C, m2, x, y, g(x, y), yaw, random.Random(int(x)), 13, 11, 8.5, True)
    C.build()
    pines = [K.pine_mesh(s, h, w, K.pine_mat(), m["bark"]) for s, h, w in ((1, 40, 8.4), (2, 33, 7.6), (3, 46, 8.8))]
    sp = []
    for _ in range(900):
        x, y = r.uniform(-130, 130), r.uniform(-160, 20)
        if (abs(x) < 48 and y > -58) or any((x - a) ** 2 + (y - b) ** 2 < 60 for a, b, _z in sp):
            continue
        sp.append((x, y, g(x, y) - 0.5))
    K.scatter(pines, sp, r, (0.8, 1.2))
    HV.mountains(0.0)
    K.snow_cover(0.62, "sm_flame")
    for x, y, z, e in ((0, FY + 3.0, 8.4, 700), (-9.2, -8.0, 7.2, 420), (9.2, -8.0, 7.2, 420), (-12.5, 2.6, 7.2, 420), (12.5, 2.6, 7.2, 420), (0, FY + 7.5, 4.0, 900 if op else 120)):
        K.lamp((x, y, z), e, "#ffb066", 0.5)
    K.snowfall()
    c = lk.get("mist_card") or {}
    K.mist_cards(rng, [(-44, -40, 0), (44, -42, 0)], c.get("color", "#5f82b4"), c.get("strength", 0.42), 60, 14, c.get("alpha", 0.55))
