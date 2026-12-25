"""Own characters in classic Roblox style: straight block body, round-edged head, flat drawn face, but with film-quality
clothes (real knitted wool, padded jacket, fur, chunky curls). Same joints as every other avatar, so all moves work.
build("otto") -> rig, exactly like rbx_import.import_avatar. An avatar folder whose avatar.json says {"kit": "otto"} uses it.
Designs: otto, otto_out (snow boots), twig, mudge, waffles (dog). Everything here is original."""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

import filmkit as K
import toonkit as T

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "blender"))
import rbx_import  # noqa: E402

KNIT = (12.0, 15.0)                                # stitches per stud sideways, rows per stud upwards
clay, knit, _obj, _empty = T.clay, T.knit, T._obj, T._empty


def rbox(size, bevel=0.06, seg=3, uv=(1.0, 1.0), u0=0.0, z0=None, bulge=0.0):
    """Round-edged box around (0,0,0). UV: u runs around the box from the middle of the front, v upwards from z0."""
    hx, hy, hz = (s / 2 for s in size)
    z0 = -hz if z0 is None else z0
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    big = set()
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, 0.49 * min(size)), offset_type="OFFSET", segments=seg, profile=0.5, affect="EDGES", clamp_overlap=True)
    if bulge:
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.25], cuts=4, use_grid_fill=True)
        for v in bm.verts:
            fx, fy, fz = v.co.x / hx, v.co.y / hy, v.co.z / hz
            k = 1 + bulge * (1 - min(1, fz * fz))
            v.co.x *= 1 + (k - 1) * (1 - 0.5 * fy * fy)
            v.co.y *= 1 + (k - 1) * (1 - 0.5 * fx * fx)
    lay = bm.loops.layers.uv.new("UVMap")
    bm.normal_update()
    for f in bm.faces:
        n, c = f.normal, f.calc_center_median()
        a = (abs(n.x), abs(n.y), abs(n.z))
        f.smooth = bool(bulge) or max(a) < 0.999
        for l in f.loops:
            p = l.vert.co
            if a[2] > max(a[0], a[1]) + 1e-4:
                s, w = p.x, (hz if c.z > 0 else -hz) + (hy - p.y) * (1 if c.z > 0 else -1)
            elif a[1] >= a[0]:
                s, w = (p.x if n.y > 0 else math.copysign(2 * hx + 2 * hy, p.x if abs(p.x) > 1e-6 else c.x or 1) - p.x), p.z
            else:
                s, w = math.copysign(hx + hy - p.y, n.x), p.z
            l[lay].uv = (u0 + s * uv[0], (w - z0) * uv[1])
    me = bpy.data.meshes.new("rbox")
    bm.to_mesh(me)
    bm.free()
    return me


class Kit:
    """One character being built."""

    def __init__(self, name, D):
        self.name, self.D, self.rng = name, D, random.Random(D.get("seed", 5))
        self.col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(self.col)
        self.root = _empty(name + "_root", self.col, None)
        self.size = _empty(name + "_size", self.col, self.root)
        self.size.scale = (D["size"],) * 3
        self.J, self.P, self.m = {}, {}, {}

    def joint(self, n, parent, loc, me, mat, off=(0, 0, 0)):
        self.J[n] = _empty("%s_%s_joint" % (self.name, n), self.col, parent, loc)
        self.P[n] = _obj("%s_%s" % (self.name, n), me, mat, self.J[n], self.col, off)
        return self.P[n]

    def box(self, parent, size, loc, mat, bevel=0.05, **kw):
        if mat.get("knit"):
            kw.setdefault("uv", KNIT)
        return _obj(self.name + "_bit", rbox(size, bevel, **kw), mat, parent, self.col, loc)

    def knit(self, tex):
        k = "k_" + tex
        if k not in self.m:
            self.m[k] = knit("%s_%s" % (self.name, tex), tex)
            self.m[k]["knit"] = True
        return self.m[k]

    def cloth(self, key, color, tile=1.3):
        if key not in self.m:
            self.m[key] = T.coat_mat("%s_%s" % (self.name, key), color, tile)
        return self.m[key]

    def clay(self, key, color, *a, **kw):
        if key not in self.m:
            self.m[key] = clay("%s_%s" % (self.name, key), color, *a, **kw)
        return self.m[key]

    def fb(self, B, parent):
        return T._fb_objs(B, parent, self.col)

    def rig(self, kind="R6", root_part="Torso"):
        return dict(root=self.root, joints=self.J, parts=self.P, collection=self.col, height=self.D["size"], type=kind, root_part=root_part, data=dict(self.D, accessories=[]))


_HEAD = None


def head_mesh():
    """The same head as every other avatar (so the drawn faces land in the same place)."""
    global _HEAD
    if _HEAD is None:
        _HEAD = json.load(open(os.path.join(ROOT, "assets", "avatars_classic", "ben", "avatar.json")))["parts"]["Head"]
    return _HEAD


def face_path(D, f):
    p = os.path.join(ROOT, "assets", "avatars_classic", D["faces"], "faces", f + ".png")
    if not os.path.exists(p):
        p = os.path.join(ROOT, "assets", "generated", "faces_film", f + ".png")
    return p if os.path.exists(p) else os.path.join(ROOT, "assets", "generated", "faces", f + ".png")


def body(name, D):
    """Torso, arms, legs, head: classic R6 blocks. D: tw, td (torso width, depth), lw (arm width), gw (leg width)."""
    k = Kit(name, D)
    skin = k.clay("skin", D["skin"], 0.55, 0.10, bump=0.015)
    tw, td, lw, gw = D.get("tw", 2.0), D.get("td", 1.0), D.get("lw", 1.0), D.get("gw", 1.0)
    To = k.joint("Torso", k.size, (0, 0, 3.0), rbox((tw, td, 2.0), 0.065, uv=D.get("tuv", (1, 1)), u0=D.get("tu0", 0)), D["shirt"](k))
    for s, n in ((-1, "Left"), (1, "Right")):
        A = k.joint(n + " Arm", To, (s * tw / 2, 0, 0.5), rbox((lw * 0.97, td * 0.97 if td < 1 else 0.97, 1.96), 0.075), D["under"](k) if D.get("under") else skin, (s * lw / 2, 0, -0.5))
        G = k.joint(n + " Leg", To, (s * gw / 2, 0, -1.0), rbox((gw * 0.98, min(td, 1.15) * 0.98, 2.0), 0.065), D["trouser"](k, s), (0, 0, -1.0))
        D["arm"](k, A, s, lw)
        D["leg"](k, G, s, gw)
    hj = _empty(name + "_Head_joint", k.col, To, (0, 0, 1.0))
    h = head_mesh()
    c = D["skin"].lstrip("#")
    hm = rbx_import.head_material(name + "_head", face_path(D, D.get("rest", "happy")), [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    T._set(hm.node_tree.nodes["Principled BSDF"], Roughness=0.55, Subsurface_Weight=0.08, Subsurface_Scale=0.12)
    H = rbx_import.make_mesh(name + "_Head", h, hm, k.col)
    H.parent, H.location = hj, (0, 0, 0.5)
    H.scale = (D.get("hs", 1.0),) * 3
    H.location.z = 0.5 * D.get("hs", 1.0)
    k.J["Head"], k.P["Head"] = hj, H
    D["torso"](k, To, tw, td)
    D["hat"](k, H)
    return k.rig()


# ------------------------------------------------------------------ Otto

def otto_shirt(k):
    return k.knit("otto_body")


def otto_torso(k, To, tw, td):
    rib = k.knit("otto_rib")
    k.box(To, (tw + 0.07, td + 0.07, 0.26), (0, 0, -0.90), rib, 0.05)
    B = K.FB("collar")
    T.loft(B, [(0, 0, 0.93), (0, 0, 1.02), (0, 0, 1.13), (0, 0, 1.10)], [0.50, 0.56, 0.52, 0.42], [0.46, 0.50, 0.47, 0.38], rib, nu=48, sub=5, su=40, sv=15)
    k.fb(B, To)


def otto_arm(k, A, s, w):
    k.box(A, (w * 1.03, 1.03, 1.42), (0, 0, 0.29), k.knit("otto_plain"), 0.09)
    k.box(A, (w * 1.08, 1.08, 0.24), (0, 0, -0.50), k.knit("otto_rib"), 0.05)


def otto_leg(k, G, s, w):
    if k.D.get("boots"):
        b = k.clay("boot", "#e0a526", 0.30, 0, 0.6, 0.5, bump=0.02)
        k.box(G, (w * 1.05, 1.10, 0.62), (0, 0.02, -0.67), b, 0.10)
        k.box(G, (w * 1.05, 0.42, 0.40), (0, 0.62, -0.78), b, 0.12)
        k.box(G, (w * 1.10, 1.52, 0.13), (0, 0.18, -0.945), k.clay("sole", "#3a2a18", 0.8, 0), 0.04)
        k.box(G, (w * 1.10, 1.14, 0.17), (0, 0.02, -0.33), k.knit("cream"), 0.05)
        return
    so = k.knit("otto_sock_a" if s < 0 else "otto_sock_b")
    k.box(G, (w * 1.03, 1.03, 0.46), (0, 0, -0.775), so, 0.09)
    k.box(G, (w * 1.03, 0.34, 0.30), (0, 0.58, -0.855), so, 0.11)


def scalp(k, H, mat, front=0.86, back=1.95, grow=0.035):
    """Dark cap under the hair."""
    f = T.on_mesh(H.data, (0, 0, 0))
    B = K.FB("scalp")

    def g(u, v):
        a = 2 * math.pi * u
        lim = front + (back - front) * T.smooth(0.55, -0.35, math.sin(a))
        t = max(0.001, lim * v)
        d = Vector((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)))
        p = f(d)[0]
        return p + p.normalized() * grow
    B.grid(g, 48, 20, mat)
    k.fb(B, H)
    return f


def otto_hat(k, H):
    m1 = k.clay("curl", "#33200f", 0.62, 0, 0.3, bump=0.06, scale=45, sheen=0.3)
    m2 = k.clay("curl2", "#4c2e18", 0.62, 0, 0.3, bump=0.06, scale=45, sheen=0.3)
    f = scalp(k, H, m1)
    ok = lambda d: d.z > (0.70 if d.y > 0.30 else 0.30 if d.y > -0.1 else -0.45)
    for i, (m, n) in enumerate(((m1, 90), (m2, 70))):
        B = K.FB("curls%d" % i)
        T.curls(B, m, f, k.rng, n, 0.175, 0.066, ok, 0.03 + 0.07 * i, 1.5)
        k.fb(B, H)


# ------------------------------------------------------------------ Twig

def twig_torso(k, To, tw, td):
    cm, dk = k.cloth("coat", "#2f6873"), k.cloth("coat2", "#234d56")
    bt = k.clay("button", "#e2ab3e", 0.3, 0, 0.6, 0.4)
    k.box(To, (0.05, 0.03, 1.94), (0.0, td / 2 + 0.005, -0.02), dk, 0.012)
    for s in (-1, 1):                                       # wide collar and two rows of buttons
        k.box(To, (0.30, 0.08, 0.86), (s * 0.30, td / 2 + 0.015, 0.62), dk, 0.03).rotation_euler = (0, math.radians(s * 20), 0)
        for i in range(3):
            B = K.FB("btn")
            B.tube([(s * 0.30, td / 2 - 0.02, 0.14 - 0.42 * i), (s * 0.30, td / 2 + 0.035, 0.14 - 0.42 * i), (s * 0.30, td / 2 + 0.055, 0.14 - 0.42 * i)], [0.095, 0.095, 0.07], bt, 20)
            k.fb(B, To)
    sc = k.knit("scarf_twig")
    B = K.FB("scarf")
    ring = [(0.56 * math.cos(a), 0.44 * math.sin(a) + 0.02, 1.03 + 0.03 * math.sin(2 * a + 1)) for a in [math.radians(20 + 36 * i) for i in range(12)]]
    T.loft(B, ring, [0.17] * 12, [0.15] * 12, sc, nu=20, sub=5, su=12, sv=15, wr=0.05, up=(0, 0, 1))
    k.fb(B, To)
    k.box(To, (0.40, 0.11, 1.18), (0.42, td / 2 + 0.12, 0.42), sc, 0.045)
    B = K.FB("fringe")
    for i in range(7):
        x = 0.26 + 0.053 * i
        B.tube([(x, td / 2 + 0.12, -0.15), (x, td / 2 + 0.12, -0.33)], [0.024, 0.016], sc, 6)
    k.fb(B, To)


def twig_arm(k, A, s, w):
    k.box(A, (w * 1.03, 0.96, 1.44), (0, 0, 0.28), k.cloth("coat", "#2f6873"), 0.08)
    k.box(A, (w * 1.10, 1.03, 0.26), (0, 0, -0.42), k.cloth("coat2", "#234d56"), 0.05)
    k.box(A, (w * 1.0, 0.94, 0.46), (0, 0, -0.76), k.clay("glove", "#3b2a22", 0.45, 0, 0.45, bump=0.05, scale=14), 0.09)


def twig_leg(k, G, s, w):
    k.box(G, (w * 1.07, 1.03, 0.90), (s * 0.02, 0, 0.60), k.cloth("coat", "#2f6873"), 0.055)      # coat tails swing with the legs
    b, so = k.clay("boot", "#5a3620", 0.42, 0, 0.5, bump=0.05, scale=12), k.clay("sole", "#17110e", 0.8, 0)
    k.box(G, (w * 1.05, 1.02, 0.64), (0, 0, -0.64), b, 0.08)
    k.box(G, (w * 1.05, 0.42, 0.34), (0, 0.60, -0.76), b, 0.11)
    k.box(G, (w * 1.09, 1.42, 0.12), (0, 0.20, -0.945), so, 0.035)


def twig_hat(k, H):
    hm = k.clay("hair", "#c0652a", 0.6, 0, 0.3, bump=0.08, scale=40)
    B = K.FB("hair")
    for s in (-1, 1):
        for i in range(8):                                  # ginger tufts sticking out under the beanie
            a = math.radians(-78 + 100 * i / 7)
            d = Vector((s * math.cos(a), math.sin(a), 0))
            p = Vector((d.x * 0.55, d.y * 0.55, 0.30))
            L = 0.20 + 0.07 * (i % 2)
            B.tube([p, p + d * 0.13 + Vector((0, 0, -0.10)), p + d * (0.13 + L * 0.5) + Vector((0, 0, -0.22)), p + d * (0.16 + L) + Vector((0, 0, -0.24))], [0.11, 0.12, 0.075, 0.006], hm, 10)
        B.tube([(s * 0.0, 0.612, -0.175), (s * 0.10, 0.625, -0.190), (s * 0.21, 0.605, -0.215), (s * 0.32, 0.570, -0.205), (s * 0.40, 0.550, -0.140), (s * 0.37, 0.575, -0.085)],
               [0.026, 0.046, 0.042, 0.031, 0.021, 0.008], hm, 10)
    k.fb(B, H)
    kn = k.knit("beanie")
    B = K.FB("beanie")
    T.loft(B, [(0, -0.03, 0.35), (0, -0.04, 0.38), (0, -0.05, 0.55), (0, -0.05, 0.585)], [0.62, 0.675, 0.665, 0.60], [0.62, 0.675, 0.665, 0.60], kn, nu=56, su=48, sv=15, sub=4)
    T.loft(B, [(0, -0.05, 0.50), (0, -0.06, 0.68), (0, -0.08, 0.86), (0, -0.09, 0.98), (0, -0.09, 1.0)], [0.61, 0.60, 0.46, 0.20, 0.02], [0.61, 0.60, 0.46, 0.20, 0.02], kn, nu=56, su=48, sv=15, wr=0.03)
    k.fb(B, H)
    pm = T.ell((0, -0.10, 1.10), 0.13)
    T.strands("pom", pm, T.hair_mat(k.name + "_pom", "#e8b54d", 0.9), 1500, 0.13, 0.009, H, k.col, k.rng, 0.05, 0.5)


# ------------------------------------------------------------------ Mudge

def mudge_puffs(k, parent, w, d, z0, z1, n, bevel=0.17):
    pu = k.clay("puffer", "#6d489b", 0.33, 0, 0.5, 0.3, bump=0.05, scale=5)
    h = (z1 - z0) / n
    for i in range(n):
        k.box(parent, (w, d, h * 1.13), (0, 0, z0 + h * (i + 0.5)), pu, min(bevel, h * 0.5), seg=6, bulge=0.035)


def mudge_torso(k, To, tw, td):
    mudge_puffs(k, To, tw * 1.02, td * 1.04, -0.80, 1.0, 4)
    rib = k.knit("mudge_rib")
    k.box(To, (tw * 0.99, td * 1.0, 0.24), (0, 0, -0.90), rib, 0.06)
    B = K.FB("collar")
    T.loft(B, [(0, 0, 0.92), (0, 0, 1.03), (0, 0, 1.17), (0, 0, 1.13)], [0.64, 0.70, 0.66, 0.54], [0.58, 0.64, 0.60, 0.48], rib, nu=48, sub=5, su=48, sv=15)
    zp = k.clay("zip", "#f0c04c", 0.3, 0, 0.6, 0.3)
    k.fb(B, To)
    k.box(To, (0.11, 0.06, 1.86), (0, td * 0.52 + 0.035, 0.02), zp, 0.025)
    k.box(To, (0.13, 0.06, 0.24), (0, td * 0.52 + 0.085, 0.72), zp, 0.025)


def mudge_arm(k, A, s, w):
    mudge_puffs(k, A, w * 1.02, 1.06, -0.42, 1.0, 3)
    k.box(A, (w * 1.02, 1.04, 0.22), (0, 0, -0.50), k.knit("mudge_rib"), 0.05)
    k.box(A, (w * 0.98, 0.99, 0.44), (0, 0, -0.77), k.clay("glove", "#2c2a30", 0.45, 0, 0.45, bump=0.05, scale=14), 0.09)


def mudge_leg(k, G, s, w):
    tr = k.cloth("trs2", "#2f3740")
    k.box(G, (0.13, 0.62, 0.52), (s * w * 0.51, 0, 0.28), tr, 0.04)
    b, so = k.clay("boot", "#7a5430", 0.5, 0, 0.4, bump=0.06, scale=12), k.clay("sole", "#17110e", 0.8, 0)
    k.box(G, (w * 1.05, 1.17, 0.60), (0, 0, -0.66), b, 0.09)
    k.box(G, (w * 1.05, 0.42, 0.36), (0, 0.66, -0.76), b, 0.12)
    k.box(G, (w * 1.09, 1.56, 0.12), (0, 0.19, -0.945), so, 0.035)
    lc = k.clay("lace", "#e8d9b0", 0.8, 0)
    for i in range(2):
        k.box(G, (w * 0.46, 0.06, 0.06), (0, 0.60, -0.45 - 0.13 * i), lc, 0.02)


def mudge_hat(k, H):
    chk = k.cloth("hat", "#a03d30", 1.0)
    B = K.FB("crown")
    T.loft(B, [(0, -0.02, 0.32), (0, -0.03, 0.55), (0, -0.04, 0.80), (0, -0.04, 0.90), (0, -0.04, 0.915)], [0.66, 0.68, 0.60, 0.34, 0.02], [0.66, 0.68, 0.60, 0.34, 0.02], chk, nu=48, su=4, sv=1)
    k.fb(B, H)
    pts = [math.radians(a) for a in range(-180, 181, 18)]
    ring = [(0.665 * math.sin(a), 0.665 * math.cos(a) - 0.02, 0.44) for a in pts]
    pad = T.sculpt("furband", [T.cap(ring, [0.115] * len(ring), 12)] + [T.cap([(s * 0.68, -0.05, 0.36), (s * 0.73, -0.03, 0.08), (s * 0.73, 0.0, -0.20)], [0.14, 0.165, 0.13], 14) for s in (-1, 1)], 0.04, 4)
    _obj(k.name + "_furband", pad, k.clay("pad", "#7a5a3e", 0.9, 0), H, k.col)
    T.strands(k.name + "_furs", pad, T.hair_mat(k.name + "_fur", "#8a6a4c", 0.8, "#dcc49e"), 8000, 0.10, 0.0065, H, k.col, k.rng, 0.35, 0.35, clump=0.55)


def add_marsh(r, n=18, seed=3):
    """Marshmallows stuck all over somebody."""
    D, P = r["data"], r["parts"]
    rg = random.Random(seed)
    mm = bpy.data.materials.get("marsh") or T.clay("marsh", "#fff4ee", 0.75, 0.2, 0.2, bump=0.04, scale=12)
    for i in range(n):
        pn = rg.choice(["Torso", "Torso", "Torso", "Head", "Right Arm", "Left Arm"])
        bx = dict(Torso=(D.get("tw", 2) / 2, D.get("td", 1) / 2 + 0.1, 0.9), Head=(0.45, 0.62, 0.45)).get(pn, (0.45, 0.55, 0.8))
        o = T._obj("marshmallow", rbox((0.42, 0.42, 0.36), 0.13, 4), mm, P[pn], r["collection"], (rg.uniform(-1, 1) * bx[0], bx[1] + 0.05, rg.uniform(-0.6, 1) * bx[2]))
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        o.rotation_euler = [rg.uniform(-3, 3) for _ in range(3)]


# ------------------------------------------------------------------ townspeople (coat, scarf, hat or hair)

def hair_shell(k, H, mat, length=0.35, front=0.80, grow=0.07, ridges=17):
    """Combed hair: a thick shell with soft strands. length: how far down at the back and sides (studs below the middle)."""
    f = T.on_mesh(H.data, (0, 0, 0))
    B = K.FB("hair")

    def g(u, v, inner=False):
        a = 2 * math.pi * u
        s = math.sin(a)
        w = T.smooth(0.62, 0.30, s)                              # 0 at the forehead, 1 at sides and back
        end = front + (math.pi * 0.5 + 0.22 - front) * w
        t = max(0.002, min(1.0, v * 1.25) * end)
        d = Vector((math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)))
        p = f(d)[0]
        r = grow * (1 + 0.45 * math.cos(ridges * a + 2.5 * math.sin(3 * t))) + (0.05 if inner else 0.09) * (1 - 0.5 * v)
        p = p + d * r
        if v > 0.8:
            p.z -= length * w * (v - 0.8) / 0.2
        return p
    B.grid(g, 120, 40, mat)
    B.grid(lambda u, v: g(u, v, True) - Vector((0, 0, 0)) * 1, 60, 20, mat, flip=True)
    k.fb(B, H)


def town_hat(k, H):
    D = k.D
    hc = k.clay("hair", D.get("hair", "#5a3a22"), 0.6, 0, 0.3, bump=0.05, scale=40, sheen=0.3)
    st = D.get("style", "beanie")
    if st in ("beanie", "nightcap"):
        hair_shell(k, H, hc, D.get("hl", 0.12), 0.95, 0.035)
        kn = k.knit(D.get("hat_tex", "beanie"))
        B = K.FB("beanie")
        T.loft(B, [(0, -0.03, 0.35), (0, -0.04, 0.38), (0, -0.05, 0.55), (0, -0.05, 0.585)], [0.64, 0.70, 0.69, 0.62], [0.64, 0.70, 0.69, 0.62], kn if st == "beanie" else k.knit("cream"), nu=56, su=48, sv=15, sub=4)
        if st == "beanie":
            T.loft(B, [(0, -0.05, 0.50), (0, -0.06, 0.68), (0, -0.08, 0.86), (0, -0.09, 0.98), (0, -0.09, 1.0)], [0.63, 0.62, 0.48, 0.20, 0.02], [0.63, 0.62, 0.48, 0.20, 0.02], kn, nu=56, su=48, sv=15, wr=0.03)
            c = (0, -0.10, 1.10)
        else:                                                # a long floppy one, tip hanging over the shoulder
            T.loft(B, [(0, -0.05, 0.50), (0, -0.07, 0.78), (0.10, -0.12, 1.06), (0.38, -0.16, 1.16), (0.68, -0.16, 0.90), (0.80, -0.14, 0.52)], [0.63, 0.56, 0.36, 0.24, 0.17, 0.08],
                   [0.63, 0.56, 0.36, 0.24, 0.17, 0.08], kn, nu=48, su=36, sv=15, wr=0.05)
            c = (0.81, -0.14, 0.42)
        k.fb(B, H)
        T.strands("pom", T.ell(c, 0.12), T.hair_mat(k.name + "_pom", "#f3ead8", 0.9), 1100, 0.10, 0.009, H, k.col, k.rng, 0.05, 0.5)
    else:
        hair_shell(k, H, hc, D.get("hl", 0.35))
        if st == "bun":
            _obj(k.name + "_bun", T.ell((0, -0.30, 0.78), (0.27, 0.27, 0.24)), hc, H, k.col).data.polygons.foreach_set("use_smooth", [True] * 392)
        if st == "tails":
            B = K.FB("tails")
            for s in (-1, 1):
                B.tube([(s * 0.60, -0.10, 0.18), (s * 0.80, -0.10, 0.16), (s * 0.92, -0.08, -0.10), (s * 0.90, -0.05, -0.42), (s * 0.84, -0.04, -0.60)], [0.10, 0.17, 0.19, 0.15, 0.02], hc, 12)
                B.tube([(s * 0.62, -0.10, 0.18), (s * 0.70, -0.10, 0.17)], [0.13, 0.13], k.clay("tie", "#d23a3a", 0.5, 0), 12)
            k.fb(B, H)
    if D.get("beard"):
        me = T.sculpt("beard", [T.cap([(0.50 * math.sin(a), 0.50 * math.cos(a), -0.42 - 0.03 * math.cos(a)) for a in [math.radians(-75 + 15 * i) for i in range(11)]], [0.13 + 0.05 * math.cos(math.radians(-75 + 15 * i)) for i in range(11)], 12)], 0.035, 3)
        _obj(k.name + "_beard", me, hc, H, k.col)
    if D.get("glasses"):
        B = K.FB("glasses")
        for s in (-1, 1):
            B.tube([(s * 0.21 + 0.19 * math.cos(a), 0.66, 0.02 + 0.19 * math.sin(a)) for a in [i * math.pi / 12 for i in range(25)]], 0.022, k.clay("rim", "#d9a441", 0.3, 0, 0.6), 6)
        k.fb(B, H)


def town_torso(k, To, tw, td):
    D = k.D
    dk, bt = k.cloth("coat2", D["coat2"]), k.clay("button", "#e2ab3e", 0.3, 0, 0.6, 0.4)
    k.box(To, (0.05, 0.03, 1.94), (0.0, td / 2 + 0.005, -0.02), dk, 0.012)
    B = K.FB("btn")
    for i in range(4):
        z = 0.42 - 0.42 * i
        B.tube([(-0.16, td / 2 - 0.02, z), (-0.16, td / 2 + 0.035, z), (-0.16, td / 2 + 0.055, z)], [0.085, 0.085, 0.06], bt, 18)
    sc = k.knit(D.get("scarf", "red"))
    ring = [(0.56 * math.cos(a), 0.46 * math.sin(a) + 0.02, 1.03 + 0.03 * math.sin(2 * a + 1)) for a in [math.radians(20 + 36 * i) for i in range(12)]]
    T.loft(B, ring, [0.17] * 12, [0.15] * 12, sc, nu=20, sub=5, su=12, sv=15, wr=0.05, up=(0, 0, 1))
    k.fb(B, To)
    k.box(To, (0.40, 0.11, 0.86), (0.40, td / 2 + 0.12, 0.56), sc, 0.045)


def town_arm(k, A, s, w):
    D = k.D
    k.box(A, (w * 1.03, 1.03, 1.44), (0, 0, 0.28), k.cloth("coat", D["coat"]), 0.08)
    k.box(A, (w * 1.08, 1.08, 0.24), (0, 0, -0.44), k.cloth("coat2", D["coat2"]), 0.05)
    k.box(A, (w * 0.98, 0.98, 0.44), (0, 0, -0.77), k.knit(D.get("scarf", "red")), 0.09)


def town_leg(k, G, s, w):
    D = k.D
    k.box(G, (w * 1.05, 1.05, 0.66), (s * 0.02, 0, 0.70), k.cloth("coat", D["coat"]), 0.055)
    b, so = k.clay("boot", D.get("boot", "#5a3620"), 0.42, 0, 0.5, bump=0.05, scale=12), k.clay("sole", "#17110e", 0.8, 0)
    k.box(G, (w * 1.05, 1.06, 0.62), (0, 0, -0.65), b, 0.08)
    k.box(G, (w * 1.05, 0.40, 0.34), (0, 0.60, -0.76), b, 0.11)
    k.box(G, (w * 1.09, 1.44, 0.12), (0, 0.18, -0.945), so, 0.035)


def pj_arm(k, A, s, w):
    k.box(A, (w * 1.03, 1.03, 1.50), (0, 0, 0.25), k.m["pj"], 0.09)


def pj_leg(k, G, s, w):
    so = k.knit("cream")
    k.box(G, (w * 1.03, 1.03, 0.42), (0, 0, -0.795), so, 0.09)
    k.box(G, (w * 1.03, 0.32, 0.30), (0, 0.57, -0.855), so, 0.11)


def pj_torso(k, To, tw, td):
    B = K.FB("btn")
    for i in range(4):
        z = 0.62 - 0.44 * i
        B.tube([(0, td / 2 - 0.02, z), (0, td / 2 + 0.03, z), (0, td / 2 + 0.05, z)], [0.08, 0.08, 0.055], k.clay("button", "#f4ead2", 0.4, 0), 18)
    k.fb(B, To)


# ------------------------------------------------------------------ Waffles: a blocky pup

def waffles(name, D):
    k = Kit(name, D)
    tan = k.clay("tan", "#cf8a42", 0.9, 0, 0.15, bump=0.12, scale=38, sheen=0.6)
    dark = k.clay("dark", "#9a5a26", 0.9, 0, 0.15, bump=0.12, scale=38, sheen=0.6)
    cream = k.clay("cream", "#f6e7c8", 0.9, 0, 0.15, bump=0.12, scale=38, sheen=0.6)
    blk, wht = k.clay("black", "#120d0c", 0.2, 0, 0.6, 0.8, bump=0.0), k.m.setdefault("white", K.glow(name + "_flamewhite", "#ffffff", 0.9))
    b = k.joint("body", k.size, (0, 0, 1.02), rbox((0.98, 1.50, 0.86), 0.13, 5), tan)
    k.box(b, (0.80, 1.36, 0.10), (0, 0, -0.41), cream, 0.05)
    k.box(b, (0.74, 0.12, 0.50), (0, 0.72, -0.17), cream, 0.05)
    for i in range(3):                                      # waffle squares on his back: that is why he is called Waffles
        k.box(b, (0.86, 0.075, 0.05), (0, -0.44 + 0.40 * i, 0.43), dark, 0.02)
    for i in (-1, 1):
        k.box(b, (0.075, 1.24, 0.05), (i * 0.20, -0.04, 0.43), dark, 0.02)
    for n, x, y in (("legFL", -0.29, 0.52), ("legFR", 0.29, 0.52), ("legBL", -0.29, -0.52), ("legBR", 0.29, -0.52)):
        g = k.joint(n, b, (x, y, -0.30), rbox((0.34, 0.36, 0.62), 0.07, 4), tan, (0, 0, -0.31))
        k.box(g, (0.38, 0.44, 0.24), (0, 0.03, -0.29), cream, 0.08, seg=4)
    t = k.joint("tail", b, (0, -0.70, 0.26), rbox((0.24, 0.24, 0.62), 0.09, 5), tan, (0, -0.08, 0.28))
    k.box(t, (0.26, 0.26, 0.22), (0, 0, 0.26), cream, 0.09, seg=5)
    h = k.joint("head", b, (0, 0.58, 0.44), rbox((1.16, 0.96, 0.96), 0.15, 5), tan, (0, 0.16, 0.44))
    k.box(h, (0.62, 0.40, 0.42), (0, 0.56, -0.20), cream, 0.12, seg=5)
    k.box(h, (0.24, 0.08, 0.56), (0, 0.465, 0.20), cream, 0.035)
    k.box(h, (0.24, 0.13, 0.16), (0, 0.76, -0.055), blk, 0.06, seg=5)
    B = K.FB("face")
    for s in (-1, 1):
        B.tube([(0, 0.768, -0.16), (0, 0.770, -0.24), (s * 0.06, 0.766, -0.29), (s * 0.15, 0.758, -0.27), (s * 0.18, 0.752, -0.22)], 0.014, blk, 8)
        for (x, z, r, y, m) in ((0.315, 0.10, 0.150, 0.0, blk), (0.27, 0.165, 0.048, 0.022, wht), (0.355, 0.055, 0.024, 0.022, wht)):
            B.tube([(s * 0.315 + (x - 0.315), 0.465 + y, z), (s * 0.315 + (x - 0.315), 0.487 + y, z), (s * 0.315 + (x - 0.315), 0.499 + y, z)], [r, r, r * 0.82], m, 28)
    k.fb(B, h)
    k.box(h, (0.17, 0.05, 0.20), (0.0, 0.75, -0.37), k.clay("tongue", "#ec7d86", 0.35, 0, 0.5, 0.3), 0.024, seg=4)
    for s, up in ((-1, 0), (1, 1)):                          # one ear up, one ear down
        e = k.joint("ear%d" % s, h, (s * 0.44, 0, 0.44), rbox((0.40, 0.20, 0.56), 0.085, 4), dark, (s * 0.02, 0, 0.24) if up else (s * 0.20, 0.03, -0.20))
        e.rotation_euler = (0, math.radians(s * (10 if up else 168)), 0)
        if up:
            k.box(e, (0.22, 0.05, 0.34), (0, 0.095, -0.02), k.clay("inear", "#f0b9a4", 0.9, 0), 0.024)
    sc = k.knit("red")
    k.box(b, (1.14, 0.52, 0.34), (0, 0.60, 0.30), sc, 0.10)
    k.box(b, (0.28, 0.11, 0.54), (0.30, 0.84, 0.02), sc, 0.04)
    return dict(k.rig("dog", "body"))


DESIGNS = {
    "otto": dict(size=0.90, skin="#b0703f", faces="otto", shirt=otto_shirt, tuv=KNIT, tu0=15.5, trouser=lambda k, s: k.m.setdefault("pj", T.flannel(k.name + "_pj", "#c23a33", "#f1e4cc", "#8f2424")),
                 torso=otto_torso, arm=otto_arm, leg=otto_leg, hat=otto_hat, rest="happy"),
    "twig": dict(size=1.22, tw=1.72, td=0.92, lw=0.80, gw=0.86, skin="#e6b592", faces="twig", shirt=lambda k: k.cloth("coat", "#2f6873"), trouser=lambda k, s: k.cloth("trs", "#4b4038"),
                 under=lambda k: k.cloth("coat2", "#234d56"), torso=twig_torso, arm=twig_arm, leg=twig_leg, hat=twig_hat, rest="sus"),
    "mudge": dict(size=0.98, tw=2.55, td=1.42, lw=1.16, gw=1.20, hs=1.10, skin="#dda07c", faces="mudge", shirt=lambda k: k.clay("puffer", "#6d489b", 0.33, 0, 0.5, 0.3, bump=0.05, scale=5),
                  trouser=lambda k, s: k.cloth("trs", "#3b4550"), under=lambda k: k.clay("puffer2", "#4b2f70", 0.4, 0, 0.4), torso=mudge_torso, arm=mudge_arm, leg=mudge_leg, hat=mudge_hat, rest="evil"),
    "waffles": dict(size=1.0, animal=waffles),
}
DESIGNS["otto_out"] = dict(DESIGNS["otto"], boots=True)


def _town(size, skin, coat, coat2, **kw):
    return dict(dict(size=size, skin=skin, faces="town", coat=coat, coat2=coat2, shirt=lambda k: k.cloth("coat", coat), trouser=lambda k, s: k.cloth("trs", kw.get("trs", "#3a3432")), under=lambda k: k.cloth("coat2", coat2),
                     torso=town_torso, arm=town_arm, leg=town_leg, hat=town_hat, rest="happy"), **kw)


DESIGNS["mudge_m"] = dict(DESIGNS["mudge"], marsh=20)               # after the marshmallow cannon
DESIGNS.update(
    otto_mum=_town(1.10, "#a8683a", "#8a3550", "#652439", style="bun", hair="#2c1a10", hl=0.10, scarf="cream", rest="happy"),
    otto_dad=_town(1.18, "#9c5f34", "#3f5d3a", "#2c432a", style="beanie", hat_tex="mudge_rib", hair="#241610", beard=True, scarf="mudge_rib"),
    granny=_town(0.98, "#f0c8ac", "#5b4a86", "#433466", style="bun", hair="#d9d6d2", hl=0.16, scarf="scarf_twig", glasses=True),
    baker=_town(1.12, "#e6b08c", "#b06a2c", "#84491b", style="beanie", hat_tex="red", hair="#7a4a24", scarf="otto_plain", tw=2.3, td=1.2),
    tilly=_town(0.88, "#f3cdb0", "#e2b32f", "#b5861a", style="tails", hair="#c4622a", hl=0.10, scarf="red", boot="#c23a33"),
    pj_kid=dict(size=0.86, skin="#f1c7a6", faces="town", shirt=lambda k: k.m.setdefault("pj", T.flannel(k.name + "_pj", "#3d6fb3", "#eaf1f7", "#26497d")), trouser=lambda k, s: k.m["pj"],
                torso=pj_torso, arm=pj_arm, leg=pj_leg, hat=town_hat, style="nightcap", hat_tex="red", hair="#d9a94f", hl=0.10, rest="shock"))


def build(design, name=None):
    if design not in DESIGNS:                                    # the fairy-tale cast (Bogg, Pickles, Prettyville)
        import fairykit
        DESIGNS.update(fairykit.DESIGNS)
    D = dict(DESIGNS[design])
    name = name or design
    r = D["animal"](name, D) if D.get("animal") else body(name, D)
    if D.get("marsh"):
        add_marsh(r, D["marsh"])
    return r
