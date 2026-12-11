"""ashgate_aerial: the whole city of Ashgate from the outside (saved set; metadata in ashgate_aerial.json).

A round city on a rocky plateau: a ring wall with square towers and a gate on the +y side, hundreds of white
houses with red, blue, purple and pink pointed roofs packed inside, a green hill in the middle crowned by a white
castle with blue spires, a faint glowing blue dome over all of it, forest and green hills outside.
Shoot it with a beat "frames": [{"name": "city", "pos": [0, 0, 20], "size": [270, 270, 60]}] and a shot
{"on": "prop:city", "size": "wide", "height": "high"}. Looks: day (default), aerial_night (windows lit),
aerial_out (every light off, dome dark).
"""
import math

import bmesh
import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane

R_WALL = 120.0
Z0 = 7.0                      # the plateau top


def _dome(radius, lk):
    if lk.get("lights_out"):
        return
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=radius)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context="VERTS")
    me = bpy.data.meshes.new("ag_dome")
    bm.to_mesh(me)
    bm.free()
    strength = 0.35 if lk.get("night") else 0.6
    me.materials.append(emit_mat("ag_dome", "#7dd3fc", strength, alpha=0.13))
    ob = bpy.data.objects.new("ag_dome", me)
    ob.location = (0, 0, Z0)
    ob.visible_shadow = False
    S._link(ob)
    rim = bpy.data.meshes.new("ag_dome_rim")                      # a brighter band where it meets the wall
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=radius * 1.002)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01 or v.co.z > radius * 0.12], context="VERTS")
    bm.to_mesh(rim)
    bm.free()
    rim.materials.append(emit_mat("ag_dome_rim", "#a5f3fc", strength * 1.6, alpha=0.25))
    ob = bpy.data.objects.new("ag_dome_rim", rim)
    ob.location = (0, 0, Z0)
    ob.visible_shadow = False
    S._link(ob)


def build(rng, lk):
    night = bool(lk.get("night"))
    out = bool(lk.get("lights_out"))
    grass = _noise_mat("aa_field", "#5f9e45", "#76b553", scale=40.0, rough=0.9, bump=0.1)
    plane("aa_grass", -3000, -3000, 3000, 3000, 0.0, grass)
    rock = _noise_mat("aa_rock", "#9a8f80", "#b5aa98", scale=6.0, rough=0.9, bump=0.3)
    top = _noise_mat("aa_top", "#b8b2a6", "#c9c3b6", scale=30.0, rough=0.85, bump=0.1)
    wallm = mat("aa_wall", "#8f8a82", 0.85)
    cap = mat("aa_cap", "#6f6a63", 0.85)
    white = mat("aa_white", "#f3f0ea", 0.7)
    cream = mat("aa_cream", "#e9dcc6", 0.75)
    roofs = [mat("aa_roof_red", "#c2414b", 0.6), mat("aa_roof_blue", "#3b5bb5", 0.6),
             mat("aa_roof_purple", "#7c4dbd", 0.6), mat("aa_roof_pink", "#e06c9f", 0.6),
             mat("aa_roof_navy", "#2c3e7a", 0.6)]
    spire = mat("aa_spire", "#5b7fd6", 0.4)
    hillm = mat("aa_hill", "#4f8f4a", 0.9)
    leaf = [mat("aa_leaf1", "#3f8f3a", 0.85), mat("aa_leaf2", "#57a845", 0.85)]
    trunk = mat("aa_trunk", "#6b4a2c", 0.8)
    if night and not out:
        win = emit_mat("aa_window", "#ffd28a", 3.0)
    else:
        win = mat("aa_window_off", "#2a3550", 0.5)

    B = Batch("aa_plateau")
    B.cone((0, 0, 0), R_WALL + 10, R_WALL + 5, Z0, rock, 56, 0.0)            # rocky cliff
    B.cone((0, 0, Z0 - 0.05), R_WALL + 5, R_WALL + 5, 0.1, top, 56, 0.0)
    B.build()

    W = Batch("aa_wall")
    n = 72
    for i in range(n):                                                     # ring wall, gate gap on +y
        a = 2 * math.pi * (i + 0.5) / n
        x, y = R_WALL * math.cos(a), R_WALL * math.sin(a)
        seg = 2 * math.pi * R_WALL / n + 0.4
        yaw = math.degrees(a) + 90
        gate = abs(math.degrees(a) - 90) < 4
        if gate:
            W.box((x, y, Z0 + 11), (seg, 4.0, 4.0), wallm, yaw)
            W.box((x * 1.02, y * 1.02, Z0 + 4.5), (seg * 0.7, 0.6, 9.0), mat("aa_gate", "#5b3a29", 0.7), yaw)
        else:
            W.box((x, y, Z0 + 6.5), (seg, 4.0, 13.0), wallm, yaw)
        for k in (-1, 1):                                                  # crenels
            W.box((x + k * 1.2 * math.cos(a + math.pi / 2), y + k * 1.2 * math.sin(a + math.pi / 2), Z0 + 13.8),
                  (1.6, 4.2, 1.6), cap, yaw)
        if i % 6 == 0:                                                     # square towers
            W.box((x, y, Z0 + 8.5), (7.5, 7.5, 17.0), wallm, yaw)
            W.box((x, y, Z0 + 17.4), (8.5, 8.5, 1.2), cap, yaw)
    W.build()

    H = Batch("aa_town")                                                   # packed houses
    for ring_r in range(36, int(R_WALL) - 6, 7):
        count = int(2 * math.pi * ring_r / 7.5)
        off = rng.uniform(0, 1)
        for j in range(count):
            a = 2 * math.pi * (j + off) / count + rng.uniform(-0.02, 0.02)
            r = ring_r + rng.uniform(-1.5, 1.5)
            x, y = r * math.cos(a), r * math.sin(a)
            if abs(math.degrees(math.atan2(y, x)) - 90) < 3.5:              # main street to the gate
                continue
            w, d = rng.uniform(4.5, 6.5), rng.uniform(4.5, 6.5)
            h = rng.uniform(4.0, 9.0) * (1.0 + 0.4 * (1 - ring_r / R_WALL))
            yaw = math.degrees(a)
            H.box((x, y, Z0 + h / 2), (w, d, h), white if rng.random() < 0.6 else cream, yaw)
            H.cone((x, y, Z0 + h), max(w, d) * 0.78, 0.0, rng.uniform(3.0, 5.0), roofs[rng.randrange(len(roofs))],
                   4, math.radians(yaw + 45))
            for k in range(2):
                ca, sa = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
                H.box((x + ca * (w / 2 + 0.05), y + sa * (w / 2 + 0.05), Z0 + h * (0.35 + 0.35 * k)),
                      (0.12, 1.2, 1.0), win, yaw)
    H.build()

    C = Batch("aa_castle")                                                 # the hill and the white castle
    HH, K = 30.0, 1.7
    C.cone((0, 0, Z0), 36.0, 15.0, HH, hillm, 24, 0.0)
    for i in range(40):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(17, 34)
        z = Z0 + HH * (36 - r) / 21.0
        C.box((r * math.cos(a), r * math.sin(a), z + 1.5), (5.0, 5.0, 4.5), leaf[i % 2])
    cz = Z0 + HH
    C.box((0, 0, cz + 6 * K), (26 * K * 0.6, 18 * K * 0.6, 12 * K), white)
    C.box((0, 0, cz + 12.6 * K), (27 * K * 0.6, 19 * K * 0.6, 1.2 * K), cap)
    C.box((0, -2, cz + 18 * K), (12 * K * 0.6, 10 * K * 0.6, 12 * K), white)
    for (x, y, h, r) in ((-9, -6, 26, 2.6), (9, -6, 26, 2.6), (-9, 6, 22, 2.4), (9, 6, 22, 2.4),
                         (0, -2, 42, 3.4), (-5, 4, 32, 2.0), (5, 4, 32, 2.0)):
        x, y, h, r = x * K * 0.75, y * K * 0.75, h * K, r * K
        C.cone((x, y, cz), r, r, h, white, 12, 0.0)
        C.cone((x, y, cz + h), r * 1.25, 0.0, r * 2.6, spire, 12, 0.0)
        for k in range(3):
            zz = cz + h * (0.45 + 0.17 * k)
            C.box((x, y + r + 0.05, zz), (0.9 * K, 0.1, 1.4 * K), win)
    for k in range(-4, 5):
        C.box((k * 2.6 * K * 0.6, 18 * K * 0.3 + 0.05, cz + 7 * K), (1.0 * K, 0.1, 2.0 * K), win)
    C.build()
    _dome(R_WALL + 12, lk)

    T = Batch("aa_forest")                                                 # forest and hills outside
    for i in range(420):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(R_WALL + 14, 420)
        x, y = r * math.cos(a), r * math.sin(a)
        if y > 0 and abs(x) < 70 + 0.3 * y:                                  # keep the camera side open
            continue
        s = rng.uniform(1.5, 3.2)
        T.box((x, y, 1.5 * s), (0.9 * s, 0.9 * s, 3 * s), trunk)
        T.box((x, y, 4.2 * s), (4.2 * s, 4.2 * s, 3.4 * s), leaf[i % 2])
    for (x, y, r, h) in ((-900, -1300, 420, 150), (-100, -1500, 500, 190), (800, -1250, 420, 160),
                         (1400, -600, 360, 120), (-1400, -500, 380, 120)):
        T.cone((x, y, 0), r, r * 0.3, h, mat("aa_far", "#5d8fb0", 0.9) if r > 250 else hillm, 10, 0.3)
    T.build()
