"""mansion_hall: the great hall inside snow_mansion on Christmas Eve (film look). A square room, 34 x 34, walls 19 high, with a
different sight on each wall. The look says which wall is at the back (y -17), everything else is around the camera:

  film_hall         turn 0     grand staircase (foot at y -6, landing 7.2 high at y -13.5), tree on the left at (10, -9)
  film_hall_fire    turn -90   fireplace (opening x -3.2..3.2, floor of the fire at [0, -17.4, 0.45]), tree on the right (-9, -10)
  film_hall_door    turn 180   front doors: use the prop "front_doors" at [0, -17.0, 0] (yaw 180)
  film_hall_window  turn 90    big window, opening x -2.6..2.6, z 2.6..8.4 (open)
  + "_dark"         the fire is out and only the tree is lit;  + "_black" no lights at all, just the moon
  film_townhall     the town hall's door wall: plain blue walls, no tree

Built for "That's Not Santa"."""
import math
import os
import random

import bpy
from mathutils import Vector, noise

import filmkit as K
import sets as S
import toonkit as T
import xmasprops as XP
from setlib import snow_mansion as SM

R, H = 17.0, 19.0


def hmats(lk):
    m = dict(K.winter_mats())
    town = lk.get("town")
    m.update(oak=K.film_mat("mh_oak", "planks", 4.5, "#5a3018", 0.85, 1.7, bump=0.45, rough=0.45, spec=0.45, sat=0.6),
             oak2=K.film_mat("mh_oak2", "planks", 4.5, "#462410", 0.85, 1.5, bump=0.45, rough=0.45, spec=0.45, sat=0.6),
             paper=K.film_mat("mh_paper", "wallpaper", 5.2, "#3f6fa5" if town else "#2f7a5c", 0.80, 1.45, bump=0.25, rough=0.9, spec=0.15),
             trim=K.film_mat("mh_trim", "plaster", 7.0, "#efe3cd", 0.9, 1.35, bump=0.2, rough=0.7, sat=0.3),
             floor=K.film_mat("mh_floor", "planks", 5.0, "#9a6238", 0.5, 1.55, bump=0.5, rough=0.32, spec=0.5),
             ceil=K.film_mat("mh_ceil", "plaster", 7.0, "#d9cbb2", 0.9, 1.0, bump=0.25, rough=0.95),
             brick=K.film_mat("mh_brick", "brick", 5.0, "#6d625c", 0.55, 0.85, bump=1.0, rough=0.95), soot=S.mat("mh_soot", "#0b0909", 0.95, 0, 0.05),
             marble=K.film_mat("mh_marble", "plaster", 9.0, "#e8e0d2", 0.8, 1.45, bump=0.10, rough=0.28, spec=0.6, sat=0.3), gold=K.flat("mh_gold", "#d9a441", 0.28, 0.6, 0.9),
             runner=K.film_mat("mh_runner", "cloth", 2.0, "#8f1f26", 0.95, 1.2, bump=0.7, rough=1.0, spec=0.05), rgold=K.film_mat("mh_rgold", "cloth", 2.0, "#d1a04a", 0.95, 1.5, bump=0.7, rough=1.0, spec=0.05),
             curtain=K.film_mat("mh_curtain", "cloth", 1.5, "#7d1a24", 0.95, 1.1, bump=0.6, rough=0.95, spec=0.1), frame=K.flat("mh_frame", "#e9e2d2", 0.45, 0.4))
    if lk.get("dark") == "black":
        for i in range(5):
            m["bulb%d" % i] = K.flat("mh_off%d" % i, ("#5a1512", "#5a4410", "#14401c", "#16305a", "#5a3416")[i], 0.2, 0.6)
    return m


def garland(B, m, pts, r, bulbs=True, thick=0.44, start=0):
    P = [Vector(p) for p in pts]
    for a, b in zip(P, P[1:]):
        d = b - a
        for i in range(max(1, int(d.length / 0.028))):
            p = a.lerp(b, r.random())
            q = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            e = (q + d.normalized() * 0.7).normalized()
            B.tube([p + q * 0.03, p + e * thick * r.uniform(0.7, 1.15)], [0.034, 0.006], m["fir"] if r.random() < 0.6 else m["fir2"], 3)
    if bulbs:
        K.bulbs_along(B, m, [p + Vector((0, 0.05, 0.05)) for p in P], 0.8, 0.095, start, wire=False)


def railing(B, m, pts, r, garl=True, step=0.55, h=2.5, start=0):
    """Banister through the floor points pts (sloping is fine): turned balusters, thick handrail, garland with lights."""
    P = [Vector(p) for p in pts]
    for a, b in zip(P, P[1:]):
        n = max(1, round((b - a).length / step))
        for i in range(n):
            p = a.lerp(b, (i + 0.5) / n)
            z = lambda q: p + Vector((0, 0, q))
            B.tube([z(0), z(0.12), z(0.35), z(0.62), z(1.05), z(1.5), z(1.8), z(2.05), z(h - 0.12)], [0.13, 0.15, 0.08, 0.14, 0.17, 0.09, 0.07, 0.12, 0.10], m["frame"], 9)
        up = Vector((0, 0, h))
        B.tube([a + up, a.lerp(b, .33) + up, a.lerp(b, .67) + up, b + up], 0.21, m["oak"], 12)
        if garl:
            L = (b - a).length
            k = max(1, round(L / 3.0))
            pt = [a.lerp(b, i / (8 * k)) + up + Vector((0, 0, -0.08 - 0.62 * abs(math.sin(math.pi * i / 8)))) for i in range(8 * k + 1)]
            garland(B, m, pt, r, start=start)


def newel(B, m, p, h=3.3):
    p = Vector(p)
    B.box(p + Vector((0, 0, h / 2)), (0.75, 0.75, h), m["oak"], grain="z", ch=0.06)
    B.box(p + Vector((0, 0, 0.35)), (0.95, 0.95, 0.7), m["oak"], ch=0.06)
    B.box(p + Vector((0, 0, h)), (1.0, 1.0, 0.25), m["oak"], ch=0.06)
    B.tube([p + Vector((0, 0, h + q)) for q in [0.1, 0.2] + [0.62 - 0.46 * math.cos(math.pi * i / 12) for i in range(1, 13)]], [0.15, 0.2] + [max(0.01, 0.46 * math.sin(math.pi * i / 12)) for i in range(1, 13)], m["gold"], 28)


def panels(B, m, x0, x1, y, r, z1=4.4, skip=()):
    """Oak wainscot along x on a wall facing +y at y."""
    n = max(1, round((x1 - x0) / 2.2))
    w = (x1 - x0) / n
    B.box(((x0 + x1) / 2, y - 0.02, z1 / 2), (x1 - x0, 0.10, z1), m["oak2"], grain="z", ch=0)
    for i in range(n):
        x = x0 + w * (i + 0.5)
        B.box((x, y + 0.07, z1 / 2 + 0.15), (w - 0.55, 0.12, z1 - 1.5), m["oak"], grain="z", ch=0.05)
        B.box((x, y + 0.13, z1 / 2 + 0.15), (w - 1.0, 0.10, z1 - 2.0), m["oak2"], grain="z", ch=0.05)
        B.box((x - w / 2, y + 0.09, z1 / 2), (0.30, 0.16, z1), m["oak"], grain="z", ch=0.03)
    B.box(((x0 + x1) / 2, y + 0.14, 0.35), (x1 - x0, 0.28, 0.7), m["oak"], ch=0.05)
    B.box(((x0 + x1) / 2, y + 0.18, z1 + 0.05), (x1 - x0, 0.36, 0.26), m["oak"], ch=0.06)


def frame(B, m, x, y, z, w, h, mat, uv=None):
    B.grid(lambda u, v: (x + (0.5 - u) * w, y + 0.10, z + (v - 0.5) * h), 1, 1, mat, lambda u, v: (u, v))
    for s in (-1, 1):
        B.box((x + s * (w / 2 + 0.12), y + 0.14, z), (0.34, 0.24, h + 0.55), m["gold"], ch=0.08)
        B.box((x, y + 0.14, z + s * (h / 2 + 0.12)), (w + 0.55, 0.24, 0.34), m["gold"], ch=0.08)


def sconce(B, m, x, y, z, lit, root, energy=170.0):
    B.tube([(x, y, z), (x, y + 0.10, z), (x, y + 0.14, z)], [0.34, 0.30, 0.1], m["gold"], 16)
    B.tube([(x, y + 0.1, z), (x, y + 0.45, z - 0.18), (x, y + 0.68, z + 0.02), (x, y + 0.68, z + 0.25)], 0.05, m["gold"], 8)
    B.tube([(x, y + 0.68, z + 0.22), (x, y + 0.68, z + 0.32)], [0.10, 0.22], m["gold"], 14)
    B.tube([(x, y + 0.68, z + 0.3), (x, y + 0.68, z + 0.95)], 0.10, m["candle"], 10)
    if lit:
        B.tube([(x, y + 0.68, z + 0.95), (x, y + 0.68, z + 1.05), (x, y + 0.68, z + 1.2), (x, y + 0.68, z + 1.42)], [0.03, 0.08, 0.06, 0.005], m["flame"], 8)
        K.lamp((x, y + 0.95, z + 1.2), energy, "#ffb066", 0.15, root)


def curtain(B, m, x0, x1, y, z0, z1, tie):
    def f(u, v):
        w = 1 - 0.42 * math.exp(-((v - 0.36) / 0.16) ** 2)
        x = (x0 + (x1 - x0) * u * w) if tie < 0 else (x1 - (x1 - x0) * (1 - u) * w)
        return (x, y + 0.30 + 0.20 * math.sin(u * 34 + 0.6 * math.sin(v * 5)), z0 + (z1 - z0) * v)
    B.grid(f, 70, 24, m["curtain"], lambda u, v: (u * abs(x1 - x0) * 1.5, v * (z1 - z0)))
    z = z0 + 0.36 * (z1 - z0)
    q = 0.58 * (x1 - x0)
    a = x0 if tie < 0 else x1 - q
    B.box((a + q / 2, y + 0.32, z), (q + 0.1, 0.62, 0.22), m["rgold"], ch=0.08)


def big_window(B, m, x, y, z0, z1, w, arch=True, open_=0.0, curt=2.3):
    """Window with an arched top in a wall facing +y; the hole itself must be left by the wall."""
    r = w / 2
    zt = z1 - (r if arch else 0)
    fr = m["frame"]
    for s in (-1, 1):
        B.box((x + s * (r + 0.22), y + 0.10, (z0 + zt) / 2), (0.55, 0.55, zt - z0), m["trim"], grain="z", ch=0.06)
    n = 14
    if arch:
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            L = math.pi * (r + 0.25) / n * 1.08
            B.box((x + (r + 0.22) * math.cos(a), y + 0.10, zt + (r + 0.22) * math.sin(a)), (L, 0.55, 0.55), m["trim"], (0, 90 - math.degrees(a), 0), ch=0.05)
        for a in (36, 72, 108, 144):
            q = math.radians(a)
            B.box((x + r / 2 * math.cos(q), y - 0.12, zt + r / 2 * math.sin(q)), (0.12, 0.14, r), fr, (0, 90 - a, 0), ch=0.02)
    else:
        B.box((x, y + 0.10, z1 + 0.25), (w + 1.4, 0.6, 0.55), m["trim"], ch=0.06)
    B.box((x, y + 0.30, z0 - 0.18), (w + 1.5, 1.1, 0.36), m["trim"], ch=0.08)
    B.box((x, y - 0.12, zt), (w, 0.18, 0.20), fr, ch=0.03)
    for s in (-1, 1):                                        # two casements, hinged outside edge, opening into the room
        B.push((x + s * r, y - 0.12, z0), (0, 0, -s * open_))
        hw, hh = r - 0.03, zt - z0
        for q in (0.10, hw - 0.08):
            B.box((-s * q, 0, hh / 2), (0.18, 0.16, hh), fr, ch=0.03)
        k = max(2, round(hh / 1.6))
        for i in range(k + 1):
            B.box((-s * hw / 2, 0, hh * i / k), (hw, 0.13, 0.16 if i in (0, k) else 0.10), fr, ch=0.02)
        B.box((-s * hw / 2, 0, hh / 2), (0.09, 0.12, hh), fr, ch=0.02)
        B.pop()
    SM.snow_pad(B, m, (x, y - 0.75, z0 + 0.02), w, 0.9, 0.5)
    if curt:
        cx = r + 0.2
        curtain(B, m, x - cx - curt, x - r * 0.62, y + 0.35, 0.3, z1 + 1.0, -1)
        curtain(B, m, x + r * 0.62, x + cx + curt, y + 0.35, 0.3, z1 + 1.0, 1)
        B.tube([(x - cx - curt - .5, y + 0.75, z1 + 1.1), (x + cx + curt + .5, y + 0.75, z1 + 1.1)], 0.13, m["gold"], 10)
        for s in (-1, 1):
            B.tube([(x + s * (cx + curt + .45), y + 0.75, z1 + 1.1), (x + s * (cx + curt + .6), y + 0.75, z1 + 1.1), (x + s * (cx + curt + .9), y + 0.75, z1 + 1.1)], [0.13, 0.30, 0.05], m["gold"], 12)


def wall(B, m, x0, x1, z0, z1, arch=None):
    """Papered wall piece facing +y at y -R (0.5 thick)."""
    if z1 - z0 > 0.01 and x1 - x0 > 0.01:
        v = [(x0, -R, z0), (x1, -R, z0), (x1, -R, z1), (x0, -R, z1)]
        B.add(v, [(3, 2, 1, 0)], [[(p[0], p[2]) for p in v[::-1]]], m["paper"])
        w = [(p[0], p[1] - 0.5, p[2]) for p in v]
        B.add(w, [(0, 1, 2, 3)], [[(p[0], p[2]) for p in w]], m["trim"])


def wall_hole(B, m, x, w, z0, z1, arch):
    """Whole wall with one opening."""
    r = w / 2
    zt = z1 - (r if arch else 0)
    wall(B, m, -R, x - r, 0, H)
    wall(B, m, x + r, R, 0, H)
    wall(B, m, x - r, x + r, 0, z0)
    if not arch:
        wall(B, m, x - r, x + r, z1, H)
    else:
        n = 24
        for i in range(n):
            a, b = x - r + w * i / n, x - r + w * (i + 1) / n
            c = (a + b) / 2 - x
            wall(B, m, a, b, zt + math.sqrt(max(0, r * r - c * c)) - 0.05, H)


def cornice(B, m):
    B.box((0, -R + 0.25, H - 0.35), (2 * R, 0.6, 0.7), m["trim"], ch=0.15)
    B.box((0, -R + 0.14, H - 1.0), (2 * R, 0.35, 0.4), m["trim"], ch=0.1)
    for i in range(46):
        B.box((-R + 0.4 + 0.74 * i, -R + 0.32, H - 0.78), (0.32, 0.3, 0.26), m["trim"], ch=0.03)


# ------------------------------------------------------------------ the four walls (each built as if at the back, y -17)

FOOT, TOP, RISE, NS, SW = -5.6, -13.0, 7.2, 12, 9.0           # staircase


def stairs_wall(B, m, lk, r, root, lit):
    wall_hole(B, m, 0, 6.2, 9.4, 16.8, True)
    big_window(B, m, 0, -R, 9.4, 16.8, 6.2, True, 0.0, False)
    curtain(B, m, -5.6, -2.2, -R + 0.1, 7.3, 17.6, -1)
    curtain(B, m, 2.2, 5.6, -R + 0.1, 7.3, 17.6, 1)
    B.tube([(-6.2, -R + 0.5, 17.7), (6.2, -R + 0.5, 17.7)], 0.13, m["gold"], 10)
    d = (FOOT - TOP) / NS
    for i in range(NS):
        z, y = RISE * (i + 1) / NS, FOOT - d * (i + 0.5)
        B.box((0, y - 0.05, z / 2 - 0.1), (SW, d + 0.12, z - 0.1), m["trim"], grain="z", ch=0)
        B.box((0, y + 0.08, z - 0.10), (SW + 0.35, d + 0.24, 0.20), m["oak"], ch=0.05)
    prof = []                                                 # carpet runner over the steps
    for i in range(NS):
        z, y = RISE * (i + 1) / NS, FOOT - d * i
        prof += [(y + 0.24, z - RISE / NS + 0.03), (y + 0.24, z + 0.015), (y - d + 0.27, z + 0.03)]
    prof += [(TOP - 4.0, RISE + 0.03)]
    for w, mat, o in ((3.05, m["rgold"], 0.0), (2.72, m["runner"], 0.018), (2.40, m["rgold"], 0.030), (2.28, m["runner"], 0.042)):
        n = len(prof) - 1
        B.grid(lambda u, v: ((0.5 - u) * 2 * w, prof[round(v * n)][0] + o, prof[round(v * n)][1] + o), 1, n, mat, lambda u, v: (u * 2 * w, v * n * 0.5), smooth=False, flip=False)
    B.box((0, (TOP - R) / 2, RISE - 0.2), (2 * R, R + TOP, 0.4), m["oak"], ch=0.03)            # landing + gallery along the back wall
    B.box((0, TOP + 0.1, RISE - 0.45), (2 * R, 0.35, 0.95), m["trim"], ch=0.06)
    B.box((0, TOP - 0.3, RISE / 2 - 0.2), (SW, 0.3, RISE - 0.2), m["trim"], ch=0)
    for s in (-1, 1):
        panels(B, m, *sorted((s * SW / 2, s * R)), -R, r)
        B.box((s * (SW / 2 + 0.16), (FOOT + TOP) / 2, 0.3), (0.3, FOOT - TOP + 0.4, 0.6), m["oak"], ch=0.04)
        v = [(s * SW / 2, FOOT, 0), (s * SW / 2, TOP, 0), (s * SW / 2, TOP, RISE), (s * SW / 2, FOOT, RISE / NS)]
        B.add(v, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], [[(0, 0), (7, 0), (7, 7), (0, 1)]], m["oak2"])
        for i in range(5):                                    # framed panels on the side of the staircase
            y = FOOT - 1.0 - 1.35 * i
            h = max(0.4, (FOOT - y) * RISE / (FOOT - TOP) - 0.9)
            B.box((s * (SW / 2 + 0.04), y - 0.35, h / 2 + 0.45), (0.12, 1.0, h), m["oak"], grain="z", ch=0.04)
        sl = lambda y: RISE * (FOOT - y) / (FOOT - TOP)
        railing(B, m, [(s * (SW / 2 - 0.12), FOOT - 0.2, 0.35), (s * (SW / 2 - 0.12), TOP, RISE)], r, start=1)
        railing(B, m, [(s * SW / 2, TOP + 0.05, RISE), (s * (R - 0.2), TOP + 0.05, RISE)], r, start=3)
        newel(B, m, (s * (SW / 2 - 0.05), FOOT + 0.35, 0), 3.5)
        newel(B, m, (s * (SW / 2 - 0.05), TOP + 0.05, RISE), 3.0)
        for x in (8.2, 13.4):                                 # columns under the gallery
            SM.column(B, m, s * x, TOP + 0.1, 0, RISE - 0.85, 0.36)
        frame(B, m, s * 9.0, -R, 12.0, 3.2, 4.0, m["pic"])
        sconce(B, m, s * 6.6, -R, 11.6, lit, root)
        sconce(B, m, s * 11.8, -R, 11.6, lit, root)
        panels(B, m, *sorted((s * 3.7, s * R)), -R, r, 0.01) if False else None
        B.push((0, 0, RISE))
        panels(B, m, *sorted((s * 5.8, s * R)), -R, r, 2.4)
        B.pop()


def fire_wall(B, m, lk, r, root, lit):
    w, h, dp = 3.2, 6.2, 3.4                                  # half width, height and depth of the opening
    wall(B, m, -R, -w - 1.9, 0, H)
    wall(B, m, w + 1.9, R, 0, H)
    for s in (-1, 1):
        panels(B, m, *sorted((s * (w + 1.9), s * R)), -R, r)
        B.box((s * (w + 0.95), -R + 0.10, h / 2 + 0.6), (1.9, 1.4, h + 1.2), m["marble"], grain="z", ch=0.05)       # jambs
        SM.column(B, m, s * (w + 0.95), -R + 1.15, 0.45, h + 1.0, 0.50)
        B.box((s * (w + 0.35), -R - dp / 2, h / 2 + 0.4), (0.7, dp + 0.6, h + 1.5), m["brick"], grain="z", ch=0)
        frame(B, m, s * 10.6, -R, 10.2, 3.4, 4.4, m["pic2"] if s > 0 else m["pic"])
        sconce(B, m, s * 7.2, -R, 9.6, lit, root)
    B.box((0, -R - dp - 0.2, h), (2 * w + 1.4, 0.5, 2 * h), m["brick"], grain="z", ch=0)
    B.box((0, -R - dp / 2, 0.20), (2 * w, dp + 0.4, 0.5), m["brick"], ch=0)
    B.box((0, -R - 0.1, h + 0.75), (2 * w + 0.1, 1.0, 1.5), m["marble"], ch=0.05)                                    # lintel
    B.box((0, -R - 0.95, h + 6.2), (2 * w + 1.4, 0.5, 9.0), m["soot"], ch=0)                                        # smoke chamber: dark, open below
    B.box((0, -R + 1.9, 0.22), (2 * w + 5.6, 4.0, 0.45), m["marble"], ch=0.08)                                      # hearth stone
    B.box((0, -R + 0.95, h + 1.60), (2 * w + 5.4, 2.5, 0.42), m["marble"], ch=0.10)                                # mantel shelf
    B.box((0, -R + 0.70, h + 1.25), (2 * w + 4.6, 1.9, 0.32), m["marble"], ch=0.08)
    cw = w + 1.5
    B.box((0, -R + 0.05, (h + 1.8 + H) / 2), (2 * cw, 1.3, H - h - 1.8), m["paper"], grain="z", ch=0.02)              # chimney breast
    for s in (-1, 1):
        B.box((s * cw, -R + 0.1, (h + 1.8 + H) / 2), (0.5, 1.5, H - h - 1.8), m["oak"], grain="z", ch=0.06)
    B.box((0, -R + 0.3, H - 0.6), (2 * cw + 0.8, 1.9, 1.2), m["trim"], ch=0.15)
    # the rule, carved over the fire
    z = h + 4.55
    B.box((0, -R + 0.80, z), (8.4, 0.34, 3.3), m["oak2"], ch=0.12)
    for q in (-1, 1):
        B.box((0, -R + 0.90, z + q * 1.62), (8.8, 0.44, 0.34), m["gold"], ch=0.08)
        B.box((q * 4.2, -R + 0.90, z), (0.34, 0.44, 3.4), m["gold"], ch=0.08)
    for t, dz in (("NEVER LET THE", 0.72), ("FIRE GO OUT", -0.62)):
        XP.text_ob(t, 1.02, (0, -R + 1.00, z + dz), (90, 0, 180), m["gold"], root, 0.05)
    zz = h + 1.95
    garland(B, m, [((w + 2.2) * (1 - 2 * i / 40), -R + 1.75, zz + 0.05 - 0.55 * abs(math.sin(math.pi * i / 10))) for i in range(41)], r, True, 0.42)
    for i, x in enumerate((-3.9, -2.9, 2.9, 3.9)):            # stockings
        c = m["runner"] if i % 2 else m["sock2"]
        y = -R + 2.25
        B.tube([(x, y, zz - 0.45), (x, y, zz - 1.2), (x, y, zz - 1.75), (x - 0.18, y, zz - 2.15), (x - 0.55, y, zz - 2.35), (x - 0.80, y, zz - 2.35)], [0.30, 0.29, 0.29, 0.30, 0.26, 0.10], c, 14)
        B.tube([(x, y, zz - 0.25), (x, y, zz - 0.28), (x, y, zz - 0.68), (x, y, zz - 0.72)], [0.28, 0.37, 0.37, 0.28], m["fluff"], 14)
    for x in (-4.6, -1.6, 1.6, 4.6):                          # candles
        L = 0.9 + 0.5 * r.random()
        B.tube([(x, -R + 1.0, zz - 0.13), (x, -R + 1.0, zz + 0.05)], [0.30, 0.26], m["gold"], 16)
        B.tube([(x, -R + 1.0, zz), (x, -R + 1.0, zz + L)], 0.15, m["candle"], 12)
        if lit:
            B.tube([(x, -R + 1.0, zz + L + q) for q in (0, 0.1, 0.26, 0.48)], [0.03, 0.09, 0.06, 0.005], m["flame"], 8)
    # grandfather clock shell stands at x 8.6: prop "hall_clock" [8.4, -15.9, 0]
    # armchair on the left, log basket
    ac = m["chair"]
    if lk.get("turn", 0) != 0:                                 # in the stairs view it would stand right in front of the camera
        B.push((8.0, -10.2, 0), (0, 0, 118))
        B.box((0, 0, 1.25), (3.0, 2.8, 0.9), ac, ch=0.3)
        B.box((0, -1.25, 2.9), (3.0, 0.8, 3.6), ac, (8, 0, 0), ch=0.35)
        for s in (-1, 1):
            B.box((s * 1.5, 0.0, 1.8), (0.75, 2.7, 1.9), ac, ch=0.3)
            for y in (-1.1, 1.1):
                B.tube([(s * 1.3, y, 0.85), (s * 1.35, y, 0.0)], [0.16, 0.09], m["oak"], 10)
        B.pop()
    for i in range(7):
        a = i * 0.9
        B.tube([(-5.9 + 0.35 * math.cos(a), -14.9, 0.9 + 0.33 * (i // 3) + 0.10 * math.sin(a)), (-5.9 + 0.35 * math.cos(a), -13.2, 0.9 + 0.33 * (i // 3) + 0.1 * math.sin(a))], 0.24, m["bark"], 10)
    B.box((-5.9, -14.05, 0.75), (1.6, 1.3, 0.6), m["oak2"], ch=0.05)


def door_wall(B, m, lk, r, root, lit):
    wall_hole(B, m, 0, 5.4, 0, 7.6, False)
    B.box((0, -R - 0.3, -0.03), (5.4, 1.4, 0.12), m["marble"], ch=0)
    for s in (-1, 1):
        B.box((s * 3.05, -R + 0.12, 3.9), (0.75, 0.75, 7.8), m["oak"], grain="z", ch=0.08)
        panels(B, m, *sorted((s * 3.4, s * R)), -R, r)
        SM.window(B, m, (s * 6.1, -R + 0.03, 8.2), 2.0, 5.2, True) if not lk.get("town") else None
        sconce(B, m, s * 4.35, -R, 8.0, lit, root, 260.0)
        if not lk.get("town"):
            frame(B, m, s * 10.6, -R, 10.2, 3.4, 4.4, m["pic"])
    B.box((0, -R + 0.15, 8.05), (7.4, 0.9, 0.75), m["oak"], ch=0.10)
    B.box((0, -R + 0.25, 8.52), (8.0, 1.15, 0.28), m["oak"], ch=0.06)
    if lk.get("town"):
        XP.text_ob("TOWN HALL", 1.25, (0, -R + 0.25, 10.9), (90, 0, 180), m["gold"], root, 0.08)
        for s in (-1, 1):                                     # long banners
            for x in (7.6, 13.0):
                B.grid(lambda u, v, x=x, s=s: (s * x + (0.5 - u) * 2.6, -R + 0.25 + 0.10 * math.sin(u * 9 + v * 4), 15.5 - 8.0 * v - (1.2 * (1 - abs(2 * u - 1)) * (v == 1))), 24, 12, m["runner"], lambda u, v: (u * 2.6, v * 8), flip=False)
        garland(B, m, [(-9 + 18 * i / 48, -R + 0.5, 13.4 - 1.3 * abs(math.sin(math.pi * i / 16))) for i in range(49)], r, True, 0.42)
    else:
        SM.window(B, m, (0, -R + 0.03, 11.2), 5.0, 4.4, True)
        garland(B, m, [(4.0 - 8.0 * i / 32, -R + 0.95, 8.75 - 0.6 * abs(math.sin(math.pi * i / 8))) for i in range(33)], r, True, 0.42)
        B.tube([(6.6, -14.0, 0.0), (6.6, -14.0, 0.1), (6.6, -14.0, 6.4), (6.6, -14.0, 6.7)], [0.8, 0.12, 0.10, 0.2], m["oak"], 12)      # coat stand
        for a in range(6):
            q = a * 1.047
            B.tube([(6.6, -14.0, 5.6), (6.6 + 0.6 * math.cos(q), -14.0 + 0.6 * math.sin(q), 5.75), (6.6 + 0.8 * math.cos(q), -14.0 + 0.8 * math.sin(q), 6.2)], 0.07, m["oak"], 7)
        B.tube([(-6.6, -14.6, 0.0), (-6.6, -14.6, 0.05), (-6.6, -14.6, 1.0), (-6.6, -14.6, 2.0), (-6.6, -14.6, 2.6), (-6.6, -14.6, 2.7)], [0.4, 0.55, 0.85, 0.7, 0.45, 0.6], m["vase"], 24)
        for i in range(60):
            q = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)) + 0.8)).normalized()
            B.tube([(-6.6, -14.6, 2.5), Vector((-6.6, -14.6, 2.5)) + q * 1.6 + Vector((0, 0, .2)), Vector((-6.6, -14.6, 2.5)) + q * r.uniform(1.8, 2.6)], [0.03, 0.05, 0.01], m["fir"], 4)


def window_wall(B, m, lk, r, root, lit):
    wall_hole(B, m, 0, 5.4, 2.4, 11.4, True)
    big_window(B, m, 0, -R, 2.4, 11.4, 5.4, True, 100.0, True)
    for s in (-1, 1):
        panels(B, m, *sorted((s * 2.7, s * R)), -R, r)
        sconce(B, m, s * 7.4, -R, 9.0, lit, root)
        B.box((s * 11.8, -R + 0.8, 6.5), (6.0, 0.2, 13.0), m["oak2"], ch=0)                                       # bookcases
        for q in (-1, 0, 1):
            B.box((s * 11.8 + q * 3.0, -R + 1.2, 6.5), (0.35, 1.9, 13.0), m["oak"], grain="z", ch=0.05)
        for z in (0.4, 2.8, 5.2, 7.6, 10.0, 12.9):
            B.box((s * 11.8, -R + 1.2, z), (6.2, 1.9, 0.26), m["oak"], ch=0.04)
            if z < 12:
                x = s * 11.8 - 2.75
                while x < s * 11.8 + 2.7:
                    bw, bh = r.uniform(0.22, 0.42), r.uniform(1.3, 1.95)
                    if abs(x + bw / 2 - s * 11.8) > 0.32 and r.random() > 0.10:
                        B.box((x + bw / 2, -R + 1.35, z + 0.13 + bh / 2), (bw * 0.94, 1.2, bh), m["book%d" % r.randrange(6)], (0, r.choice([0, 0, 0, 5]), 0), grain="z", ch=0.04)
                    x += bw
    B.box((0, -R + 1.2, 0.95), (6.6, 2.2, 0.5), m["oak"], ch=0.08)                                               # window seat
    B.box((0, -R + 1.2, 0.45), (6.2, 2.0, 0.9), m["oak2"], ch=0.05)
    B.box((0, -R + 1.2, 1.40), (6.4, 2.0, 0.45), m["runner"], ch=0.18)


def tree(m, lk, r, root, x, y, h=14.5, r0=4.3):
    bk = m["bark"]
    for me in K.pine_mesh(9, h, r0, K.pine_mat(), bk):
        o = S._link(bpy.data.objects.new("hall_tree", me))
        o.location, o.parent = (x, y, 0.5), root
    B = K.FB("hall_treelights", 4)
    pts = []
    for j in range(300):
        a, v = j * 0.27, j / 299
        rr = r0 * 0.95 * (1 - v) ** 0.95 + 0.12
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a), 2.3 + (h - 2.6) * v))
    K.bulbs_along(B, m, pts, 0.80, 0.14, 0, wire=False)
    balls = [K.flat("ball%d" % i, c, 0.12, 0.8, 0.55) for i, c in enumerate(("#c3202c", "#d9a441", "#2c62b0", "#e8e2d4"))]
    for i in range(80):
        v = r.random() ** 1.4 * 0.93
        a = r.uniform(0, 6.283)
        rr = r0 * 1.0 * (1 - v) ** 0.95 + 0.1
        c = Vector((x + rr * math.cos(a), y + rr * math.sin(a), 2.0 + (h - 2.6) * v))
        q = r.uniform(0.20, 0.32)
        B.grid(lambda u, w: c + q * Vector((math.cos(6.2832 * u) * math.sin(math.pi * w), math.sin(6.2832 * u) * math.sin(math.pi * w), math.cos(math.pi * w))), 18, 10, r.choice(balls), flip=True)
        B.tube([c + Vector((0, 0, q * 0.9)), c + Vector((0, 0, q * 1.25))], 0.06, m["gold"], 7)
    st = K.glow("fk_flamestar2", "#ffd257", 0.0 if lk.get("dark") == "black" else 8.0)
    c = Vector((x, y, h + 0.9))
    P = [(math.sin(math.pi * i / 5) * (1.0 if i % 2 == 0 else 0.42), math.cos(math.pi * i / 5) * (1.0 if i % 2 == 0 else 0.42)) for i in range(10)]
    V = [tuple(c + Vector((p[0], p[0], p[1])) * 1 if False else c + Vector((p[0] * 0.8, p[0] * 0.6, p[1]))) for p in P] + [tuple(c + Vector((-0.2, 0.27, 0))), tuple(c - Vector((-0.2, 0.27, 0)))]
    B.add(V, [(i, (i + 1) % 10, 10) for i in range(10)] + [((i + 1) % 10, i, 11) for i in range(10)], [[(0, 0)] * 3] * 20, st)
    for i in range(13):                                       # presents round the foot
        a = 6.2832 * i / 13 + r.uniform(-.15, .15)
        d = r.uniform(2.6, 3.9)
        s = Vector((r.uniform(1.0, 1.7), r.uniform(1.0, 1.6), r.uniform(0.7, 1.4)))
        yw = r.uniform(0, 90)
        B.push((x + d * math.cos(a), y + d * math.sin(a), 0), (0, 0, yw))
        c1, c2 = r.choice([(XP.paper_mat(), "g"), (m["gift1"], "g"), (m["gift2"], "r"), (m["gift3"], "g")])
        rb = m["gold"] if c2 == "g" else m["ribbon"]
        B.box((0, 0, s.z / 2), tuple(s), c1, ch=0.05)
        B.box((0, 0, s.z / 2), (s.x + 0.04, 0.2, s.z + 0.04), rb, ch=0.01)
        B.box((0, 0, s.z / 2), (0.2, s.y + 0.04, s.z + 0.04), rb, ch=0.01)
        K.bow(B, rb, (0, 0, s.z + 0.12), 0.5, r.uniform(0, 90))
        B.pop()
    B.tube([(x, y, 0.0), (x, y, 0.05), (x, y, 1.0), (x, y, 1.05)], [0.9, 1.0, 1.25, 1.1], m["runner"], 24)
    B.build(parent=root)
    if lk.get("dark") != "black":
        for dx, dy, dz, c, e in ((3.6, 4.4, 4.0, "#ff9c5a", 230), (-3.8, 4.2, 6.0, "#ffb05a", 230), (0, 4.6, 9.5, "#ff8c6a", 150)):
            K.lamp((x + dx, y + dy, dz), e * lk.get("tree_light", 1.0), c, 0.9, root)


def pic_mat(name, file, tint=None):
    m, nt, b = T._nt(name)
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(os.path.join(S.ROOT, "assets", "textures", "toon", file), check_existing=True)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], im.inputs[0])
    nt.links.new(im.outputs[0], b.inputs["Base Color"])
    T._set(b, Roughness=0.45, Specular_IOR_Level=0.4)
    return m


def build(rng, lk, **kw):
    m = hmats(lk)
    r = random.Random(6)
    turn = lk.get("turn", 0)
    dark = lk.get("dark")
    lit = not dark
    town = lk.get("town")
    top = bpy.data.objects.new("hall_root", None)
    S._link(top)
    m["candle"] = T.clay("mh_candle", "#f4e8cf", 0.5, 0.2)
    m["fluff"] = T.clay("mh_fluff", "#f2ece0", 0.95, 0.1, 0.1, bump=0.7, scale=16)
    m["sock2"] = K.film_mat("mh_sock2", "cloth", 1.5, "#1f6b46", 0.95, 1.2, bump=0.6, rough=0.95, spec=0.1)
    m["chair"] = K.film_mat("mh_chair", "cloth", 1.8, "#27506a", 0.9, 1.3, bump=0.6, rough=0.9, spec=0.15)
    m["rugb"] = K.film_mat("mh_rugb", "wallpaper", 3.4, "#24506e", 0.85, 1.5, bump=0.5, rough=1.0, spec=0.05)
    m["vase"] = K.flat("mh_vase", "#1f4f86", 0.15, 0.6)
    for i, c in enumerate(("#7a2f2f", "#2f4f6a", "#3f5a3a", "#8a6a34", "#54345a", "#2e2a28")):
        m["book%d" % i] = K.film_mat("mh_book%d" % i, "cloth", 1.0, c, 0.92, 1.1, bump=0.4, rough=0.7)
    m["gift1"], m["gift2"], m["gift3"] = T.clay("mh_g1", "#1f6b46", 0.35, 0, 0.5), T.clay("mh_g2", "#e9e1cf", 0.4, 0, 0.5), T.clay("mh_g3", "#2d5fae", 0.35, 0, 0.5)
    m["pic"], m["pic2"] = pic_mat("mh_pic", "portrait.jpg"), pic_mat("mh_pic2", "waffles.jpg")
    if dark == "black":
        m["pane"] = K.flat("mh_night", "#0b1626", 0.1, 0.8)
    else:
        m["pane"] = K.glow("mh_nightglow", "#16294a", 0.8)
    names = {0: (stairs_wall, 0), 90: (window_wall, 0), 180: (door_wall, 0), -90: (fire_wall, 0)}
    todo = [(door_wall, 0)] if town else [(stairs_wall, 0), (fire_wall, 90), (door_wall, 180), (window_wall, -90)]
    for fn, a in todo:                                        # each wall is built at the back, then swung to its place
        node = bpy.data.objects.new("wall_" + fn.__name__, None)
        S._link(node)
        node.parent = top
        node.rotation_euler = (0, 0, math.radians(a + turn if not town else 0))
        B = K.FB("hall_" + fn.__name__, 5)
        fn(B, m, lk, r, node, lit)
        cornice(B, m)
        B.build(parent=node)
    if town:                                                  # plain side walls
        for a in (90, -90):
            node = bpy.data.objects.new("side", None)
            S._link(node)
            node.rotation_euler = (0, 0, math.radians(a))
            B = K.FB("side")
            wall(B, m, -R, R, 0, H)
            panels(B, m, -R, R, -R, r)
            cornice(B, m)
            B.build(parent=node)
    B = K.FB("hall_shell", 3)
    n = 26
    for i in range(n):                                        # polished floor boards
        y = -R + 2 * R * (i + 0.5) / n
        x = -R - r.uniform(0, 6)
        while x < R:
            L = r.uniform(6, 11)
            a, b = max(-R, x), min(R, x + L)
            if b - a > 0.05:
                B.box(((a + b) / 2, y, -0.15 + r.uniform(-.006, .006)), (b - a - 0.02, 2 * R / n - 0.022, 0.3), m["floor"], ch=0.015)
            x += L
    B.box((0, 0, H + 0.2), (2 * R + 1, 2 * R + 1, 0.4), m["ceil"], ch=0)
    for q in (-11.3, -3.8, 3.8, 11.3):                        # coffered ceiling
        B.box((q, 0, H - 0.3), (0.8, 2 * R, 0.8), m["oak"], ch=0.08)
        B.box((0, q, H - 0.35), (2 * R, 0.8, 0.8), m["oak"], ch=0.08)
    B.build(parent=top if not town else None)
    if not town:
        c = Vector((0.5, 1.6, 0)) if turn in (0,) else Vector((0.0, -2.0, 0))
        G = K.FB("hall_rug")                                  # big round-cornered rug in the middle (not in the door view: trampoline there)
        if turn in (0, -90, 90):
            for k, (w, d, mat) in enumerate(((13, 9.4, m["rgold"]), (12.4, 8.8, m["runner"]), (10.8, 7.2, m["rgold"]), (10.5, 6.9, m["rugb"]))):
                G.grid(lambda u, v, w=w, d=d, k=k: (c.x + (u - .5) * w, c.y + (v - .5) * d, 0.02 + 0.012 * k), 12, 10, mat, lambda u, v, w=w, d=d: (u * w, v * d))
            G.build()
        q = math.radians(turn)
        tx, ty = 10.4, -8.4
        node = bpy.data.objects.new("treenode", None)
        S._link(node)
        node.parent = top
        top.rotation_euler = (0, 0, 0)
        node.rotation_euler = (0, 0, q)
        tree(m, lk, r, node, tx, ty)
    # light
    f = lk.get("fill") or {}
    if lit:
        for x, y, z, e in ((-8, 7, 13.5, 1.0), (8, 9, 12.0, 1.0), (0, -5, 15.5, 0.7)):
            K.lamp((x, y, z), 4200.0 * e * f.get("k", 1.0), f.get("color", "#ffe0c0"), 2.4)
    else:
        k = 0.45 if dark == "black" else 1.0
        for x, y, z, e in ((-9, 9, 12.5, 1.0), (9, 11, 9.0, 0.7)):
            K.lamp((x, y, z), 1500.0 * e * k * f.get("k", 1.0), f.get("color", "#6f93dc"), 2.6)
    # outside the windows: snow, pines
    if turn in (0, 90, 180) and not town:
        z0 = -0.35 if turn == 180 else -1.5
        K.terrain("hall_snow", lambda x, y: z0 + 0.6 * noise.noise((x * .1, y * .1, 1)) + 0.10 * max(0, -y - 40), -90, -170, 90, -R - 1.2, 4.0, m["snow"])
        pines = [K.pine_mesh(s, h, w, K.pine_mat(), m["bark"]) for s, h, w in ((1, 40, 8.4), (2, 33, 7.6), (3, 46, 8.8))]
        rr = random.Random(3)
        sp = []
        for _ in range(500):
            x, y = rr.uniform(-80, 80), rr.uniform(-150, -40)
            if all((x - a) ** 2 + (y - b) ** 2 > 60 for a, b, _z in sp):
                sp.append((x, y, z0 + 0.10 * max(0, -y - 40) - 0.5))
        K.scatter(pines, sp, rr, (0.8, 1.2))
        K.snowfall(700, (30, 22, 24), (0, -R - 13.0, 0))
        K.lamp((0, -R - 8, 10), 2600.0, "#9fbcf2", 2.0)
        if turn == 180:
            SM.garden_path(m) if hasattr(SM, "garden_path") else None
