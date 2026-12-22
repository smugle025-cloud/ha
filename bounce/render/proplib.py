"""Prop library (Blender side): chunky, bevelled, Roblox-style props built from code. Sizes and hand grips:
core/propinfo.py. Every builder makes its parts around a root empty: base at z = 0, front facing +y, 1 unit = 1 stud.

    root = build("cookie_jar")            # -> empty with the parts parented to it
"""
import math
import random

import bmesh
import bpy

import sets as S

_MATS = {}


def _m(color, rough=0.5, emit=0.0, spec=0.35):
    key = (color, rough, emit)
    if key not in _MATS:
        _MATS[key] = S.mat("prop_%s" % color.strip("#"), color, rough, emit, spec)
    return _MATS[key]


class Kit:
    def __init__(self, name):
        self.root = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.name = name

    def _ob(self, bm, color, loc, rot, rough, emit, bevel, smooth):
        me = bpy.data.meshes.new(self.name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        me.materials.append(_m(color, rough, emit))
        ob = bpy.data.objects.new(self.name + "_part", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = self.root
        ob.location = loc
        ob.rotation_euler = tuple(math.radians(a) for a in rot)
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 2
            md.limit_method = "ANGLE"
        return ob

    def box(self, size, loc, color, rot=(0, 0, 0), rough=0.5, emit=0.0, bevel=0.05):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=size, verts=bm.verts)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, min(size) * 0.3), False)

    def cyl(self, r, h, loc, color, rot=(0, 0, 0), r2=None, sides=24, rough=0.5, emit=0.0, bevel=0.03):
        """Cylinder / frustum centred on loc (axis = local z before rot)."""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=sides, radius1=r,
                              radius2=r if r2 is None else r2, depth=h)
        return self._ob(bm, color, loc, rot, rough, emit, min(bevel, h * 0.3, r * 0.3), True)

    def torus(self, R, r, loc, color, rot=(0, 0, 0), seg=28, ring=10, rough=0.6, emit=0.0):
        bm = bmesh.new()
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            row = []
            for j in range(ring):
                b = 2 * math.pi * j / ring
                x = (R + r * math.cos(b)) * math.cos(a)
                y = (R + r * math.cos(b)) * math.sin(a)
                z = r * math.sin(b)
                row.append(bm.verts.new((x, y, z)))
            rows.append(row)
        for i in range(seg):
            for j in range(ring):
                a, b = rows[i][j], rows[(i + 1) % seg][j]
                c, d = rows[(i + 1) % seg][(j + 1) % ring], rows[i][(j + 1) % ring]
                bm.faces.new((a, b, c, d))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, True)

    def star(self, R, depth, loc, color, rot=(0, 0, 0), inner=0.45, points=5, rough=0.4, emit=0.0):
        """A solid star (points up), flat in the x-z plane and depth thick along y."""
        bm = bmesh.new()
        rings = []
        for y in (-depth / 2, depth / 2):
            ring = []
            for i in range(points * 2):
                a = math.pi / 2 + math.pi * i / points
                r = R if i % 2 == 0 else R * inner
                ring.append(bm.verts.new((r * math.cos(a), y, r * math.sin(a))))
            rings.append(ring)
        cf, cb = bm.verts.new((0, -depth / 2, 0)), bm.verts.new((0, depth / 2, 0))
        n = points * 2
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((cf, rings[0][j], rings[0][i]))
            bm.faces.new((cb, rings[1][i], rings[1][j]))
            bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
        return self._ob(bm, color, loc, rot, rough, emit, 0.0, False)

    def sphere(self, r, loc, color, scale=(1, 1, 1), rough=0.5, emit=0.0):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r)
        bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
        return self._ob(bm, color, loc, (0, 0, 0), rough, emit, 0.0, True)


# ------------------------------------------------------------------ hand props

def controller(k):
    k.box((1.1, 0.55, 0.32), (0, 0, 0.16), "#2b2f3a", bevel=0.12)
    for sx in (-1, 1):
        k.box((0.36, 0.5, 0.36), (sx * 0.52, -0.15, 0.16), "#2b2f3a", rot=(0, 0, sx * 18), bevel=0.14)
    k.cyl(0.11, 0.12, (-0.28, 0.08, 0.36), "#111318")                           # sticks
    k.cyl(0.11, 0.12, (0.12, -0.1, 0.36), "#111318")
    for (x, y, c) in ((0.38, 0.14, "#ef4444"), (0.48, 0.04, "#3b82f6"), (0.28, 0.04, "#22c55e"), (0.38, -0.06, "#facc15")):
        k.cyl(0.05, 0.06, (x, y, 0.34), c, bevel=0.01)
    k.box((0.3, 0.12, 0.04), (0, 0.12, 0.33), "#60a5fa", emit=0.8, bevel=0.01)  # light bar


def mug(k):
    k.cyl(0.32, 0.8, (0, 0, 0.4), "#f8fafc", sides=24)
    k.cyl(0.27, 0.05, (0, 0, 0.78), "#5b3a1e", bevel=0.0)                       # coffee
    k.torus(0.2, 0.06, (0.36, 0, 0.42), "#f8fafc", rot=(90, 0, 0))
    k.cyl(0.325, 0.12, (0, 0, 0.5), "#ef4444", bevel=0.01)                      # stripe


def knife(k):
    k.box((0.16, 0.8, 0.12), (0, -0.55, 0.06), "#3a2416", bevel=0.05)            # handle
    k.box((0.2, 0.08, 0.16), (0, -0.13, 0.06), "#9ca3af", bevel=0.02)            # bolster
    k.box((0.22, 1.05, 0.03), (0, 0.45, 0.06), "#e5e7eb", rough=0.2, bevel=0.01)  # blade
    k.box((0.12, 0.25, 0.03), (0.04, 0.95, 0.06), "#e5e7eb", rot=(0, 0, 20), rough=0.2, bevel=0.01)


def soda(k):
    k.cyl(0.26, 0.95, (0, 0, 0.475), "#dc2626", sides=24, rough=0.3)
    k.cyl(0.2, 0.05, (0, 0, 0.97), "#d1d5db", rough=0.25)
    k.cyl(0.265, 0.25, (0, 0, 0.55), "#f8fafc", bevel=0.0)                       # label band


def toothbrush(k):
    k.box((0.12, 1.2, 0.1), (0, 0, 0.05), "#38bdf8", bevel=0.04)
    k.box((0.16, 0.32, 0.12), (0, 0.55, 0.15), "#f8fafc", bevel=0.03)            # bristles
    k.box((0.14, 0.2, 0.05), (0, 0.6, 0.24), "#7dd3fc", bevel=0.02)             # toothpaste


def ticket(k):
    k.box((1.0, 0.03, 0.5), (0, 0, 0.25), "#fbbf24", bevel=0.01)
    k.box((0.04, 0.035, 0.5), (0.3, 0, 0.25), "#b45309", bevel=0.0)
    k.box((0.5, 0.035, 0.12), (-0.15, 0, 0.32), "#7c2d12", bevel=0.0)


def remote(k):
    k.box((0.36, 1.2, 0.16), (0, 0, 0.08), "#1f2937", bevel=0.08)
    k.cyl(0.07, 0.04, (0, 0.42, 0.17), "#ef4444", bevel=0.01)
    for i in range(3):
        for j in range(2):
            k.box((0.08, 0.08, 0.03), (-0.07 + j * 0.14, 0.1 - i * 0.16, 0.17), "#9ca3af", bevel=0.01)


def remote_floor(k):
    remote(k)


def cookie(k):
    k.cyl(0.28, 0.12, (0, 0, 0.06), "#c98a4b", sides=20, bevel=0.04)
    rng = random.Random(3)
    for _ in range(5):
        k.box((0.06, 0.06, 0.04), (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.13), "#3b2314", bevel=0.01)


def pizza_slice(k):
    me = bmesh.new()
    v = [me.verts.new(p) for p in ((-0.5, 0.7, 0), (0.5, 0.7, 0), (0, -0.7, 0))]
    me.faces.new(v)
    ret = bmesh.ops.extrude_face_region(me, geom=me.faces[:])
    for vv in [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]:
        vv.co.z = 0.08
    k._ob(me, "#f59e0b", (0, 0, 0), (0, 0, 0), 0.6, 0.0, 0.02, False)
    k.box((1.0, 0.18, 0.14), (0, 0.66, 0.07), "#d97706", bevel=0.06)             # crust
    for (x, y) in ((-0.15, 0.3), (0.15, 0.25), (0.0, -0.05), (0.05, 0.45)):
        k.cyl(0.09, 0.03, (x, y, 0.1), "#b91c1c", bevel=0.0)                     # pepperoni


def homework(k):
    k.box((1.3, 1.7, 0.08), (0, 0, 0.04), "#2563eb", bevel=0.03)                 # notebook cover
    k.box((1.2, 1.6, 0.04), (0.02, 0, 0.09), "#f8fafc", bevel=0.01)
    for i in range(6):
        k.box((1.0, 0.025, 0.005), (0.05, 0.6 - i * 0.22, 0.112), "#93c5fd", bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.3, -0.1, 0.16), "#facc15", rot=(0, 0, 30), bevel=0.02)  # pencil


def homework_desk(k):
    for i, (dx, dy, r) in enumerate(((0, 0, 0), (0.25, 0.1, 12), (-0.3, -0.05, -9))):
        k.box((1.2, 1.55, 0.02), (dx, dy, 0.012 + i * 0.022), "#f8fafc", rot=(0, 0, r), bevel=0.0)
    k.box((0.08, 0.9, 0.08), (0.5, 0.2, 0.1), "#facc15", rot=(0, 0, 30), bevel=0.02)


# ------------------------------------------------------------------ table / floor props

def lamp(k):
    k.cyl(0.55, 0.15, (0, 0, 0.075), "#374151", bevel=0.05)
    k.cyl(0.08, 2.2, (0, 0, 1.25), "#9ca3af")
    k.cyl(0.65, 0.8, (0, 0, 2.7), "#fde68a", r2=0.38, rough=0.8, emit=0.6)
    k.sphere(0.2, (0, 0, 2.45), "#fff7d6", emit=2.0)


def lamp_broken(k):
    k.cyl(0.55, 0.15, (-0.6, 0.2, 0.075), "#374151", bevel=0.05)                  # base on its side
    k.cyl(0.08, 2.0, (0.2, -0.1, 0.12), "#9ca3af", rot=(0, 90, 25))               # pole lying down
    k.cyl(0.65, 0.8, (1.2, -0.4, 0.45), "#fde68a", r2=0.38, rot=(80, 0, 40), rough=0.8)   # shade tipped over
    rng = random.Random(7)
    for _ in range(6):                                                             # bulb glass shards
        s = rng.uniform(0.1, 0.22)
        k.box((s, s * 0.7, 0.03), (rng.uniform(-1.2, 1.4), rng.uniform(-1.0, 1.0), 0.02), "#e0f2fe",
              rot=(0, 0, rng.uniform(0, 90)), rough=0.15, bevel=0.0)


def mud(k):
    k.cyl(1.4, 0.04, (0, 0, 0.02), "#5b3a1e", sides=14, rough=0.9, bevel=0.0)
    k.cyl(0.8, 0.045, (1.2, 0.6, 0.022), "#4a2e17", sides=11, rough=0.9, bevel=0.0)
    for i in range(4):                                                              # muddy footprints leading off
        side = 0.35 if i % 2 else -0.35
        k.box((0.45, 0.75, 0.02), (1.6 + i * 0.75, -0.6 + side * 0.3, 0.012), "#5b3a1e", rot=(0, 0, -70), rough=0.9,
              bevel=0.0)


def cookie_jar(k):
    k.cyl(0.6, 1.2, (0, 0, 0.6), "#bfe3f5", rough=0.15, sides=28)                  # glass
    k.cyl(0.66, 0.2, (0, 0, 1.3), "#b45309", sides=28)                             # lid
    k.sphere(0.16, (0, 0, 1.48), "#92400e")
    k.box((0.7, 0.04, 0.35), (0, 0.6, 0.65), "#fef3c7", bevel=0.02)                # label
    k.box((0.5, 0.045, 0.08), (0, 0.61, 0.7), "#b45309", bevel=0.0)


def plates_broken(k):
    rng = random.Random(11)
    for _ in range(9):
        s = rng.uniform(0.3, 0.7)
        x, y = rng.uniform(-1.4, 1.4), rng.uniform(-1.1, 1.1)
        k.box((s, s * 0.6, 0.05), (x, y, 0.03), "#f8fafc", rot=(rng.uniform(-8, 8), 0, rng.uniform(0, 180)), rough=0.7,
              bevel=0.01)
        k.box((s * 0.9, 0.04, 0.055), (x, y + s * 0.25, 0.035), "#2563eb", rot=(0, 0, rng.uniform(0, 180)), bevel=0.0)
    k.cyl(0.5, 0.06, (1.0, -0.8, 0.03), "#f8fafc", r2=0.4, rough=0.7)               # one plate still whole


def tray(k):
    k.box((1.8, 1.3, 0.1), (0, 0, 0.05), "#ff7a59", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.08, 1.3, 0.16), (sx * 0.86, 0, 0.12), "#e8663f", bevel=0.03)
    k.cyl(0.35, 0.08, (-0.45, 0.15, 0.14), "#f8fafc", rough=0.6)                     # plate
    k.sphere(0.24, (-0.45, 0.15, 0.24), "#fbbf24", scale=(1, 1, 0.5))               # mac and cheese
    k.box((0.55, 0.4, 0.22), (0.35, 0.25, 0.21), "#7cb342", bevel=0.06)              # salad cup
    k.box((0.3, 0.3, 0.45), (0.45, -0.35, 0.32), "#f8fafc", bevel=0.05)              # milk carton
    k.box((0.31, 0.31, 0.12), (0.45, -0.35, 0.4), "#3b82f6", bevel=0.02)
    k.box((0.5, 0.35, 0.1), (-0.3, -0.35, 0.15), "#c98a4b", bevel=0.04)              # cookie


def plate_stack(k):
    for i in range(5):
        k.cyl(0.75, 0.08, (0, 0, 0.05 + i * 0.1), "#f8fafc", r2=0.65, rough=0.7)
        k.cyl(0.76, 0.02, (0, 0, 0.08 + i * 0.1), "#60a5fa", bevel=0.0)


def pizza_box(k):
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)  # open lid
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    k.cyl(1.05, 0.08, (0, 0, 0.34), "#d97706")
    k.cyl(0.95, 0.06, (0, 0, 0.39), "#f59e0b")
    for a in range(8):
        r = 0.55 if a % 2 else 0.3
        k.cyl(0.13, 0.04, (r * math.cos(a), r * math.sin(a), 0.43), "#b91c1c", bevel=0.0)


def nest(k):
    for i in range(3):
        k.torus(0.7 - i * 0.05, 0.16, (0, 0, 0.18 + i * 0.13), ("#7a5230", "#8b6238", "#6b4423")[i])
    k.cyl(0.62, 0.12, (0, 0, 0.12), "#6b4423")
    for (x, y) in ((-0.18, 0.1), (0.15, 0.12), (0.0, -0.18)):
        k.sphere(0.17, (x, y, 0.32), "#bfdbfe", scale=(1, 1, 1.3))                   # eggs


def night_light(k):
    k.box((0.5, 0.15, 0.5), (0, 0, 0.25), "#f8fafc", bevel=0.06)
    k.sphere(0.2, (0, 0.1, 0.3), "#fff3a0", scale=(1, 0.6, 1), emit=4.0)


def console(k):
    k.box((3.0, 1.4, 1.2), (0, 0, 0.6), "#8b5a2b", rough=0.7)                    # TV stand
    k.box((2.8, 0.25, 1.6), (0, -0.2, 2.0), "#111318", rough=0.3, bevel=0.06)     # TV
    k.box((2.5, 0.05, 1.35), (0, -0.06, 2.0), "#38bdf8", emit=1.2, bevel=0.0)     # game on screen
    k.box((1.6, 0.06, 0.35), (0, -0.04, 2.25), "#22c55e", emit=1.4, bevel=0.0)
    k.box((0.9, 0.8, 0.25), (0.6, 0.1, 1.33), "#f8fafc", bevel=0.06)              # console


def skateboard(k):
    k.box((0.8, 2.6, 0.08), (0, 0, 0.36), "#7c3aed", bevel=0.04)
    k.box((0.78, 2.4, 0.01), (0, 0, 0.405), "#1f2937", bevel=0.0)                 # grip tape
    for y in (-0.85, 0.85):
        k.box((0.6, 0.12, 0.12), (0, y, 0.26), "#9ca3af", bevel=0.02)
        for x in (-0.33, 0.33):
            k.cyl(0.12, 0.12, (x, y, 0.13), "#facc15", rot=(0, 90, 0))


def bike(k):
    for y in (-1.6, 1.6):
        k.torus(0.8, 0.12, (0, y, 0.92), "#111318", rot=(0, 90, 0))
        k.cyl(0.08, 0.2, (0, y, 0.92), "#9ca3af", rot=(0, 90, 0))
        for a in range(0, 180, 45):                                                   # spokes
            k.box((0.03, 1.5, 0.03), (0, y, 0.92), "#d1d5db", rot=(a, 0, 0), bevel=0.0)
    col = "#ef4444"
    k.box((0.14, 2.1, 0.14), (0, 0.1, 1.75), col, rot=(-8, 0, 0), bevel=0.05)        # top tube
    k.box((0.14, 1.8, 0.14), (0, -0.6, 1.25), col, rot=(38, 0, 0), bevel=0.05)        # down tube
    k.box((0.14, 0.14, 1.3), (0, -0.55, 1.55), col, rot=(-15, 0, 0), bevel=0.05)      # seat tube
    k.box((0.14, 0.14, 1.2), (0, 1.35, 1.45), col, rot=(18, 0, 0), bevel=0.05)        # fork
    k.box((0.4, 0.8, 0.14), (0, -0.75, 2.27), "#1f2937", bevel=0.06)                   # seat
    k.box((1.4, 0.12, 0.12), (0, 1.15, 2.2), "#1f2937", bevel=0.04)                    # handlebar
    k.cyl(0.18, 0.2, (0, -0.1, 0.92), "#9ca3af", rot=(0, 90, 0))                        # pedals hub


def swing_set(k):
    wood, rope = "#8b5a2b", "#d6c4a8"
    for x in (-4.8, 4.8):
        for dy in (-1.6, 1.6):
            k.box((0.35, 0.35, 7.3), (x, dy * 0.5, 3.4), wood, rot=(math.degrees(math.atan2(dy, 7.0)) * -1, 0, 0),
                  bevel=0.06)
    k.box((10.0, 0.4, 0.4), (0, 0, 6.9), wood, bevel=0.06)
    for x in (-2.2, 2.2):
        for dx in (-0.55, 0.55):
            k.cyl(0.05, 5.2, (x + dx, 0, 4.25), rope, sides=8)
        k.box((1.4, 0.6, 0.12), (x, 0, 1.6), "#ef4444" if x < 0 else "#3b82f6", bevel=0.04)   # seats


def bleachers(k):
    for i in range(4):
        z = 0.9 + i * 1.0
        y = 2.0 - i * 1.3
        k.box((12.0, 1.0, 0.18), (0, y, z), "#cbd5e1", rough=0.3, bevel=0.03)              # bench plank
        k.box((12.0, 0.12, z - 0.1), (0, y + 0.55, (z - 0.1) / 2), "#64748b", bevel=0.0)      # riser
    for x in (-5.8, -2, 2, 5.8):
        k.box((0.2, 5.4, 0.2), (x, 0.0, 2.2), "#475569", rot=(-37, 0, 0), bevel=0.03)


def stairs(k):
    for i in range(6):
        k.box((5.0, 1.0, 0.5 * (i + 1)), (0, 2.5 - i * 1.0, 0.25 * (i + 1)), "#d6d3d1", rough=0.8, bevel=0.04)
    for x in (-2.6, 2.6):
        k.box((0.15, 6.4, 0.15), (x, 0, 3.4), "#9ca3af", rot=(-26, 0, 0), bevel=0.04)       # rails
        for i in range(4):
            k.box((0.12, 0.12, 1.2), (x, 2.2 - i * 1.6, 0.5 * (2 + i * 1.6) + 0.6), "#9ca3af", bevel=0.03)


# ------------------------------------------------------------------ cooties props (2026-11-19)

def marker(k):
    # chunky cartoon marker (about 1.7x real size, so it reads in a medium shot)
    k.cyl(0.24, 1.9, (0, 0, 0.95), "#f8fafc", sides=16, bevel=0.05)                    # barrel
    k.cyl(0.26, 0.7, (0, 0, 2.15), "#16a34a", sides=16, bevel=0.05)                     # cap
    k.cyl(0.25, 0.3, (0, 0, 0.6), "#16a34a", sides=16, bevel=0.03)                      # colour band
    k.cyl(0.11, 0.24, (0, 0, 2.62), "#16a34a", r2=0.04, sides=12, bevel=0.0)            # nib


def pool_noodle(k):
    k.cyl(0.32, 5.0, (0, 1.9, 0.32), "#f472b6", rot=(90, 0, 0), sides=10, rough=0.7, bevel=0.06)
    k.cyl(0.12, 5.02, (0, 1.9, 0.32), "#be185d", rot=(90, 0, 0), sides=10, bevel=0.0)   # hollow core


def oven_mitt(k):
    k.box((0.75, 0.6, 1.0), (0, 0, 0.5), "#ef4444", rough=0.9, bevel=0.22)
    k.box((0.3, 0.45, 0.55), (0.42, 0.05, 0.62), "#ef4444", rot=(0, 25, 0), rough=0.9, bevel=0.12)  # thumb
    k.box((0.8, 0.65, 0.25), (0, 0, 0.05), "#fde68a", rough=0.9, bevel=0.08)            # cuff


def mailbag(k):
    k.box((1.5, 0.6, 1.2), (0, 0, 0.6), "#1e3a8a", rough=0.8, bevel=0.15)
    k.box((1.52, 0.62, 0.45), (0, 0.02, 1.0), "#1e40af", rough=0.8, bevel=0.1)          # flap
    for i, c in enumerate(("#f8fafc", "#fde68a", "#f8fafc")):                            # letters poking out
        k.box((0.5, 0.06, 0.4), (-0.4 + i * 0.4, -0.1, 1.3), c, rot=(0, 0, 6 - i * 6), bevel=0.01)


def microphone(k):
    k.cyl(0.6, 0.12, (0, 0, 0.06), "#1f2937", sides=20)
    k.cyl(0.07, 4.2, (0, 0, 2.15), "#4b5563", sides=10, bevel=0.0)
    k.cyl(0.12, 0.6, (0, 0.1, 4.35), "#111827", rot=(-25, 0, 0), sides=12)
    k.sphere(0.2, (0, 0.25, 4.65), "#9ca3af", rough=0.3)


def soccer_ball(k):
    k.sphere(0.65, (0, 0, 0.65), "#f8fafc", rough=0.4)
    for i in range(12):                                   # small dark patches spread over the whole ball
        th = math.acos(1 - 2 * (i + 0.5) / 12)
        ph = math.pi * (1 + 5 ** 0.5) * i
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        k.sphere(0.13, (0.6 * x, 0.6 * y, 0.65 + 0.6 * z), "#111827", rough=0.4)


def cereal_bowl(k):
    k.cyl(0.65, 0.5, (0, 0, 0.25), "#60a5fa", r2=0.8, sides=24, bevel=0.04)
    k.cyl(0.72, 0.06, (0, 0, 0.47), "#fef3c7", sides=24, bevel=0.0)                     # milk
    for i in range(9):
        a = i * 0.7
        k.torus(0.1, 0.04, (math.cos(a) * 0.4 * (i % 3) / 2, math.sin(a) * 0.4 * (i % 3) / 2, 0.52),
                ("#f59e0b", "#ef4444", "#22c55e")[i % 3], seg=10, ring=6)
    k.box((0.12, 1.1, 0.06), (0.35, 0.2, 0.62), "#d1d5db", rot=(20, 0, 30), rough=0.25, bevel=0.02)  # spoon


def wedding_arch(k):
    for x in (-3.4, 3.4):
        k.box((0.4, 0.4, 6.0), (x, 0, 3.0), "#f8fafc", bevel=0.08)
    for i in range(9):                                                                   # arched top
        a = math.radians(180 * i / 8)
        k.box((0.5, 0.5, 0.9), (-3.4 * math.cos(a), 0, 6.0 + 1.6 * math.sin(a)), "#f8fafc", rot=(0, -90 + 180 * i / 8, 0), bevel=0.08)
    for i in range(14):                                                                  # flowers
        a = math.radians(180 * i / 13)
        k.sphere(0.32, (-3.4 * math.cos(a), 0.25, 6.0 + 1.6 * math.sin(a)), ("#f9a8d4", "#fde68a", "#f8fafc")[i % 3])
    for x in (-3.4, 3.4):
        for j in range(4):
            k.sphere(0.28, (x, 0.25, 1.2 + j * 1.3), ("#f9a8d4", "#86efac")[j % 2])


def rocking_chair(k):
    wood = "#92400e"
    for x in (-0.9, 0.9):
        k.box((0.2, 2.6, 0.2), (x, 0, 0.15), wood, rot=(0, 0, 0), bevel=0.06)           # rockers
        k.box((0.2, 0.2, 1.4), (x, 0.8, 0.85), wood, bevel=0.05)
        k.box((0.2, 0.2, 3.4), (x, -0.8, 1.9), wood, rot=(-8, 0, 0), bevel=0.05)
        k.box((0.18, 1.6, 0.18), (x, 0.05, 2.3), wood, bevel=0.05)                     # arms
    k.box((2.0, 1.8, 0.25), (0, 0, 1.55), wood, bevel=0.06)                             # seat
    k.box((1.6, 0.18, 2.0), (0, -0.85, 2.9), wood, rot=(-8, 0, 0), bevel=0.06)          # back
    k.box((1.7, 1.5, 0.2), (0, 0.05, 1.75), "#dc2626", rough=0.9, bevel=0.08)           # cushion


def shelf_photo(k):
    k.box((3.0, 0.9, 0.18), (0, 0, 0), "#a16207", bevel=0.04)
    k.box((1.0, 0.12, 1.2), (-0.6, 0.0, 0.7), "#78350f", rot=(-8, 0, 0), bevel=0.04)    # frame
    k.box((0.8, 0.04, 1.0), (-0.6, 0.07, 0.7), "#93c5fd", rot=(-8, 0, 0), bevel=0.0)    # photo
    k.box((0.3, 0.05, 0.45), (-0.6, 0.1, 0.6), "#ef4444", rot=(-8, 0, 0), bevel=0.0)    # kid in the photo
    k.box((0.22, 0.05, 0.22), (-0.6, 0.1, 0.92), "#facc15", rot=(-8, 0, 0), bevel=0.0)


def sandbox(k):
    for (sx, sy, x, y) in ((9.0, 0.6, 0, 3.9), (9.0, 0.6, 0, -3.9), (0.6, 8.4, 4.2, 0), (0.6, 8.4, -4.2, 0)):
        k.box((sx, sy, 0.9), (x, y, 0.45), "#a16207", rough=0.8, bevel=0.08)
    k.box((7.8, 7.2, 0.5), (0, 0, 0.3), "#f2d48a", rough=1.0, bevel=0.0)                # sand
    k.box((1.0, 1.0, 0.8), (-2.5, 1.5, 0.75), "#ef4444", rot=(0, 0, 20), bevel=0.12)    # toy bucket
    k.box((0.4, 1.2, 0.15), (2.0, -1.8, 0.6), "#3b82f6", rot=(10, 0, -30), bevel=0.05)  # spade
    for i in range(5):                                                                   # mounds
        k.sphere(0.9, (-2.6 + i * 1.3, -0.6 + (i % 2) * 1.4, 0.45), "#ebc877", scale=(1, 1, 0.45), rough=1.0)


def slide(k):
    k.box((3.0, 3.0, 0.3), (0, -3.0, 5.0), "#f59e0b", bevel=0.08)                       # deck
    for (x, y) in ((-1.4, -4.4), (1.4, -4.4), (-1.4, -1.6), (1.4, -1.6)):
        k.cyl(0.18, 5.0, (x, y, 2.5), "#2563eb", sides=12)
    for i in range(6):                                                                   # ladder
        k.box((2.0, 0.2, 0.2), (0, -4.6, 0.8 * (i + 1)), "#2563eb", bevel=0.05)
    k.box((2.4, 8.0, 0.25), (0, 2.4, 2.6), "#ef4444", rot=(-35, 0, 0), bevel=0.06)       # chute
    for x in (-1.25, 1.25):
        k.box((0.18, 8.0, 0.6), (x, 2.4, 2.9), "#dc2626", rot=(-35, 0, 0), bevel=0.05)
    for x in (-1.4, 1.4):
        k.box((0.15, 3.0, 0.15), (x, -3.0, 6.2), "#2563eb", bevel=0.04)                 # rails


def jungle_gym(k):
    blue, yel = "#2563eb", "#facc15"
    for x in (-3.0, 0.0, 3.0):
        for y in (-1.5, 1.5):
            k.cyl(0.14, 5.0, (x, y, 2.5), blue, sides=10)
    for z in (1.6, 3.2, 4.8):
        for y in (-1.5, 1.5):
            k.cyl(0.11, 6.0, (0, y, z), yel, rot=(0, 90, 0), sides=10)
        for x in (-3.0, 0.0, 3.0):
            k.cyl(0.11, 3.0, (x, 0, z), yel, rot=(90, 0, 0), sides=10)


def exam_bed(k):
    k.box((2.6, 6.0, 0.5), (0, 0, 2.6), "#93c5fd", rough=0.7, bevel=0.12)                # padded top
    k.box((2.7, 6.1, 0.2), (0, 0, 2.3), "#e5e7eb", bevel=0.05)
    for (x, y) in ((-1.1, -2.6), (1.1, -2.6), (-1.1, 2.6), (1.1, 2.6)):
        k.box((0.25, 0.25, 2.2), (x, y, 1.1), "#9ca3af", bevel=0.04)
    k.box((2.4, 1.6, 0.2), (0, -2.3, 3.1), "#bfdbfe", rot=(-20, 0, 0), bevel=0.08)       # pillow end
    k.box((2.5, 5.8, 0.04), (0, 0.3, 2.87), "#f8fafc", rough=0.9, bevel=0.0)           # paper sheet


def medical_cabinet(k):
    k.box((4.0, 1.6, 3.2), (0, 0, 1.6), "#f8fafc", bevel=0.06)
    k.box((4.1, 1.7, 0.15), (0, 0, 3.25), "#cbd5e1", bevel=0.04)
    for x in (-1.0, 1.0):
        k.box((1.85, 0.06, 2.8), (x, 0.82, 1.6), "#e2e8f0", bevel=0.02)
        k.box((0.12, 0.1, 0.6), (x * 0.2, 0.88, 1.8), "#94a3b8", bevel=0.02)
    k.box((1.2, 0.1, 1.2), (0, 0.85, 4.6), "#f8fafc", bevel=0.04)                       # red cross sign
    k.box((0.8, 0.12, 0.25), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.box((0.25, 0.12, 0.8), (0, 0.9, 4.6), "#ef4444", bevel=0.0)
    k.cyl(0.3, 0.7, (1.3, 0, 3.7), "#fbbf24", sides=12)                                  # jar of lollipops
    for i in range(4):
        k.sphere(0.13, (1.15 + i * 0.1, 0.1 * (i % 2), 4.25), ("#ef4444", "#22c55e", "#3b82f6", "#f472b6")[i])



# ------------------------------------------------------------------ the maze (2026-11-20)

STONE, STONE2, GROOVE, IVY = "#8a8e93", "#9da0a3", "#55595e", "#2f8f3a"


def maze_door(k):
    """One leaf of the great gate: a 36-stud stone slab with iron bands (slides sideways to shut)."""
    k.box((7.4, 2.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((7.5, 2.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    for z in (6.0, 18.0, 30.0):
        k.box((7.6, 2.3, 0.8), (0, 0, z), "#3a3f47", rough=0.45, bevel=0.06)
        for x in (-2.8, 0.0, 2.8):
            k.sphere(0.28, (x, 1.18, z), "#2b2f36", rough=0.4)
    k.box((1.2, 0.3, 14.0), (2.4, 1.05, 22.0), IVY, rough=0.9, bevel=0.05)


def maze_slab(k):
    """A moving maze wall segment, 16 long x 3 thick x 36 tall (slides across a hall at night)."""
    k.box((16.0, 3.0, 36.0), (0, 0, 18.0), STONE, rough=0.9, bevel=0.1)
    for z in range(3, 36, 3):
        k.box((16.1, 3.06, 0.18), (0, 0, z), GROOVE, rough=0.9, bevel=0.0)
    k.box((16.6, 3.6, 0.8), (0, 0, 36.4), "#b9bcbf", rough=0.85, bevel=0.05)
    k.box((16.5, 3.5, 1.2), (0, 0, 0.6), "#3f7d36", rough=0.95, bevel=0.05)
    for (x, L) in ((-5.0, 16.0), (3.5, 11.0)):
        k.box((2.2, 3.4, L), (x, 0, 36 - L / 2), IVY, rough=0.9, bevel=0.05)


def door_leaf(k):
    """The tiny door's wooden leaf, hinged at x = 0 and extending to +x (swing it with path yaw)."""
    k.box((3.5, 0.3, 5.5), (1.8, 0, 2.75), "#7c4a24", rough=0.7, bevel=0.06)
    for z in (1.0, 4.4):
        k.box((3.6, 0.42, 0.35), (1.8, 0, z), "#3a3f47", rough=0.45, bevel=0.04)
    k.sphere(0.2, (3.1, 0.28, 2.7), "#facc15", rough=0.3)


def statue_broken(k):
    """A broken stone statue on a pedestal: legs and half a torso standing, the head on the ground."""
    k.box((4.0, 4.0, 2.4), (0, 0, 1.2), STONE2, rough=0.9, bevel=0.15)
    k.box((4.4, 4.4, 0.4), (0, 0, 2.5), STONE, rough=0.9, bevel=0.1)
    for x in (-0.6, 0.6):
        k.box((1.0, 1.0, 3.0), (x, 0, 4.2), STONE2, rough=0.9, bevel=0.1)
    k.box((2.4, 1.2, 2.0), (0, 0, 6.6), STONE2, rough=0.9, bevel=0.1)
    k.box((1.2, 1.1, 0.8), (-0.4, 0.1, 7.9), STONE2, rot=(0, 25, 10), rough=0.9, bevel=0.1)
    k.box((1.0, 1.0, 1.0), (1.5, 0.2, 3.2), STONE2, rot=(30, 10, 0), rough=0.9, bevel=0.1)
    k.box((1.6, 1.6, 1.6), (2.6, 2.0, 0.8), STONE2, rot=(15, 0, 35), rough=0.9, bevel=0.2)
    for x in (2.3, 2.9):
        k.box((0.3, 0.1, 0.3), (x, 2.75, 1.05), "#3b3f45", rot=(15, 0, 35), rough=0.9, bevel=0.0)
    k.box((1.5, 0.35, 6.0), (-1.4, 2.0, 4.0), IVY, rough=0.9, bevel=0.05)


def puddle(k):
    """A dark, shiny puddle with two ripple rings (the stomps make it ripple)."""
    k.cyl(2.2, 0.05, (0, 0, 0.04), "#1e3a5f", rough=0.05, bevel=0.0, sides=28)
    k.cyl(1.4, 0.06, (0.4, -0.5, 0.045), "#27507d", rough=0.04, bevel=0.0, sides=24)
    k.torus(1.0, 0.05, (0.3, 0.2, 0.08), "#9cc3e6", rough=0.1)
    k.torus(1.6, 0.04, (0.3, 0.2, 0.08), "#7ea7cf", rough=0.1)


def fallen_slab(k):
    """A big wall slab fallen against the wall behind it (-y), leaving a low gap underneath to hide in."""
    k.box((9.0, 1.6, 9.5), (0, -1.8, 3.6), STONE, rot=(-48, 0, 0), rough=0.9, bevel=0.12)
    for (x, y, sz) in ((-4.0, 1.2, 1.2), (4.2, 0.8, 1.0), (3.4, 2.0, 0.7), (-3.0, 2.1, 0.6)):
        k.box((sz, sz, sz), (x, y, sz / 2), STONE2, rot=(0, 0, 25), rough=0.9, bevel=0.1)
    k.box((2.0, 0.4, 5.0), (-2.5, -0.2, 6.0), IVY, rot=(-48, 0, 0), rough=0.9, bevel=0.05)


def _maze_lines(k, w, h, y, z0, color="#3b2f2f", seed=3):
    r = random.Random(seed)
    for i in range(7):
        horiz = r.random() < 0.5
        L = r.uniform(0.25, 0.7) * (w if horiz else h)
        x, z = r.uniform(-w / 2 + 0.1, w / 2 - 0.1), r.uniform(z0 - h / 2 + 0.1, z0 + h / 2 - 0.1)
        sx, sz = (L, 0.05) if horiz else (0.05, L)
        x = max(-w / 2 + sx / 2, min(w / 2 - sx / 2, x))
        z = max(z0 - h / 2 + sz / 2, min(z0 + h / 2 - sz / 2, z))
        k.box((sx, 0.02, sz), (x, y, z), color, rough=0.8, bevel=0.0)


def map_paper(k):
    """A hand-drawn paper map of the maze (held up in the fist, face toward +y)."""
    k.box((1.5, 0.04, 1.15), (0, 0, 0.58), "#f3e3bf", rough=0.85, bevel=0.0)
    _maze_lines(k, 1.4, 1.05, 0.03, 0.58)


def map_stack(k):
    """A tall wobbly stack of paper maps (stack several to reach a ceiling)."""
    r = random.Random(9)
    z = 0.0
    while z < 9.6:
        t = r.uniform(0.25, 0.6)
        k.box((2.4, 1.8, t), (r.uniform(-0.15, 0.15), r.uniform(-0.12, 0.12), z + t / 2),
              r.choice(("#f3e3bf", "#efe0bb", "#f8ecd0", "#e9d6aa")), rot=(0, 0, r.uniform(-6, 6)), rough=0.9, bevel=0.0)
        z += t
    k.box((2.0, 0.02, 1.4), (0.1, 0.92, 9.0), "#f3e3bf", rot=(70, 0, 8), rough=0.9, bevel=0.0)


def map_pile(k):
    """Maps spread on a desk, the same corner circled in red on every one (top at z ~0.3)."""
    r = random.Random(4)
    for i in range(6):
        x, y = r.uniform(-1.1, 1.1), r.uniform(-0.6, 0.6)
        k.box((1.5, 1.15, 0.04), (x, y, 0.05 + i * 0.045), "#f3e3bf", rot=(0, 0, r.uniform(-20, 20)), rough=0.9, bevel=0.0)
        k.torus(0.18, 0.025, (x + 0.45, y - 0.3, 0.09 + i * 0.045), "#dc2626", rough=0.6)


def pizza_box_open(k):
    """An open pizza box, lid up, completely empty except crumbs."""
    k.box((2.4, 2.4, 0.3), (0, 0, 0.15), "#d4a373", rough=0.8)
    k.box((2.2, 2.2, 0.04), (0, 0, 0.31), "#c08a5a", rough=0.85, bevel=0.0)
    k.box((2.4, 0.06, 2.4), (0, -1.2, 1.3), "#d4a373", rot=(-15, 0, 0), rough=0.8)
    k.box((1.2, 0.07, 0.5), (0, -1.22, 1.6), "#dc2626", rot=(-15, 0, 0), rough=0.8)
    for (x, y) in ((0.3, 0.2), (-0.5, -0.1), (0.1, -0.6)):
        k.box((0.12, 0.12, 0.06), (x, y, 0.35), "#b45309", rough=0.9, bevel=0.0)


def finish_ribbon(k):
    """Two posts with a finish banner on top and a ribbon across (race finish line)."""
    for x in (-4.0, 4.0):
        k.box((0.35, 0.35, 4.6), (x, 0, 2.3), "#f8fafc", rough=0.5, bevel=0.05)
    k.box((8.4, 0.2, 1.0), (0, 0, 4.3), "#16a34a", rough=0.6, bevel=0.05)
    k.box((8.0, 0.06, 0.14), (0, 0, 2.7), "#ef4444", rough=0.6, bevel=0.0)
    for x in range(-3, 4):
        k.box((0.45, 0.22, 0.45), (x * 1.1, 0.02, 4.3), "#111827" if x % 2 else "#ffffff", rough=0.6, bevel=0.0)


def trophy(k):
    """Golden trophy cup (hand item): base, stem, cup and two handles."""
    k.box((0.9, 0.9, 0.3), (0, 0, 0.15), "#7c2d12", rough=0.6, bevel=0.06)
    k.cyl(0.32, 0.2, (0, 0, 0.4), "#f5c518", rough=0.15, sides=20)
    k.cyl(0.1, 0.45, (0, 0, 0.72), "#f5c518", rough=0.15, sides=12, bevel=0.0)
    k.cyl(0.5, 0.75, (0, 0, 1.3), "#facc15", r2=0.22, rough=0.12, rot=(180, 0, 0), sides=24)
    for x in (-0.55, 0.55):
        k.torus(0.2, 0.06, (x, 0, 1.35), "#f5c518", rot=(90, 0, 0), rough=0.15)
    k.sphere(0.12, (0, -0.35, 1.3), "#fff7ae", rough=0.1, emit=0.6)


def talent_stage(k):
    """Talent-show stage: a low wooden floor, red curtains on a back wall, a gold top banner and footlights."""
    k.box((16.0, 7.0, 0.12), (0, 0, 0.06), "#a16207", rough=0.5, bevel=0.03)
    for i in range(-7, 8):
        k.box((0.06, 7.0, 0.01), (i * 1.0, 0, 0.125), "#854d0e", bevel=0.0)
    k.box((17.0, 0.5, 9.0), (0, -3.8, 4.5), "#7f1d1d", rough=0.8, bevel=0.05)
    for x in range(-8, 9):                                    # curtain folds
        k.cyl(0.32, 8.6, (x * 1.0, -3.45, 4.4), "#b91c1c", sides=10, rough=0.85, bevel=0.0)
    k.box((17.4, 0.7, 1.2), (0, -3.3, 9.1), "#eab308", rough=0.3, bevel=0.08)
    for x in range(-7, 8, 2):                                 # footlights along the front edge
        k.sphere(0.18, (x * 1.0, 3.3, 0.25), "#fef3c7", rough=0.2, emit=2.0)
    for x in (-8.2, 8.2):
        k.box((0.6, 0.6, 9.4), (x, -3.2, 4.7), "#eab308", rough=0.3, bevel=0.08)


def big_sword(k):
    """Giant black sword (hand item), upright: wrapped handle in the fist, square guard, a wide black blade
    with a bright silver edge."""
    k.cyl(0.13, 1.1, (0, 0, 0.55), "#f8fafc", sides=8, rough=0.8, bevel=0.0)          # white wrapped handle
    for z in (0.2, 0.5, 0.8):
        k.box((0.3, 0.3, 0.08), (0, 0, z), "#1f2937", rot=(0, 0, 45), bevel=0.01)
    k.box((0.8, 0.5, 0.16), (0, 0, 1.18), "#eab308", rough=0.3, bevel=0.04)           # gold guard
    k.box((0.62, 0.14, 3.6), (0, 0, 3.06), "#111827", rough=0.25, bevel=0.03)         # black blade
    k.box((0.1, 0.16, 3.55), (0.33, 0, 3.04), "#e5e7eb", rough=0.12, bevel=0.01)      # silver edge
    k.box((0.44, 0.14, 0.44), (0.1, 0, 4.86), "#111827", rot=(0, 45, 0), bevel=0.02)  # pointed tip
    k.box((0.07, 0.15, 0.4), (0.3, 0, 4.8), "#e5e7eb", rot=(0, 30, 0), bevel=0.0)


def light_bow(k):
    """Glowing bow made of light (hand item), upright: a cyan arc that bows out to the side, so it reads face-on
    from the front, with a thin string; the fist holds the middle of the arc."""
    import math as _m
    n, r = 14, 2.0
    for i in range(n):
        a0 = -70 + 140 * i / n
        a1 = -70 + 140 * (i + 1) / n
        am = _m.radians((a0 + a1) / 2)
        x, z = r * (1 - _m.cos(am)), 1.9 + r * _m.sin(am)
        k.box((0.2, 0.18, r * _m.radians(140 / n) + 0.06), (x, 0, z), "#67e8f9", rot=(0, (a0 + a1) / 2, 0),
              rough=0.2, emit=4.0, bevel=0.03)
    top = 1.9 + r * _m.sin(_m.radians(70))
    bot = 1.9 - r * _m.sin(_m.radians(70))
    xs = r * (1 - _m.cos(_m.radians(70)))
    k.box((0.04, 0.04, top - bot), (xs, 0, (top + bot) / 2), "#e0f2fe", emit=3.0, bevel=0.0)   # string
    k.box((0.34, 0.26, 0.7), (0, 0, 1.9), "#0e7490", rough=0.4, bevel=0.05)                   # grip
    k.sphere(0.22, (0.1, 0, 2.6), "#a5f3fc", rough=0.1, emit=6.0)                              # light spark

def light_arrow(k):
    """An arrow of light (flying prop, points +y): a glowing cyan shaft, a bright diamond head, a fading tail."""
    k.box((0.22, 4.0, 0.22), (0, 0, 0.5), "#67e8f9", emit=5.0, bevel=0.05)
    k.box((0.7, 0.7, 0.7), (0, 2.2, 0.5), "#e0f2fe", rot=(0, 0, 45), emit=8.0, bevel=0.1)
    for i in range(4):
        k.box((0.5 - i * 0.1, 0.9, 0.5 - i * 0.1), (0, -2.4 - i * 1.0, 0.5), "#a5f3fc", emit=3.0 - i * 0.6, bevel=0.05)


# ------------------------------------------------------------------ Saltcrest (pirate harbor) props

def _swirl_fruit(k, x, y, z, r=0.5, body="#7c3aed", swirl="#c4b5fd"):
    k.sphere(r, (x, y, z), body, rough=0.35)
    for i, (rx, rz) in enumerate(((90, 0), (90, 60), (90, 120), (0, 0))):      # swirl rings around the fruit
        k.torus(r * 0.98, r * 0.07, (x, y, z), swirl, rot=(rx, 0, rz), seg=24, ring=6, rough=0.4)
    for i in range(3):                                                         # little curls on top
        k.torus(r * 0.22, r * 0.05, (x + (i - 1) * r * 0.35, y, z + r * 0.75), swirl, rot=(90, 0, 0), seg=14, ring=5)
    k.cyl(r * 0.08, r * 0.5, (x, y, z + r * 1.15), "#5b3a29")
    k.box((r * 0.7, r * 0.12, r * 0.3), (x + r * 0.35, y, z + r * 1.3), "#22c55e", rot=(0, -25, 0), bevel=0.04)


def sea_fruit(k):
    """The Sea Fruit: a purple fruit covered in swirls (eat it, get a power, never swim again)."""
    _swirl_fruit(k, 0, 0, 0.55)


def fruit_table(k):
    """A festival table with a red cloth and a basket of swirly Sea Fruits."""
    k.box((4.2, 2.4, 0.3), (0, 0, 2.6), "#7c4a2c", bevel=0.06)
    k.box((4.4, 2.6, 0.12), (0, 0, 2.78), "#dc2626", bevel=0.03)
    k.box((4.4, 0.1, 1.2), (0, 1.3, 2.2), "#dc2626", bevel=0.02)
    for sx in (-1.8, 1.8):
        for sy in (-0.9, 0.9):
            k.box((0.3, 0.3, 2.5), (sx, sy, 1.25), "#5b3a29", bevel=0.05)
    k.cyl(1.2, 0.6, (0, 0, 3.15), "#a16207", r2=1.4, sides=16)                    # basket
    for (x, y, c, w) in ((-0.6, 0.2, "#7c3aed", "#c4b5fd"), (0.6, 0.1, "#db2777", "#fbcfe8"),
                         (0.0, -0.4, "#2563eb", "#bfdbfe"), (0.0, 0.5, "#16a34a", "#bbf7d0")):
        _swirl_fruit(k, x, y, 3.75, 0.42, c, w)


def fireball(k):
    """A fist of fire (held): layered glowing orange and yellow balls with flame licks."""
    k.sphere(0.55, (0, 0, 0.6), "#fde047", emit=9.0)
    k.sphere(0.8, (0, 0, 0.65), "#f97316", emit=5.0, scale=(1, 1, 1.15))
    for i in range(6):
        a = i * math.pi / 3
        k.sphere(0.32, (0.6 * math.cos(a), 0.6 * math.sin(a), 1.0 + 0.15 * (i % 2)), "#ef4444", emit=4.0,
                 scale=(1, 1, 1.8))


def fish(k):
    """A fat orange fish (points +y) for raining fish."""
    k.sphere(0.42, (0, 0, 0.45), "#fb923c", scale=(0.7, 1.4, 1.0), rough=0.3)
    k.box((0.08, 0.6, 0.8), (0, -0.75, 0.45), "#f97316", rot=(0, 0, 0), bevel=0.03)
    k.sphere(0.08, (0.24, 0.35, 0.58), "#111827")
    k.sphere(0.08, (-0.24, 0.35, 0.58), "#111827")


def bubble(k):
    """A big soap bubble (radius 1, sitting on z 0): clear with a rainbow rim and a white shine. Scale it up to
    wrap a person (scale 3)."""
    ob = k.sphere(1.0, (0, 0, 1.0), "#ffffff")
    ob.data.materials.clear()
    ob.data.materials.append(_bubble_mat())
    k.sphere(0.16, (-0.45, 0.62, 1.55), "#ffffff", scale=(1, 0.5, 1.4), emit=3.0)


def _bubble_mat():
    if "bubble_mat" in bpy.data.materials:
        return bpy.data.materials["bubble_mat"]
    m = bpy.data.materials.new("bubble_mat")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = nt.nodes.new("ShaderNodeValToRGB")                                  # rim colour: cyan -> pink
    ramp.color_ramp.elements[0].color = (0.45, 0.9, 1.0, 1)
    ramp.color_ramp.elements[1].color = (1.0, 0.55, 0.95, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 2.2
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], em.inputs["Color"])
    nt.links.new(lw.outputs["Facing"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m["no_haze"] = True
    return m


def gold_sack(k):
    """A bag of gold (held): a brown sack, tied, with gold coins spilling from the top."""
    k.sphere(0.6, (0, 0, 0.6), "#a16207", scale=(1, 1, 1.1), rough=0.8)
    k.cyl(0.28, 0.25, (0, 0, 1.3), "#854d0e")
    for i in range(5):
        a = i * 1.3
        k.cyl(0.18, 0.06, (0.25 * math.cos(a), 0.25 * math.sin(a), 1.48 + 0.04 * i), "#facc15", rot=(20, 10 * i, 0),
              emit=0.3, sides=14)


def pirate_ship(k):
    """A big black pirate ship (bow points +y, waterline at z 0): dark hull with a red stripe and gun ports, two
    masts with black sails, a skull flag on top, a lantern at the stern."""
    hull, red, wood, sail = "#1c1917", "#991b1b", "#57381f", "#18181b"
    for i, (w, z) in enumerate(((5.0, -1.6), (7.0, 0.0), (8.4, 1.6), (9.0, 3.0))):  # hull, wider toward the deck
        k.box((w, 24.0 - 2.0 * (3 - i), 1.6), (0, -1.0, z), hull, bevel=0.2)
    for sx in (-1, 1):                                                           # bow: narrowing blocks
        for j in range(4):
            k.box((9.0 - j * 2.2, 2.0, 6.2 - j * 0.6), (0, 11.0 + j * 2.0, 1.2 + j * 0.45), hull, bevel=0.2)
        k.box((0.2, 22.0, 0.6), (sx * 4.55, -1.0, 2.4), red, bevel=0.05)          # red stripe
        for j in range(5):                                                       # gun ports
            k.box((0.2, 1.0, 0.8), (sx * 4.6, -9.0 + j * 4.0, 1.2), "#0a0a0a", bevel=0.05)
        k.box((0.4, 22.0, 1.0), (sx * 4.4, -1.0, 4.3), wood, bevel=0.08)           # rails
    k.box((8.6, 22.0, 0.3), (0, -1.0, 3.9), wood, bevel=0.05)                    # deck
    k.box((8.6, 5.0, 3.0), (0, -10.0, 5.4), hull, bevel=0.15)                    # stern cabin
    k.box((1.0, 1.0, 1.2), (0, -12.6, 7.4), "#fbbf24", emit=4.0)                  # stern lantern
    k.box((0.5, 7.0, 0.5), (0, 17.5, 4.6), wood, rot=(-20, 0, 0))                 # bowsprit
    for (y, h) in ((4.0, 22.0), (-5.0, 18.0)):                                    # masts and sails
        k.cyl(0.35, h, (0, y, 4.0 + h / 2), wood, sides=10)
        for (z, w, d) in ((h * 0.45, 11.0, 5.5), (h * 0.8, 8.0, 4.0)):
            k.box((w, 0.5, d), (0, y + 0.35, 4.0 + z), sail, bevel=0.15)
            k.box((w + 1.0, 0.3, 0.3), (0, y, 4.0 + z + d / 2), wood, bevel=0.05)
    k.box((0.12, 4.0, 2.6), (0, 4.0 + 2.0, 4.0 + 22.0 - 1.4), "#0a0a0a", bevel=0.02)  # skull flag
    for sx in (-1, 1):
        k.sphere(0.55, (sx * 0.08, 6.0, 4.0 + 22.0 - 1.1), "#f5f5f4")
        k.box((0.1, 0.5, 0.4), (sx * 0.1, 6.0, 4.0 + 22.0 - 1.85), "#f5f5f4")
        k.sphere(0.13, (sx * 0.62, 5.8, 4.0 + 22.0 - 1.0), "#0a0a0a")
        k.sphere(0.13, (sx * 0.62, 6.2, 4.0 + 22.0 - 1.0), "#0a0a0a")


def clock_tower(k):
    """A tall, creepy stone clock tower (front faces +y, base on z 0, about 12 x 12 x 54): dark stone shaft, a
    glowing cream clock face on all four sides (hands at midnight), an open belfry with a bronze bell, a spire."""
    stone, dark, trim = "#3f3a45", "#26222b", "#57505e"
    k.box((13.0, 13.0, 3.0), (0, 0, 1.5), dark, bevel=0.2)                       # plinth
    k.box((11.0, 11.0, 30.0), (0, 0, 18.0), stone, bevel=0.15)                   # shaft
    for z in (8.0, 18.0, 28.0):                                                  # ledges
        k.box((11.8, 11.8, 0.6), (0, 0, z), trim, bevel=0.1)
    for (x, y, rz) in ((0, 5.6, 0), (0, -5.6, 180), (5.6, 0, 90), (-5.6, 0, -90)):
        k.box((2.0, 0.3, 4.4), (x * 0.99, y * 0.99, 13.0), "#1a1720", rot=(0, 0, rz), bevel=0.05)  # slit window
        k.box((2.4, 0.4, 4.8), (x * 0.985, y * 0.985, 13.0), trim, rot=(0, 0, rz), bevel=0.05)
    for (dx, dy, rz) in ((0, 1, 0), (0, -1, 0), (1, 0, 90), (-1, 0, 90)):        # clock faces
        cx, cy, cz = dx * 5.62, dy * 5.62, 25.0
        k.cyl(3.7, 0.3, (cx, cy, cz), trim, rot=(90, 0, rz), sides=32)
        k.cyl(3.3, 0.36, (cx, cy, cz), "#f3e9c6", rot=(90, 0, rz), sides=32, emit=2.2)
        ox, oy = dx * 0.26, dy * 0.26
        k.box((0.32 if rz == 0 else 0.1, 0.1 if rz == 0 else 0.32, 2.7), (cx + ox, cy + oy, cz + 1.2), "#111111", rot=(0, 0, 0))
        k.box((0.42 if rz == 0 else 0.1, 0.1 if rz == 0 else 0.42, 2.0), (cx + ox, cy + oy, cz + 0.85), "#111111", rot=(0, 0, 0))
        for i in range(12):                                                       # hour marks
            a = i * math.pi / 6
            u, v = 2.8 * math.sin(a), 2.8 * math.cos(a)
            k.box((0.22, 0.22, 0.5 if i % 3 else 0.8), (cx + (u if rz == 0 else 0) + ox, cy + (u if rz != 0 else 0) + oy, cz + v), "#111111")
    k.box((12.0, 12.0, 0.8), (0, 0, 33.4), trim, bevel=0.1)                      # belfry floor
    for sx in (-1, 1):                                                           # belfry pillars
        for sy in (-1, 1):
            k.box((1.6, 1.6, 8.0), (sx * 4.9, sy * 4.9, 37.8), stone, bevel=0.1)
    k.box((12.0, 12.0, 1.2), (0, 0, 42.4), trim, bevel=0.1)                      # belfry roof slab
    k.box((7.0, 0.5, 0.5), (0, 0, 41.6), "#2b2b2b")                              # bell beam
    k.cyl(8.6, 12.0, (0, 0, 49.0), dark, r2=0.2, sides=4, rot=(0, 0, 45))        # spire
    k.sphere(0.5, (0, 0, 55.2), "#c9a227", emit=0.5)


def tower_bell(k):
    """The big bronze bell (hangs from its pivot at z 0 down to z -3.6; swing it with path pitch)."""
    k.box((0.5, 0.5, 0.6), (0, 0, -0.3), "#2b2b2b")
    k.cyl(1.2, 1.4, (0, 0, -1.2), "#b8862b", r2=1.0, sides=28, rough=0.3)
    k.cyl(2.0, 2.0, (0, 0, -2.6), "#a7741f", r2=1.2, sides=28, rough=0.3)
    k.cyl(2.2, 0.3, (0, 0, -3.5), "#c08f34", sides=28, rough=0.3)
    k.sphere(0.45, (0, 0, -3.5), "#3a2a10")


def golden_ticket(k):
    """The giant golden wish ticket (6 x 3 studs, standing up, faces +y; bottom at z 0): glowing gold card with a
    darker border, round notches at both ends and a big star. Scale it 3-4x for the falling-from-the-sky shots."""
    k.box((6.0, 0.25, 3.0), (0, 0, 1.5), "#f5b400", rough=0.2, emit=0.9, bevel=0.08)
    for sy in (-1, 1):                                                         # border on both faces
        k.box((5.6, 0.06, 0.16), (0, sy * 0.14, 2.75), "#b45309", emit=0.4, bevel=0.0)
        k.box((5.6, 0.06, 0.16), (0, sy * 0.14, 0.25), "#b45309", emit=0.4, bevel=0.0)
        k.box((0.16, 0.06, 2.66), (-2.72, sy * 0.14, 1.5), "#b45309", emit=0.4, bevel=0.0)
        k.box((0.16, 0.06, 2.66), (2.72, sy * 0.14, 1.5), "#b45309", emit=0.4, bevel=0.0)
        k.box((0.06, 0.06, 2.3), (1.6, sy * 0.14, 1.5), "#b45309", emit=0.4, bevel=0.0)    # tear line
        k.star(0.95, 0.05, (-0.6, sy * 0.15, 1.5), "#b45309", emit=0.4)       # star with a dark outline
        k.star(0.78, 0.07, (-0.6, sy * 0.16, 1.5), "#fff7d6", emit=3.0)
    for sx in (-1, 1):                                                         # notches
        k.cyl(0.42, 0.3, (sx * 3.0, 0, 1.5), "#7c2d12", rot=(90, 0, 0), emit=0.2, bevel=0.0)


def sky_portal(k):
    """A glowing hole opening in the sky (lies flat, centre at z 0; put it high, e.g. z 140): a gold ring with a
    white-gold light inside and rays. Grow it with path scale 0.01 -> 1."""
    k.torus(30.0, 2.2, (0, 0, 0), "#fbbf24", emit=6.0)
    k.cyl(28.5, 0.6, (0, 0, 0.2), "#fff3c4", emit=9.0, bevel=0.0, sides=48)
    k.torus(22.0, 0.8, (0, 0, -0.4), "#ffffff", emit=10.0)
    for i in range(12):
        a = 360.0 * i / 12
        x, y = 38.0 * math.cos(math.radians(a)), 38.0 * math.sin(math.radians(a))
        k.box((14.0, 1.2, 0.5), (x, y, 0), "#ffd76a", rot=(0, 0, a), emit=5.0, bevel=0.0)


def wish_ticket(k):
    """Hand-size golden wish ticket (1.4 x 0.7), glowing a little, with a star and notches."""
    k.box((1.4, 0.06, 0.7), (0, 0, 0.35), "#f5b400", rough=0.2, emit=1.2, bevel=0.02)
    k.box((0.04, 0.07, 0.55), (0.38, 0, 0.35), "#b45309", bevel=0.0)
    for sy in (-1, 1):
        k.star(0.2, 0.02, (-0.2, sy * 0.035, 0.35), "#fff7d6", emit=2.5)
    for sx in (-1, 1):
        k.cyl(0.1, 0.08, (sx * 0.7, 0, 0.35), "#7c2d12", rot=(90, 0, 0), bevel=0.0)


def porch_glow(k):
    """A porch light bulb's glow (a warm glowing ball, radius 0.6): flicker it with path scale 1 <-> 0.01."""
    k.sphere(0.45, (0, 0, 0), "#ffd27a", emit=14.0)
    k.sphere(0.75, (0, 0, 0), "#ffb347", emit=3.0)


def dark_eyes(k):
    """Two small glowing white eyes in the dark (face +y; put them just inside a dark window)."""
    for sx in (-1, 1):
        k.box((0.32, 0.08, 0.2), (sx * 0.38, 0, 0), "#f8fafc", emit=9.0, bevel=0.02)


def bell_rope(k):
    """The clock tower's bell rope: a thick rope hanging from z 32 down to z 1 with a red-and-white sally grip."""
    k.cyl(0.14, 31.0, (0, 0, 16.5), "#b08a55", sides=8, rough=0.9)
    k.cyl(0.32, 1.6, (0, 0, 3.6), "#dc2626", sides=12, rough=0.8)
    k.cyl(0.33, 0.3, (0, 0, 2.7), "#f8fafc", sides=12, rough=0.8)
    k.torus(0.35, 0.09, (0, 0, 1.1), "#b08a55", rot=(90, 0, 0))


BUILDERS = {name: fn for name, fn in globals().items() if callable(fn) and name in (
    "controller mug knife soda toothbrush ticket remote remote_floor cookie pizza_slice homework homework_desk lamp "
    "lamp_broken mud cookie_jar plates_broken plate_stack tray pizza_box nest night_light console skateboard bike "
    "swing_set bleachers stairs marker pool_noodle oven_mitt mailbag microphone soccer_ball cereal_bowl wedding_arch "
    "rocking_chair shelf_photo sandbox slide jungle_gym exam_bed medical_cabinet maze_door maze_slab door_leaf "
    "statue_broken puddle fallen_slab map_paper map_stack map_pile pizza_box_open finish_ribbon trophy talent_stage big_sword light_bow light_arrow "
    "sea_fruit fruit_table fireball fish bubble gold_sack pirate_ship clock_tower tower_bell porch_glow dark_eyes bell_rope golden_ticket sky_portal wish_ticket").split()}


def build(name, parent=None, args=None):
    k = Kit("prop_" + name)
    if name not in BUILDERS:                       # film-quality props (render/filmprops.py), imported on first use
        import filmprops
        BUILDERS.update(filmprops.FILM)
    BUILDERS[name](k, **(args or {}))
    if parent is not None:
        k.root.parent = parent
    return k.root
