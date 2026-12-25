"""Props for the snowy-mansion story ("That's Not Santa"), film quality. Registered through filmprops.FILM, used in plans as
{"prop": name, "pos": [x, y, z], "args": {...}}. Times are segment seconds ("wN" works in plans).

toon          any own character (blockkit design) as a puppet. args: who, pose [[t, {joint: [rx, ry, rz], "loc": [x, y, z], "rot": [x, y, z]}], ...],
              faces [[t, face], ...], shake (degrees of shivering), shakes [[t0, t1]], flat (0.05 = pancake), wrapped (gift paper), stuck (marshmallows)
pup           Waffles. args: moves [[t, "sit" | "stand" | "run" | "tug" | "growl" | "bark"], ...], head [[t, [nod, tilt, turn]], ...], wag, rope
van           the burglars' van. args: doors [[t, deg]], lights (True)
snowball      args: r, roll [[t, deg], ...]
cannon        marshmallow cannon on a toy wagon. args: fire [t, ...], aim [dx, dy, dz] (where they go), power
chandelier    args: swing [[t, deg], ...] (decaying swing after each hit: kick [[t, deg]])
rug           trampoline rug. args: hit [t, ...]
front_doors   the mansion's double doors, seen from inside (they open into the room). args: open [[t, deg]]
hearth        the fire. args: keys [[t, 0..1]], energy; smoke [[t, 0..1]]
snow_pile     args: r, h, grow [[t, 0..1]]
prints        wet black boot prints. args: pts [[x, y, yaw], ...], at [t of the first, step]
boots         legs with big black boots coming down a chimney. args: legs [[t, x, y, yaw, bend], ...], top, floor
glove         a long black arm. args: length, curl
roof_thing    the dark shape on the roof. args: rise [[t, 0..1]]
puffs         a burst of snow or feathers. args: at [t, ...], n, r, color, up
poster        WANTED poster (the two burglars)
rolls         four rolls of wrapping paper; args: show [t, ...]
"""
import math
import os
import random

import bpy
from mathutils import Euler, Vector, noise

import blockkit as BK
import filmkit as K
import sets as S
import toonkit as T

END = 270


def fps():
    return bpy.context.scene.render.fps


def sm(a, b, x):
    x = 0.0 if x <= a else 1.0 if x >= b else (x - a) / (b - a)
    return x * x * (3 - 2 * x)


def lerpk(keys, t, ease=True):
    """keys [[t, number or list], ...] -> value at t."""
    ks = keys
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t < b:
            u = (t - a) / max(1e-6, b - a)
            u = u * u * (3 - 2 * u) if ease else u
            return [p + (q - p) * u for p, q in zip(va, vb)] if isinstance(va, (list, tuple)) else va + (vb - va) * u
    return ks[-1][1]


def fl(ks):
    return [[float(k[0]), [float(q) for q in k[1]] if isinstance(k[1], (list, tuple)) else float(k[1])] for k in ks]


def empty(name, loc, parent):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.parent = loc, parent
    return e


def key(o, *props, f):
    for p in props:
        o.keyframe_insert(p, frame=f)


def swap(obs, seq):
    """obs {name: object}; seq [[t, name], ...]: only the current one is visible (by scale, so prop show/hide still works)."""
    cur, on = 0, None
    base = {n: tuple(o.scale) for n, o in obs.items()}
    for f in range(1, END):
        t = (f - 1) / fps()
        now = [n for s, n in seq if s <= t + 1e-6][-1]
        if now != on:
            for n, o in obs.items():
                if f > 1:
                    o.scale = base[n] if n == on else (0, 0, 0)
                    key(o, "scale", f=f - 1)
                o.scale = base[n] if n == now else (0, 0, 0)
                key(o, "scale", f=f)
            on = now


# ------------------------------------------------------------------ puppets

JN = dict(ra="Right Arm", la="Left Arm", rl="Right Leg", ll="Left Leg", head="Head", torso="Torso")


def paper_mat():
    m = bpy.data.materials.get("gift_paper")
    if m:
        return m
    m, nt, b = T._nt("gift_paper")
    L, N = nt.links.new, nt.nodes.new
    tc, vo, mp = N("ShaderNodeTexCoord"), N("ShaderNodeTexVoronoi"), N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 2.4, 1)
    L(tc.outputs["UV"], mp.inputs[0]); L(mp.outputs[0], vo.inputs["Vector"])
    vo.voronoi_dimensions = "2D"
    vo.inputs["Randomness"].default_value = 0.15
    r = N("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0, S.hexcol("#f5ead0"), 0.22, S.hexcol("#b3202a")
    L(vo.outputs["Distance"], r.inputs[0]); L(r.outputs[0], b.inputs["Base Color"])
    T._set(b, Roughness=0.35, Specular_IOR_Level=0.5)
    nz, bp = N("ShaderNodeTexNoise"), N("ShaderNodeBump")
    nz.inputs["Scale"].default_value = 2.2
    L(tc.outputs["Object"], nz.inputs["Vector"]); L(nz.outputs["Fac"], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.6, 0.2
    L(bp.outputs[0], b.inputs["Normal"])
    return m


def toon(k, who="otto", pose=None, faces=None, shake=0.0, shakes=None, flat=None, wrapped=False, stuck=0, hold=None, nolegs=False):
    nm = "%s_%d" % (who, len(bpy.data.collections))
    r = BK.build(who, nm)
    r["root"].parent = k.root
    D, J, P = r["data"], r["joints"], r["parts"]
    size = r["root"].children[0]
    for n, o in J.items():
        o.rotation_mode = "XZY" if ("Arm" in n or "Leg" in n) else "XYZ"
    on = None
    if faces:
        H = P["Head"]
        obs = {}
        for _, f in faces:
            if f in obs:
                continue
            o = H if not obs else H.copy()
            if obs:
                o.data = H.data.copy()
                r["collection"].objects.link(o)
            m = H.data.materials[0].copy() if obs else H.data.materials[0]
            o.data.materials[0] = m
            for q in m.node_tree.nodes:
                if q.type == "TEX_IMAGE":
                    q.image = bpy.data.images.load(BK.face_path(D, f), check_existing=True)
            obs[f] = o
        if len(obs) > 1:
            hub = empty(nm + "_hub", H.location, H.parent)       # hair and hat must not vanish with one face
            for c in list(H.children):
                c.parent = hub
            hub.scale = H.scale
            on = hub
            swap(obs, [[float(t), f] for t, f in faces])
    if wrapped:
        tw, td = D.get("tw", 2.0), D.get("td", 1.0)
        To = P["Torso"]
        for n in ("Left Arm", "Right Arm"):
            J[n].scale = (0.01,) * 3
        w, d = tw + 1.15, max(td + 0.75, 1.75)
        pm, rb = paper_mat(), T.clay(nm + "_ribbon", "#f0c04c", 0.3, 0, 0.6, 0.4)
        T._obj(nm + "_wrap", BK.rbox((w, d, 3.7), 0.16, 4, bulge=0.04), pm, To, r["collection"], (0, 0, -0.95))
        for z in (0.25, -1.9):
            T._obj(nm + "_rib", BK.rbox((w * 1.045 + 0.05, d * 1.045 + 0.05, 0.30), 0.03), rb, To, r["collection"], (0, 0, z))
        T._obj(nm + "_rib", BK.rbox((0.34, d * 1.045 + 0.06, 3.8), 0.03), rb, To, r["collection"], (0, 0, -0.95))
        tape = T.clay(nm + "_tape", "#e9dfc3", 0.2, 0, 0.6)
        for x, z, a in ((0.8, -0.5, 24), (-0.85, -1.2, -18), (0.75, -2.35, -30)):
            o = T._obj(nm + "_tape", BK.rbox((0.75, 0.03, 0.22), 0.01), tape, To, r["collection"], (x, d / 2 * 1.03 + 0.03, z))
            o.rotation_euler = (0, math.radians(a), 0)
        B = K.FB("bowtop")
        K.bow(B, T.clay(nm + "_bow", "#f0c04c", 0.3, 0, 0.6, 0.4), (0, d / 2 * 1.05 + 0.12, 0.30), 0.85)
        T._fb_objs(B, To, r["collection"])
        B = K.FB("bowhat")                                       # and one on top
        K.bow(B, T.clay(nm + "_bow2", "#d2242e", 0.3, 0, 0.6, 0.4), (0, 0.1, 0), 1.0)
        top = T._fb_objs(B, on or P["Head"], r["collection"])   # on the hub: a face change must not hide it
        for o in (top or []):
            o.location = (0, 0, D.get("bow_z", 1.12))
    if nolegs:                                                   # sitting in a bathtub
        for n in ("Left Leg", "Right Leg"):
            J[n].scale = (0.01,) * 3
    if stuck:                                                    # marshmallows stuck all over
        BK.add_marsh(r, int(stuck))
    if flat:                                                     # squashed like a pancake, lying on the back
        size.rotation_euler = (math.radians(90), 0, 0)
        size.scale = (D["size"] * 1.12, D["size"] * float(flat), D["size"] * 1.08)
        size.location = (0, 0, 0.20)
    ks = [[float(t), p] for t, p in (pose or [])]
    zero = [0.0, 0.0, 0.0]
    if ks or shake or shakes:
        ks = ks or [[0.0, {}]]
        full, cur = [], {}
        for t, p in ks:
            cur = dict(cur, **{JN.get(a, a): [float(q) for q in v] for a, v in p.items()})
            full.append([t, dict(cur)])
        names = set().union(*[set(p) for _, p in full]) | ({"Torso"} if shake or shakes else set())
        for f in range(1, END):
            t = (f - 1) / fps()
            sh = shake * (1 if not shakes else max([1.0 if float(a) <= t <= float(b) else 0.0 for a, b in shakes]))
            for n in names:
                v = lerpk([[q, p.get(n, zero)] for q, p in full], t)
                if n == "loc":
                    r["root"].location = v
                    key(r["root"], "location", f=f)
                elif n == "rot":
                    r["root"].rotation_euler = [math.radians(q) for q in v]
                    key(r["root"], "rotation_euler", f=f)
                else:
                    e = list(v)
                    if n == "Torso" and sh:
                        e[1] += sh * math.sin(t * 61) + 0.4 * sh * math.sin(t * 93)
                        e[2] += 0.6 * sh * math.sin(t * 71 + 1)
                    J[n].rotation_euler = [math.radians(q) for q in e]
                    key(J[n], "rotation_euler", f=f)
    return r


def twist(B, pts, r):
    """A real rope: three strands wound round each other along pts."""
    m = bpy.data.materials.get("twist_rope") or T.clay("twist_rope", "#c49a5a", 0.9, 0, 0.1, bump=0.5, scale=30)
    P = [Vector([float(q) for q in p]) for p in pts]
    fine = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        n = max(3, int((c - b).length / (r * 1.1)))
        for j in range(n):
            t = j / n
            fine.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine.append(P[-1])
    u = (fine[1] - fine[0]).normalized().cross(Vector((0.31, 0.2, 0.93))).normalized()
    strands, L = ([], [], []), 0.0
    for i, p in enumerate(fine):
        t = (fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        L += (p - fine[i - 1]).length if i else 0
        for s in range(3):
            q = L / r * 0.62 + s * 2.0944
            strands[s].append(p + (u * math.cos(q) + w * math.sin(q)) * r * 0.55)
    for s in strands:
        B.tube(s, r * 0.62, m, 8)


def pup(k, moves=None, head=None, wag=1.0, rope=False, bark=(), helmet=False):
    r = BK.build("waffles", "waffles_%d" % len(bpy.data.collections))
    r["root"].parent = k.root
    J = r["joints"]
    mv = [[float(t), m] for t, m in (moves or [[0, "stand"]])]
    hk = fl(head or [[0, [0, 0, 0]]])
    if rope:
        B = K.FB("bite")
        twist(B, [(-1.5, 0.80, 0.02), (-0.5, 0.96, 0.13), (0, 1.00, 0.14), (0.5, 0.96, 0.13), (1.2, 0.80, -0.05), (1.6, 0.6, -0.9)], 0.085)
        T._fb_objs(B, J["head"], r["collection"])
    if helmet:                                                   # a cooking pot as a helmet
        B = K.FB("pot")
        st = K.flat("potsteel", "#aab0b8", 0.22, 0.6, 0.9)
        B.tube([(0, 0.12, 0.76), (0, 0.12, 0.78), (0, 0.12, 0.86), (0, 0.12, 0.90), (0, 0.12, 1.34), (0, 0.14, 1.44), (0, 0.14, 1.46)], [0.70, 0.84, 0.84, 0.75, 0.73, 0.62, 0.05], st, 34)
        B.tube([(0.70, 0.14, 1.16), (1.0, 0.14, 1.20), (1.70, 0.14, 1.28)], [0.07, 0.09, 0.12], T.clay("pothandle", "#17181a", 0.5, 0), 10)
        T._fb_objs(B, J["head"], r["collection"])
    ear = {n: tuple(J[n].rotation_euler) for n in ("ear1", "ear-1")}
    # the angry face, only while he growls: slanted brows, a snarl with little teeth, no tongue
    snarl, tongue = None, [o for o in r["collection"].objects if o.type == "MESH" and any(m and "tongue" in m.name for m in o.data.materials)]
    if any(m == "growl" for _, m in mv):
        snarl = empty("snarl", (0, 0.16, 0.44), J["head"])
        dk, tn, wh, red = T.clay("sn_dark", "#2a140c", 0.6, 0), T.clay("sn_tan", "#b87632", 0.9, 0, 0.15, bump=0.12, scale=38), T.clay("sn_white", "#fbf6ea", 0.35, 0), T.clay("sn_mouth", "#3a0d10", 0.6, 0)
        B = K.FB("snarl")
        for q in (-1, 1):
            B.box((q * 0.315, 0.505, 0.235), (0.40, 0.09, 0.17), tn, (0, q * -20, 0), ch=0.03)
            B.box((q * 0.310, 0.545, 0.175), (0.40, 0.06, 0.055), dk, (0, q * -20, 0), ch=0.015)
        B.box((0, 0.765, -0.285), (0.46, 0.05, 0.17), red, ch=0.03)
        for i in range(5):
            x = -0.18 + 0.09 * i
            L = 0.11 if i in (0, 4) else 0.065
            B.tube([(x, 0.795, -0.205), (x, 0.80, -0.205 - L * 0.6), (x, 0.80, -0.205 - L)], [0.042, 0.032, 0.004], wh, 8)
        for i in range(4):
            x = -0.135 + 0.09 * i
            B.tube([(x, 0.795, -0.365), (x, 0.80, -0.32)], [0.034, 0.004], wh, 8)
        T._fb_objs(B, snarl, r["collection"])

    def state(m, t):
        """-> body z, body pitch, back legs, front legs (degrees, front = up), head nod, tail"""
        if m == "sit":
            return dict(z=-0.20 + 0.01 * math.sin(t * 5), p=30, fl=-30, bl=48, h=-26, y=-0.1)
        if m == "run":
            a = t * 21
            return dict(z=0.20 * abs(math.sin(a / 2)), p=7 * math.sin(a), fl=42 * math.sin(a), bl=-42 * math.sin(a), h=-6 * math.sin(a), ears=26 * abs(math.sin(a / 2)))
        if m == "tug":
            a = t * 17
            return dict(z=-0.10, p=9 + 2 * math.sin(a), fl=38, bl=24, h=-6 + 9 * math.sin(a), y=-0.12 * math.sin(a), tilt=7 * math.sin(a * 0.5))
        if m == "growl":
            return dict(z=-0.09, p=-9, fl=14, bl=-8, h=14 + 0.8 * math.sin(t * 60), ears=-34, tremble=1.0)
        if m == "bark":
            q = (t * 2.6) % 1.0
            b = math.exp(-q * 7)
            return dict(z=0.16 * b, p=8 * b, h=-22 * b, ears=20 * b)
        return dict(z=0.015 * math.sin(t * 5))
    for f in range(1, END):
        t = (f - 1) / fps()
        i = max(j for j, (s, _) in enumerate(mv) if s <= t or j == 0)
        st = state(mv[i][1], t)
        if i and t - mv[i][0] < 0.16:
            u, o = sm(0, 0.16, t - mv[i][0]), state(mv[i - 1][1], t)
            st = {q: o.get(q, 0) * (1 - u) + st.get(q, 0) * u for q in set(st) | set(o)}
        g = lambda q: st.get(q, 0.0)
        tr = g("tremble") * 0.012 * math.sin(t * 88)
        b = J["body"]
        b.location = (tr, g("y"), 1.02 + g("z"))
        b.rotation_euler = (math.radians(g("p")), 0, 0)
        for n, q, ph in (("legFL", "fl", 0), ("legFR", "fl", 1), ("legBL", "bl", 0), ("legBR", "bl", 1)):
            v = g(q) * (0.86 if ph and mv[i][1] == "run" else 1)
            J[n].rotation_euler = (math.radians(v - 0 * g("p")), 0, 0)
            key(J[n], "rotation_euler", f=f)
        nod, tilt, turn = lerpk(hk, t)
        J["head"].rotation_euler = (math.radians(g("h") + nod), math.radians(tilt + g("tilt")), math.radians(turn))
        J["tail"].rotation_euler = (math.radians(-12 if mv[i][1] != "growl" else 26), 0, math.radians(wag * 30 * math.sin(t * 19)))
        for n in ear:
            s = 1 if n == "ear1" else -1
            J[n].rotation_euler = (ear[n][0], ear[n][1] + math.radians(s * g("ears")), ear[n][2])
            key(J[n], "rotation_euler", f=f)
        key(b, "location", "rotation_euler", f=f)
        key(J["head"], "rotation_euler", f=f)
        if snarl:
            on = mv[i][1] == "growl"
            snarl.scale = (1, 1, 1) if on else (0.0001,) * 3
            key(snarl, "scale", f=f)
            for o in tongue:
                o.scale = (0.0001,) * 3 if on else (1, 1, 1)
                key(o, "scale", f=f)
        key(J["tail"], "rotation_euler", f=f)
    return r


# ------------------------------------------------------------------ things

def marsh():
    return bpy.data.materials.get("marsh") or T.clay("marsh", "#fff4ee", 0.75, 0.2, 0.2, bump=0.04, scale=12)


def text_ob(s, size, loc, rot, mat, parent, depth=0.03, font="Montserrat-900.ttf"):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, depth, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(os.path.join(BK.ROOT, "assets", "fonts", font), check_existing=True)
    o = bpy.data.objects.new("txt", cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat)
    o.parent, o.location, o.rotation_euler = parent, loc, [math.radians(q) for q in rot]
    return o


def van(k, doors=None, lights=True):
    """Beat-up panel van, front toward +x (screen left), 11 long. A door on the near side slides open? No: it hinges."""
    col = bpy.context.scene.collection
    r = k.root
    body, dk = T.clay("van_body", "#8c8f6a", 0.42, 0, 0.5, 0.35, bump=0.05, scale=2.2), T.clay("van_dark", "#1a1c1e", 0.6, 0)
    rust, chrome, tyre = K.film_mat("van_rust", "rock", 3.0, "#7a3f1e", 0.9, 1.2, bump=0.6, rough=0.9), K.flat("van_chrome", "#b9bdc4", 0.25, 0.6, 0.9), T.clay("van_tyre", "#17181a", 0.85, 0, bump=0.1, scale=9)
    glass = K.flat("van_glass", "#0f1722", 0.08, 0.9)
    ob = lambda size, loc, m, bev=0.12, **a: T._obj("van", BK.rbox(size, bev, 4, **a), m, r, col, loc)
    ob((7.6, 4.6, 4.6), (-1.6, 0, 3.55), body, 0.42)
    ob((3.2, 4.5, 2.2), (3.4, 0, 2.30), body, 0.38)
    c = ob((2.6, 4.3, 2.5), (2.5, 0, 4.55), body, 0.36)
    for s in (-1, 1):
        ob((1.5, 0.08, 1.35), (2.75, s * 2.16, 4.75), glass, 0.03)
        ob((1.4, 0.35, 1.3), (3.35, s * 2.12, 1.35), dk, 0.3)
        ob((1.4, 0.35, 1.3), (-3.7, s * 2.17, 1.35), dk, 0.3)
        ob((3.4, 0.06, 0.5), (-1.4 + s * 0.6, s * 2.30, 1.55), rust, 0.02)
        for x in (3.35, -3.7):
            B = K.FB("wheel")
            B.tube([(x, s * 1.75, 0.95), (x, s * 1.82, 0.95), (x, s * 2.32, 0.95), (x, s * 2.40, 0.95)], [0.80, 0.95, 0.95, 0.80], tyre, 28)
            B.tube([(x, s * 2.36, 0.95), (x, s * 2.44, 0.95)], [0.50, 0.40], chrome, 18)
            B.build(parent=r)
        ob((0.10, 0.75, 0.75), (5.0, s * 1.55, 2.45), chrome, 0.05)
        B = K.FB("lampv")
        B.tube([(5.0, s * 1.55, 2.45), (5.09, s * 1.55, 2.45)], [0.33, 0.30], K.glow("fk_flamehead", "#ffe2a0", 14.0) if lights else glass, 20)
        B.build(parent=r)
    ws = ob((0.08, 3.7, 1.6), (3.78, 0, 4.75), glass, 0.03)
    ws.rotation_euler = (0, math.radians(-6), 0)
    ob((0.45, 4.7, 0.5), (5.05, 0, 1.25), chrome, 0.15)
    ob((0.45, 4.7, 0.5), (-5.45, 0, 1.25), chrome, 0.15)
    for i in range(5):
        ob((0.08, 2.0, 0.10), (5.02, 0, 2.05 + 0.2 * i), dk, 0.02)
    w = T.clay("van_txt", "#f3ead2", 0.6, 0)
    for s in (1, -1):
        text_ob("NOT", 0.95, (-1.7, s * 2.325, 4.75), (90, 0, 180 if s > 0 else 0), w, r, 0.01)
        text_ob("BURGLARS", 0.95, (-1.7, s * 2.325, 3.85), (90, 0, 180 if s > 0 else 0), w, r, 0.01)
        text_ob("(honest)", 0.50, (-1.7, s * 2.325, 3.15), (90, 0, 180 if s > 0 else 0), w, r, 0.01, "Fredoka-var.ttf")
    B = K.FB("vansnow")
    sn = K.snow_mat()
    for (cx, cy, z, sx, sy) in ((-1.6, 0, 5.82, 3.6, 2.15), (2.7, 0, 5.75, 1.0, 1.9), (4.35, 0, 3.36, 0.7, 2.0)):
        B.grid(lambda u, v, cx=cx, cy=cy, z=z, sx=sx, sy=sy: (cx + (2 * u - 1) * sx, cy + (2 * v - 1) * sy, z + 0.38 * ((1 - abs(2 * u - 1) ** 5) * (1 - abs(2 * v - 1) ** 5)) ** 0.6 * (1 + 0.5 * noise.noise((u * sx * 2, v * 4, z)))), 26, 18, sn)
    B.tube([(-4.9, -1.2, 0.9), (-5.7, -1.2, 0.85)], 0.14, dk, 10)
    B.build(parent=r)
    if lights:
        for s in (-1, 1):
            L = bpy.data.lights.new("headlight", "SPOT")
            L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = 9000, S.hexcol("#ffdf9e")[:3], math.radians(58), 0.6, 0.25
            o = bpy.data.objects.new("headlight", L)
            col.objects.link(o)
            o.parent, o.location, o.rotation_euler = r, (5.2, s * 1.55, 2.45), (0, math.radians(-84), 0)


def snowball(k, r=4.0, roll=None):
    hub = empty("ballhub", (0, 0, 0), k.root)
    B = K.FB("ball")
    sn = K.snow_mat("fk_snowball", 0.9, "#eef3fb")

    def f(u, v):
        d = Vector((math.cos(6.2832 * u) * math.sin(math.pi * v), math.sin(6.2832 * u) * math.sin(math.pi * v), math.cos(math.pi * v)))
        return d * r * (1 + 0.055 * noise.noise(d * 2.2) + 0.03 * noise.noise(d * 6) + 0.012 * noise.noise(d * 17))
    B.grid(f, 110, 60, sn, flip=True)
    rg = random.Random(2)
    pine, wood = S.mat("ball_twig", "#4a3324", 0.8), K.winter_mats()["fir"]
    for i in range(16):                                          # sticks and pine tufts it picked up
        d = Vector((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized()
        o = d.orthogonal().normalized()
        p = d * r * 0.97
        B.tube([p, p + d * 0.35 + o * 0.25, p + d * 0.55 + o * 0.9], [0.07, 0.05, 0.02], pine if i % 2 else wood, 6)
    B.build(parent=hub)
    ks = fl(roll or [[0, 0]])
    for f_ in range(1, END):
        hub.rotation_euler = (math.radians(lerpk(ks, (f_ - 1) / fps(), False)), 0, 0.3)
        key(hub, "rotation_euler", f=f_)


def ballistic(p0, v, t, g=26.0):
    return p0 + v * t - Vector((0, 0, 0.5 * g * t * t))


def cannon(k, fire=(), aim=(0, -14, 1), power=1.0, n=9, burst=0.75):
    """Red toy wagon with a stove-pipe barrel pointing to local -y... aim: where the marshmallows land (local studs)."""
    r, col = k.root, bpy.context.scene.collection
    red, blk, steel, wood = T.clay("wag_red", "#c2282c", 0.3, 0, 0.6, 0.5), T.clay("wag_blk", "#1b1c1e", 0.7, 0), K.flat("wag_steel", "#8f959c", 0.35, 0.6, 0.9), K.mats()["planks"]
    aim = Vector([float(q) for q in aim])
    yaw = math.atan2(-aim.x, aim.y)
    hub = empty("wag", (0, 0, 0), r)
    hub.rotation_euler = (0, 0, yaw)                            # barrel along local +y of the hub
    ob = lambda size, loc, m, bev=0.05: T._obj("wag", BK.rbox(size, bev), m, hub, col, loc)
    ob((1.9, 3.0, 0.16), (0, 0, 0.75), red)
    for s in (-1, 1):
        ob((0.12, 3.0, 0.45), (s * 0.95, 0, 0.95), red)
        ob((1.9, 0.12, 0.45), (0, s * 1.5, 0.95), red)
    B = K.FB("wag")
    for x in (-1, 1):
        for y in (-1.0, 1.0):
            B.tube([(x * 0.95, y, 0.42), (x * 1.02, y, 0.42), (x * 1.22, y, 0.42), (x * 1.26, y, 0.42)], [0.34, 0.42, 0.42, 0.34], blk, 22)
            B.tube([(x * 1.24, y, 0.42), (x * 1.30, y, 0.42)], [0.2, 0.15], steel, 14)
    B.build(parent=hub)
    bar = empty("barrel", (0, -0.6, 1.55), hub)
    B = K.FB("barrel")
    B.tube([(0, -1.0, 0), (0, -0.9, 0), (0, 2.6, 0), (0, 2.75, 0), (0, 3.02, 0), (0, 3.04, 0)], [0.35, 0.55, 0.55, 0.62, 0.84, 0.80], steel, 30, cap=False)
    B.tube([(0.77 * math.cos(q), 3.04, 0.77 * math.sin(q)) for q in [i * math.pi / 18 for i in range(37)]], 0.10, K.mats()["brass"], 10)
    B.tube([(0, 3.0, 0), (0, 2.6, 0), (0, 2.3, 0)], [0.72, 0.55, 0.50], K.mats()["dark"], 30, cap=False)
    for y in (-0.5, 0.7, 1.9):
        B.tube([(0, y, 0), (0, y + 0.16, 0)], 0.60, K.mats()["brass"], 30)
    B.tube([(0, 2.3, 0), (0, 2.31, 0)], 0.5, K.mats()["dark"], 20)
    B.tube([(0, -0.2, 0.5), (0, -0.2, 1.0), (0, -0.2, 1.7)], [0.22, 0.30, 0.75], red, 20, cap=False)   # hopper
    mm = marsh()
    B.build(parent=bar)
    rg = random.Random(4)
    for i in range(12):
        o = T._obj("hop", BK.rbox((0.36, 0.36, 0.32), 0.11, 3), mm, bar, col, (rg.uniform(-.4, .4), -0.2 + rg.uniform(-.4, .4), 1.55 + rg.uniform(0, .3)))
        o.rotation_euler = [rg.uniform(-3, 3) for _ in range(3)]
    for x_, z_, q_ in ((-0.20, -0.16, 0.3), (0.22, -0.12, 1.2), (0.02, 0.22, 2.1)):          # loaded: marshmallows looking out of the barrel
        o = T._obj("load", BK.rbox((0.42, 0.42, 0.38), 0.13, 3), mm, bar, col, (x_, 2.72, z_))
        o.rotation_euler = (q_, q_ * 0.6, q_ * 1.7)
    elev = math.radians(16)
    fire = [float(t) for t in fire]
    for f in range(1, END):
        t = (f - 1) / fps()
        kick = sum(math.exp(-(t - q) * 9) for q in fire if t >= q)
        bar.rotation_euler = (elev + 0.16 * kick, 0, 0)
        bar.location = (0, -0.6 - 0.5 * kick, 1.55)
        hub.location = Vector((math.sin(yaw), -math.cos(yaw), 0)) * 0.4 * kick
        key(bar, "rotation_euler", "location", f=f)
        key(hub, "location", f=f)
    dist = Vector((aim.x, aim.y, 0)).length
    d2 = Vector((aim.x, aim.y, 0)).normalized()
    muzzle = d2 * 2.4 + Vector((0, 0, 2.4))
    side = d2.cross(Vector((0, 0, 1)))
    for q in fire:
        for i in range(n):
            t0 = q + burst * i / n
            tf = 0.34 + 0.06 * rg.random()
            goal = aim + side * rg.uniform(-0.8, 0.8) + Vector((0, 0, rg.uniform(-0.9, 1.0)))
            v = (goal - muzzle) / tf + Vector((0, 0, 0.5 * 26 * tf))
            o = T._obj("shot", BK.rbox((0.52, 0.52, 0.46), 0.16, 4), mm, r, col, muzzle)
            rv = Vector([rg.uniform(-9, 9) for _ in range(3)])
            hit = goal
            bv = Vector((rg.uniform(-3, 3), 0, rg.uniform(1, 5))) - d2 * rg.uniform(2, 6)
            f0 = int(t0 * fps())
            for f in range(max(1, f0 - 1), min(END, f0 + 60)):
                t = (f - 1) / fps() - t0
                if t < 0:
                    p, sc = muzzle, 0.0
                elif t < tf:
                    p, sc = ballistic(muzzle, v, t), 1.0
                else:
                    p, sc = ballistic(hit, bv, t - tf), 1.0
                    if p.z < 0.2 - k.root.location.z:
                        p.z = 0.2 - k.root.location.z
                o.location, o.scale, o.rotation_euler = p, (sc,) * 3, rv * min(t, 1.0)
                key(o, "location", "scale", "rotation_euler", f=f)


def swing_keys(o, kick, axis=0, w=4.6, damp=0.9):
    for f in range(1, END):
        t = (f - 1) / fps()
        v = sum(float(a) * math.exp(-(t - float(q)) * damp) * math.sin((t - float(q)) * w) for q, a in kick if t >= float(q))
        e = [0, 0, 0]
        e[axis] = math.radians(v)
        o.rotation_euler = e
        key(o, "rotation_euler", f=f)


def chandelier(k, kick=(), drop=6.0, lit=True, energy=2600.0, rider=None):
    """Big brass ring with 10 candles; hangs `drop` studs below the prop's position (the ceiling)."""
    m = K.mats()
    hub = empty("chand", (0, 0, 0), k.root)
    B = K.FB("chand")
    br = K.flat("ch_brass", "#c8963c", 0.28, 0.6, 0.9)
    for i in range(int(drop / 0.42) - 2):
        z = -0.3 - 0.42 * i
        B.tube([(0.10 * math.cos(a) * (i % 2), 0.10 * math.cos(a) * (1 - i % 2), z - 0.2 + 0.24 * math.sin(a)) for a in [q * math.pi / 5 for q in range(11)]], 0.035, br, 5)
    z = -drop
    for R, zz, n in ((3.1, z, 10), (1.7, z + 1.3, 6)):
        B.tube([(R * math.cos(a), R * math.sin(a), zz) for a in [q * math.pi / 24 for q in range(49)]], 0.13, br, 10)
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = R * math.cos(a), R * math.sin(a)
            B.tube([(x * 0.05, y * 0.05, z + 2.8), (x * 0.5, y * 0.5, zz + 0.4), (x, y, zz)], [0.05, 0.05, 0.06], br, 7)
            B.tube([(x, y, zz + 0.1), (x, y, zz + 0.22), (x, y, zz + 0.3)], [0.12, 0.30, 0.26], br, 14)
            B.tube([(x, y, zz + 0.3), (x, y, zz + 0.95)], 0.12, T.clay("candle", "#f4e8cf", 0.5, 0.2) if "candle" not in bpy.data.materials else bpy.data.materials["candle"], 12)
            if lit:
                B.tube([(x, y, zz + 0.95), (x, y, zz + 1.08), (x, y, zz + 1.25), (x, y, zz + 1.45)], [0.03, 0.09, 0.06, 0.005], m["flame"], 8)
    B.tube([(0, 0, z + 2.9), (0, 0, z + 2.2), (0, 0, z + 1.0), (0, 0, z + 0.2), (0, 0, z - 0.5), (0, 0, z - 0.8)], [0.14, 0.42, 0.24, 0.40, 0.20, 0.03], br, 18)
    K.wreath  # (kept simple: no greens on the moving part)
    B.build(parent=hub)
    if lit:
        K.lamp((0, 0, z + 0.4), energy, "#ffb873", 1.6, hub)
    if rider:                                                    # someone hanging on for dear life: {"who", "x", "dz", + toon args}
        a = dict(rider)
        q = type("R", (), {})()
        q.root = empty("rider", (float(a.pop("x", 0)), float(a.pop("y", 0)), z + float(a.pop("dz", -6.6))), hub)
        toon(q, **a)
    if kick:
        swing_keys(hub, kick)
    return hub


def rug(k, hit=()):
    """Fancy red rug, 7.4 x 5.4, that is secretly a trampoline (springs show when it is hit)."""
    r = k.root
    m1 = K.film_mat("rug_red", "cloth", 2.0, "#8f1f26", 0.95, 1.3, bump=0.7, rough=1.0, spec=0.05)
    gold, st = K.film_mat("rug_gold", "cloth", 2.0, "#d1a04a", 0.95, 1.6, bump=0.7, rough=1.0, spec=0.05), K.flat("rug_spring", "#aeb4bb", 0.3, 0.6, 0.9)
    hub = empty("rug", (0, 0, 0.55), r)
    W, D = 7.4, 5.4

    def g(x0, x1, y0, y1, z):
        return lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z)
    B = K.FB("rug")
    B.grid(g(-W / 2, W / 2, -D / 2, D / 2, 0.06), 30, 22, gold, lambda u, v: (u * W, v * D))
    B.grid(g(-W / 2 + .35, W / 2 - .35, -D / 2 + .35, D / 2 - .35, 0.075), 30, 22, m1, lambda u, v: (u * W, v * D))
    B.grid(g(-W / 2 + .8, W / 2 - .8, -D / 2 + .8, D / 2 - .8, 0.085), 30, 22, gold, lambda u, v: (u * W, v * D))
    B.grid(g(-W / 2 + .95, W / 2 - .95, -D / 2 + .95, D / 2 - .95, 0.095), 30, 22, m1, lambda u, v: (u * W, v * D))
    n = 14
    for q in (-1, 1):
        for i in range(34):
            y = -D / 2 + D * (i + 0.5) / 34
            B.tube([(q * W / 2, y, 0.05), (q * (W / 2 + 0.38), y, 0.0)], [0.035, 0.02], gold, 5)
    for q, mt, z in ((1.0, gold, 0.103), (0.82, m1, 0.110), (0.55, gold, 0.117)):
        B.grid(lambda u, v, q=q, z=z: (1.7 * q * v * math.cos(6.2832 * u), 1.25 * q * v * math.sin(6.2832 * u), z), 40, 3, mt, lambda u, v: (u * 5, v), flip=True)
    obs = B.build(parent=hub)
    hit = [float(t) for t in hit]
    for o in obs:                                                # stretch down and bounce: shape keys
        o.shape_key_add(name="Basis")
        kb = o.shape_key_add(name="dip")
        for i, v in enumerate(o.data.vertices):
            x, y = v.co.x / (W / 2), v.co.y / (D / 2)
            kb.data[i].co = v.co + Vector((0, 0, -1.0 * max(0, 1 - x * x) * max(0, 1 - y * y)))
        for f in range(1, END):
            t = (f - 1) / fps()
            d = 0.0
            for q in hit:
                if t < q:
                    continue
                e = t - q
                d += 0.55 * sm(0, 0.10, e) if e < 0.14 else 0.55 * math.exp(-(e - 0.14) * 5) * math.cos((e - 0.14) * 30)
            kb.slider_min = -1.5
            kb.value = d
            kb.keyframe_insert("value", frame=f)
    F = K.FB("rugframe")                                          # frame and springs under it
    for q in (-1, 1):
        F.tube([(q * (W / 2 - 0.1), -D / 2 + 0.1, 0.42), (q * (W / 2 - 0.1), D / 2 - 0.1, 0.42)], 0.09, st, 8)
        F.tube([(-W / 2 + 0.1, q * (D / 2 - 0.1), 0.42), (W / 2 - 0.1, q * (D / 2 - 0.1), 0.42)], 0.09, st, 8)
    for i in range(n):
        a = i / (n - 1)
        for y in (D / 2 - 0.15, -D / 2 + 0.15):
            x = -W / 2 + 0.3 + (W - 0.6) * a
            F.tube([(x + 0.13 * math.cos(j * 1.3), y + 0.13 * math.sin(j * 1.3), 0.03 + 0.4 * j / 20) for j in range(21)], 0.024, st, 5)
    F.build(parent=r)


def front_doors(k, open=None):
    """Inside of the mansion's front doors (facing local -y, 5.4 wide, 7.6 tall), opening into the room (-y)."""
    m = K.winter_mats()
    gd = K.film_mat("in_door", "planks", 4.0, "#6b3a22", 1.0, 1.7, bump=0.4, rough=0.4, sat=0.4)
    gold = K.flat("in_gold", "#d9a441", 0.28, 0.6, 0.9)
    ks = fl(open or [[0, 0]])
    for s in (-1, 1):
        piv = empty("dpiv", (s * 2.7, 0, 0), k.root)
        B = K.FB("indoor")
        B.box((-s * 1.34, 0, 3.8), (2.66, 0.28, 7.6), gd, grain="z", ch=0.05)
        for z, h in ((1.7, 2.4), (5.2, 3.6)):
            B.box((-s * 1.34, -0.15, z), (1.95, 0.14, h), gd, grain="z", ch=0.10)
            B.box((-s * 1.34, -0.21, z), (1.40, 0.12, h - 0.55), gd, grain="z", ch=0.09)
        B.tube([(-s * 2.42, -0.16, 3.5), (-s * 2.42, -0.40, 3.5), (-s * 2.42, -0.52, 3.5)], [0.06, 0.15, 0.06], gold, 14)
        B.push((-s * 1.34, -0.28, 5.4), (0, 0, 180))
        K.wreath(B, m, (0, 0, 0), 0.72, 8 + s)
        B.pop()
        B.build(parent=piv)
        for f in range(1, END):
            piv.rotation_euler = (0, 0, math.radians(s * lerpk(ks, (f - 1) / fps())))
            key(piv, "rotation_euler", f=f)


def flame_mat():
    m = bpy.data.materials.get("fk_flamefire")
    if m:
        return m
    m = bpy.data.materials.new("fk_flamefire")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L, N = nt.links.new, nt.nodes.new
    tc, sp, r, em, tr, mx, out, lw = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeValToRGB"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial"), N("ShaderNodeLayerWeight")
    L(tc.outputs["Object"], sp.inputs[0]); L(sp.outputs["Z"], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.0, S.hexcol("#ffc23c"), 1.0, S.hexcol("#ff6a08")
    x = e.new(0.45)
    x.color = S.hexcol("#ff9a18")
    em.inputs[1].default_value = 0.7
    L(r.outputs[0], em.inputs[0])
    lw.inputs[0].default_value = 0.35
    L(lw.outputs["Facing"], mx.inputs[0])
    L(em.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0])
    m["no_fog"] = True
    m["snowed"] = True
    return m


def hearth(k, keys=None, energy=1500.0, w=3.4, smoke=None, logs=True, out_y=2.6):
    """Log fire, facing +y. keys: strength over time (0 = out)."""
    ks = fl(keys or [[0, 1]])
    B = K.FB("logs")
    bk, em = K.mats()["bark"], K.glow("fk_flameember", "#ff5a14", 3.0)
    if logs:
        for i, (x, y, z, a) in enumerate(((-0.1, 0.35, 0.34, 4), (0.1, -0.35, 0.34, -5), (0.0, 0.0, 0.86, 14), (-0.3, 0.1, 1.30, -20))):
            h = w * (0.46 if i < 2 else 0.38)
            q = math.radians(a)
            p = [Vector((x + s * h * math.cos(q), y + s * h * math.sin(q), z)) for s in (-1, -0.3, 0.4, 1)]
            B.tube(p, [0.30, 0.33, 0.31, 0.28], bk, 14)
    B.build(parent=k.root)
    on = ks[0][1] > 0 or any(v > 0 for _, v in ks)
    rg = random.Random(7)
    if on:
        fm = flame_mat()
        obs = []
        yl = K.glow("fk_flameinner", "#ffd45a", 1.6)
        for i in range(36):
            F = K.FB("flame")
            inner = i >= 25
            h = rg.uniform(0.75, 1.15)
            b = rg.uniform(0.13, 0.20) if inner else rg.uniform(0.30, 0.50)
            c = rg.uniform(0.10, 0.22) * rg.choice((-1, 1))
            F.tube([(0, 0, 0), (0, 0, 0.06 * h), (c * 0.5, 0, 0.20 * h), (c * 0.6, 0, 0.38 * h), (0, 0, 0.56 * h), (-c * 0.8, 0, 0.74 * h), (-c * 0.5, 0, 0.88 * h), (c * 0.5, 0, h)], [b * 0.45, b * 0.9, b * 1.18, b * 1.02, b * 0.70, b * 0.40, b * 0.19, 0.01], yl if inner else fm, 16)
            o = F.build(parent=k.root)[0]
            x = rg.uniform(-1, 1)
            obs.append((o, x * w * (0.30 if inner else 0.38), rg.uniform(0.35, 0.65) if inner else rg.uniform(-0.45, 0.30), 0.55 + 0.3 * rg.random(), (1.25 - 0.62 * abs(x)) * (rg.uniform(1.0, 1.9) if inner else rg.uniform(2.2, 3.9)) * w / 3.4, rg.uniform(0, 9), rg.uniform(7, 12)))
        E = K.FB("embers")
        for i in range(26):
            p = Vector((rg.uniform(-1, 1) * w * 0.42, rg.uniform(-0.5, 0.6), 0.10))
            E.tube([p, p + Vector((rg.uniform(-.2, .2), rg.uniform(-.2, .2), 0.10))], [0.12, 0.08], em, 6)
        ee = E.build(parent=k.root)[0]
        L = K.lamp((0, out_y * 0.35, 1.7), energy, "#ff8b36", 0.55, k.root)
        L2 = K.lamp((0, out_y, 2.0), energy * 0.45, "#ffa050", 0.9, k.root)
        sp = K.FB("sparks")
        for f in range(1, END):
            t = (f - 1) / fps()
            v = max(0.0, lerpk(ks, t))
            for (o, x, y, z, h, ph, w_) in obs:
                a = 0.80 + 0.22 * math.sin(t * w_ + ph) + 0.12 * math.sin(t * w_ * 2.3 + ph * 2)
                o.location = (x + 0.05 * math.sin(t * 9 + ph), y, z - 0.35)
                o.scale = (max(0.001, v ** 0.5 * (1.05 - 0.15 * a)), max(0.001, v ** 0.5), max(0.001, v * h * a))
                o.rotation_euler = (0.06 * math.sin(t * 6 + ph), 0.16 * math.sin(t * 7.3 + ph), ph)
                key(o, "location", "scale", "rotation_euler", f=f)
            ee.scale = (max(0.001, min(1, v * 2)),) * 3
            key(ee, "scale", f=f)
            fk = 1 + 0.13 * math.sin(t * 13) + 0.09 * math.sin(t * 21.7 + 1) + 0.06 * math.sin(t * 37)
            for l_, e_ in ((L, energy), (L2, energy * 0.45)):
                l_.data.energy = e_ * v * fk
                l_.data.keyframe_insert("energy", frame=f)
    if smoke:
        puffs_loop(k.root, fl(smoke), w)


def soft_mat(name, color, alpha=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = S.hexcol(color)
    b.inputs["Roughness"].default_value = 1.0
    lw, mu = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath")
    lw.inputs[0].default_value = 0.25
    mu.operation = "MULTIPLY_ADD"
    nt.links.new(lw.outputs["Facing"], mu.inputs[0])
    mu.inputs[1].default_value, mu.inputs[2].default_value = -alpha * 1.15, alpha
    mu.use_clamp = True
    nt.links.new(mu.outputs[0], b.inputs["Alpha"])
    m["no_fog"] = m["snowed"] = True
    return m


def _ballme(name, mat, seed=0, amp=0.22):
    B = K.FB(name)

    def f(u, v):
        d = Vector((math.cos(6.2832 * u) * math.sin(math.pi * v), math.sin(6.2832 * u) * math.sin(math.pi * v), math.cos(math.pi * v)))
        return d * (1 + amp * noise.noise(d * 1.8 + Vector((seed, 0, 0))))
    B.grid(f, 24, 14, mat, flip=True)
    return B


def puffs_loop(parent, ks, w):
    m = soft_mat("fk_smoke", "#8f98a8", 0.34)
    rg = random.Random(12)
    for i in range(12):
        o = _ballme("smoke", m, i).build(parent=parent)[0]
        x, ph, sp = rg.uniform(-.4, .4) * w, i / 12, rg.uniform(0.8, 1.2)
        for f in range(1, END):
            t = (f - 1) / fps()
            u = (t * 0.42 * sp + ph) % 1.0
            v = max(0.0, lerpk(ks, t))
            o.location = (x + 0.35 * math.sin(t * 1.3 + i), 0.2 + 0.9 * u, 0.6 + 4.6 * u)
            s = v * (0.25 + 0.85 * u) * min(1, (1 - u) * 3)
            o.scale = (max(0.001, s),) * 3
            key(o, "location", "scale", f=f)


def puffs(k, at=(0,), n=16, r=2.6, color="#f3f7ff", up=2.0, size=0.6, life=0.75, alpha=0.8):
    m = soft_mat("puff_" + color.strip("#"), color, alpha)
    rg = random.Random(5)
    for q in [float(a) for a in at]:
        for i in range(int(n)):
            o = _ballme("puff", m, i).build(parent=k.root)[0]
            a, e = rg.uniform(0, 6.283), rg.uniform(0.25, 1.0)
            d = Vector((math.cos(a) * r * e, math.sin(a) * r * e, up * rg.uniform(0.1, 1.0)))
            s0, lf = size * rg.uniform(0.6, 1.4), life * rg.uniform(0.7, 1.3)
            f0 = int(q * fps())
            for f in range(max(1, f0), min(END, f0 + int(lf * fps()) + 3)):
                u = ((f - 1) / fps() - q) / lf
                if u < 0 or u >= 1:
                    s, p = 0.0, Vector()
                else:
                    s, p = s0 * math.sin(math.pi * min(1, u ** 0.45)) * (1 - 0.2 * u), d * (1 - (1 - u) ** 2.4) - Vector((0, 0, 0.6 * u * u))
                o.location, o.scale = p, (max(0.0001, s),) * 3
                key(o, "location", "scale", f=f)
            if f0 > 1:
                o.scale = (0.0001,) * 3
                key(o, "scale", f=1)


def snow_pile(k, r=2.4, h=1.0, grow=None, ry=None, seed=0):
    sn = K.snow_mat()
    ry = ry or r

    def f(u, v):
        a = 6.2832 * u
        q = 1 + 0.22 * noise.noise((math.cos(a) * 1.5 + seed, math.sin(a) * 1.5, 0))
        return (r * v * q * math.cos(a), ry * v * q * math.sin(a), h * (1 - v * v) ** 1.3 * (1 + 0.55 * noise.noise((v * 3 * math.cos(a) + seed, v * 3 * math.sin(a), 4))) + 0.03)
    B = K.FB("pile")
    B.grid(f, 48, 18, sn, flip=True)
    rg = random.Random(int(seed) + 1)
    for _ in range(16):
        a, q, s = rg.uniform(0, 6.28), rg.uniform(0.7, 1.45), rg.uniform(0.07, 0.26)
        c = Vector((r * q * math.cos(a), ry * q * math.sin(a), s * 0.6))
        B.grid(lambda u, v: c + Vector((math.cos(6.2832 * u) * math.sin(math.pi * v), math.sin(6.2832 * u) * math.sin(math.pi * v), math.cos(math.pi * v))) * s * (1 + 0.3 * noise.noise((u * 5, v * 5, a))), 10, 7, sn, flip=True)
    hub = empty("pile", (0, 0, 0), k.root)
    B.build(parent=hub)
    if grow:
        g = fl(grow)
        for f_ in range(1, END):
            v = max(0.001, lerpk(g, (f_ - 1) / fps()))
            hub.scale = (0.4 + 0.6 * v if v > 0.01 else 0.001, 0.4 + 0.6 * v if v > 0.01 else 0.001, v)
            key(hub, "scale", f=f_)


def drift(k, w=60.0, d=30.0, h=5.0, grow=None):
    """The snow getting deeper: a rising bank of snow."""
    sn = K.snow_mat()
    hub = empty("drift", (0, 0, -h), k.root)
    B = K.FB("drift")
    B.grid(lambda u, v: ((u - 0.5) * w, (v - 0.5) * d, h + 1.1 * noise.noise((u * w * 0.12, v * d * 0.12, 3)) + 0.35 * noise.noise((u * w * 0.4, v * d * 0.4, 6)) - 1.5 * (2 * abs(v - 0.5)) ** 4), 120, 60, sn)
    B.build(parent=hub)
    g = fl(grow or [[0, 0], [2, 1]])
    for f in range(1, END):
        hub.location.z = -h - 1.2 + (h + 1.0) * lerpk(g, (f - 1) / fps())
        key(hub, "location", f=f)


def prints(k, pts=(), at=None, size=1.0):
    """Big wet black boot prints on the floor: tread bars of a sole and a heel, a few drips."""
    wet = K.flat("wetprint", "#0a0908", 0.5, 0.35)
    for i, (x, y, yaw) in enumerate(pts):
        B = K.FB("print")
        s = 1 if i % 2 else -1                          # left / right boot

        def bar(y0, y1, cy, rx, ry, chev, bend=0.0):
            """One tread bar of an oval sole between y0 and y1 (rounded outline, slight V)."""
            def f(u, v):
                yy = y0 + (y1 - y0) * v
                q = min(1.0, abs((yy - cy) / ry))
                w = rx * (1 - q ** 2.6) ** (1 / 2.6)
                xx = (2 * u - 1) * w * (1 + 0.03 * math.sin(9 * yy + i))
                return (xx + bend * s * (yy - cy) ** 2, yy - chev * abs(xx), 0.085)
            B.grid(f, 14, 4, wet, flip=True)
        n = 7
        for j in range(n):
            a, b = -0.40 + 1.72 * j / n, -0.40 + 1.72 * (j + 0.74) / n
            bar(a, b, 0.46, 0.45, 0.87, 0.16, 0.10)
        for j in range(3):
            a, b = -1.12 + 0.62 * j / 3, -1.12 + 0.62 * (j + 0.74) / 3
            bar(a, b, -0.82, 0.37, 0.33, 0.0)
        rr = random.Random(i * 7 + 3)
        for j in range(4):
            dx, dy, dr = rr.uniform(-0.85, 0.85), rr.uniform(-1.3, 1.4), rr.uniform(0.03, 0.075)
            B.grid(lambda u, v: (dx + dr * v * math.cos(6.2832 * u), dy + dr * v * 1.2 * math.sin(6.2832 * u), 0.086), 12, 2, wet, flip=True)
        o = B.build(parent=k.root)[0]
        o.location, o.rotation_euler = (x, y, 0), (0, 0, math.radians(yaw))
        o.scale = (size,) * 3
        if at:
            t0 = float(at[0]) + float(at[1]) * i
            f0 = int(t0 * fps()) + 1
            for f, v in ((1, 0.0), (max(2, f0 - 1), 0.0), (max(3, f0), size)):
                o.scale = (v,) * 3
                key(o, "scale", f=f)


def _leg(B, m, pts, r0=0.62):
    """Baggy dark-red trouser leg through pts, dirty fur trim, huge black boot at the last point (toe +y)."""
    B.tube(pts, [r0 * (1.0 + 0.10 * math.sin(i * 2.1)) for i in range(len(pts))], m["red"], 18)
    p = Vector(pts[-1])
    B.tube([p + Vector((0, 0, 0.16)), p + Vector((0, 0, 0.05)), p - Vector((0, 0, 0.28)), p - Vector((0, 0, 0.38))], [r0 * 0.9, r0 * 1.32, r0 * 1.32, r0 * 0.9], m["fur"], 20)
    B.tube([p - Vector((0, 0, 0.3)), p - Vector((0, 0, 0.9)), p - Vector((0, 0, 1.5)), p - Vector((0, 0, 1.75))], [r0 * 1.0, r0 * 0.98, r0 * 1.05, r0 * 1.0], m["boot"], 22)
    B.tube([p - Vector((0, 0, 0.98)), p - Vector((0, 0, 1.16))], r0 * 1.10, m["strap"], 22)
    B.box(p + Vector((0, r0 * 1.10, -1.07)), (0.40, 0.12, 0.34), m["gold"], ch=0.04)

    def foot(u, v):
        a, e = 6.2832 * u, math.pi * v
        x, y, z = math.cos(a) * math.sin(e), math.sin(a) * math.sin(e), math.cos(e)
        z = max(z, -0.55)
        return p + Vector((x * r0 * 1.15, 0.42 + y * r0 * 1.95, -1.72 + z * 0.62 * (1 - 0.18 * y)))
    B.grid(foot, 30, 18, m["boot"], flip=True)
    B.grid(lambda u, v: p + Vector((math.cos(6.2832 * u) * r0 * 1.22 * min(1, v * 4), 0.42 + math.sin(6.2832 * u) * r0 * 2.05 * min(1, v * 4), -2.10 + 0.14 * max(0, (v - .25) / .75))), 30, 8, m["sole"], smooth=False)


def _nsm():
    return dict(red=K.film_mat("ns_red", "cloth", 1.6, "#6d1219", 0.95, 1.2, bump=0.9, rough=0.95, spec=0.1), fur=T.clay("ns_fur", "#cfc6b4", 0.95, 0, 0.1, bump=0.9, scale=14),
                boot=T.clay("ns_boot", "#0a0a0c", 0.16, 0, 0.6, 0.8, bump=0.05, scale=6), strap=T.clay("ns_strap", "#15110d", 0.4, 0), gold=K.flat("ns_gold", "#b98a2e", 0.3, 0.6, 0.9), sole=T.clay("ns_sole", "#050505", 0.7, 0))


def boots(k, legs=(), top=9.0, dur=0.45):
    """Legs dropping out of a chimney. legs: [t, x, y, yaw, bend]: lands at t (+dur) on (x, y)."""
    m = _nsm()
    for i, l_ in enumerate(legs):
        t0, x, y, yaw, bend = (list(l_) + [0, 0, 0])[:5]
        t0 = float(t0)
        B = K.FB("nsleg")
        kx = bend
        _leg(B, m, [(0, -0.9, top), (0, -0.7, top * 0.75), (kx * 0.5, -0.2, 5.0), (kx, 0.25, 3.7), (kx * 0.35, 0.05, 2.9), (0, 0, 2.25)])
        hub = empty("leg", (x, y, 0), k.root)
        hub.rotation_euler = (0, 0, math.radians(yaw))
        B.build(parent=hub)
        for f in range(1, END):
            t = (f - 1) / fps() - t0
            z = top if t <= 0 else top * (1 - (t / dur) ** 2) if t < dur else 0.0
            if t >= dur:
                e = t - dur
                z = 0.10 * math.exp(-e * 9) * abs(math.sin(e * 22))
            hub.location.z = z
            hub.scale = (1, 1, 1) if t > -0.05 else (0.001,) * 3
            sw = 0.0 if t < dur else 1.6 * math.sin((t - dur) * 2.2 + i)
            hub.rotation_euler = (0, math.radians(sw * 0.4), math.radians(yaw + sw))
            key(hub, "location", "rotation_euler", "scale", f=f)


def ns_eyes(k, keys=None, blink=(), head=False):
    """Dim red-gold eyes in the dark of a chimney. head: the upside-down head they belong to (hat tip hanging down)."""
    if head:
        m = _nsm()
        blk = T.clay("ns_face", "#08080a", 0.7, 0, 0.1, bump=0.4, scale=6)
        B = K.FB("nshead")
        B.tube([(0, -0.1, 3.0), (0, -0.1, 2.0), (0, -0.1, 1.2), (0, 0, 0.7), (0, 0, 0.1), (0, 0, -0.5), (0, 0, -0.8)], [0.8, 0.9, 1.15, 1.32, 1.36, 1.22, 1.0], blk, 26)
        B.tube([(0, 0, -0.55), (0, 0, -0.62), (0, 0, -1.02), (0, 0, -1.10)], [1.12, 1.46, 1.46, 1.12], m["fur"], 28)
        B.tube([(0, 0, -1.0), (0.05, 0, -1.6), (0.22, 0, -2.2), (0.52, 0, -2.75), (0.88, 0, -3.15)], [1.18, 0.95, 0.66, 0.40, 0.20], m["red"], 24)
        B.grid(lambda u, v: Vector((1.0 + 0.36 * math.cos(6.2832 * u) * math.sin(math.pi * v), 0.36 * math.sin(6.2832 * u) * math.sin(math.pi * v), -3.35 + 0.36 * math.cos(math.pi * v))), 18, 12, m["fur"], flip=True)
        B.build(parent=k.root)
    ks = fl(keys or [[0, 1]])
    g = K.glow("fk_flameeyes", "#ff6a1c", 11.0)
    hub = empty("nseyes", (0, 0, 0), k.root)
    B = K.FB("nseyes")
    for s in (-1, 1):
        for (dx, dz, r) in ((0.55, 0.0, 0.17), (1.0, 0.30, 0.10), (0.28, 0.42, 0.08)):
            c = Vector((s * dx, 1.18 if head else 0, dz * (0.7 if head else 1)))
            B.grid(lambda u, v, c=c, r=r: c + Vector((math.cos(6.2832 * u) * math.sin(math.pi * v) * r, math.sin(6.2832 * u) * math.sin(math.pi * v) * r * 0.5, math.cos(math.pi * v) * r)), 16, 10, g, flip=True)
    B.build(parent=hub)
    for f in range(1, END):
        t = (f - 1) / fps()
        v = lerpk(ks, t)
        for b in blink:
            e = t - float(b)
            if 0 <= e < 0.22:
                v *= abs(e - 0.11) / 0.11
        hub.scale = (1, 1, v) if v > 0.02 else (0.0001,) * 3
        key(hub, "scale", f=f)


def glove(k, length=9.0, curl=0.7, r=0.42, tilt=0.0):
    """A very long dark arm reaching along +x, black mitten at the origin. tilt: degrees the arm slopes down behind the hand."""
    m = _nsm()
    hub = empty("arm", (0, 0, 0), k.root)
    hub.rotation_euler = (0, -math.radians(tilt), 0)
    slv, blk = m["red"], T.clay("gl_blk", "#0c0c0e", 0.35, 0, 0.5, 0.3, bump=0.06, scale=12)
    B = K.FB("glove")
    n = 14
    B.tube([(-0.55 - length * i / n, 0.10 * math.sin(i * 0.9), 0.16 * math.sin(i * 0.7)) for i in range(n + 1)], [r * (0.85 + 0.12 * math.sin(i * 1.7) + 0.25 * i / n) for i in range(n + 1)], slv, 18)
    B.tube([(-1.25, 0, 0), (-1.18, 0, 0), (-0.70, 0, 0), (-0.62, 0, 0)], [r * 1.0, r * 1.45, r * 1.45, r * 1.0], m["fur"], 20)
    B.tube([(-0.72, 0, 0), (-0.40, 0, 0)], r * 1.12, blk, 18)
    B.build(parent=hub)
    me = T.sculpt("glovehand", [T.ell((0.05, 0, 0), (0.55, 0.50, 0.36))] + [T.cap([(0.35, y, 0.02), (0.85, y * 1.1, -0.02 - 0.2 * curl), (1.05, y * 1.05, -0.45 * curl - 0.1)], [0.17, 0.16, 0.13], 12) for y in (-0.34, -0.11, 0.12, 0.35)] +
                  [T.cap([(0.05, 0.40, -0.05), (0.40, 0.66, -0.22), (0.62, 0.62, -0.48)], [0.17, 0.16, 0.13], 12)], 0.05, 4)
    T._obj("glovehand", me, blk, hub, bpy.context.scene.collection)


def roof_thing(k, rise=None, eyes=True):
    """Hunched black shape with a floppy pointed hat and far too many legs."""
    m = S.mat("rt_black", "#07080c", 0.95, 0, 0.05)
    hub = empty("rthing", (0, 0, 0), k.root)
    B = K.FB("rthing")

    def blob(c, rr, n=2.0):
        c = Vector(c)
        B.grid(lambda u, v: c + Vector([q * w for q, w in zip((math.cos(6.2832 * u) * math.sin(math.pi * v), math.sin(6.2832 * u) * math.sin(math.pi * v), math.cos(math.pi * v)), rr)]) * (1 + 0.14 * noise.noise((u * 9, v * 7, c.z))), 40, 24, m, flip=True)
    blob((0, 0, 6.2), (3.0, 2.4, 2.6))
    blob((0.3, 0.6, 9.2), (1.35, 1.2, 1.3))
    blob((-2.6, -0.6, 8.0), (2.3, 2.0, 2.5))                       # the sack
    B.tube([(0.3, 0.5, 9.9), (0.35, 0.4, 10.9), (0.9, 0.2, 12.0), (1.9, 0.1, 12.3), (2.6, 0.1, 11.6)], [1.35, 0.95, 0.6, 0.34, 0.12], m, 18)
    blob((2.7, 0.1, 11.4), (0.36, 0.36, 0.36))
    B.tube([(1.65 * math.cos(a) + 0.3, 1.5 * math.sin(a) + 0.5, 9.85) for a in [i * math.pi / 14 for i in range(29)]], 0.32, m, 10)
    for i in range(8):                                             # bent legs like a spider's, boots at the end
        s = -1 if i % 2 else 1
        q = (i // 2)
        x, y = s * (3.2 + 1.25 * q), -0.6 + 0.7 * q
        kz = 8.2 - 0.9 * q
        B.tube([(s * 1.6, 0, 5.6), (s * (2.2 + 0.8 * q), y * 0.5, kz), (x, y, kz - 1.6), (x + s * 0.2, y, 1.4), (x + s * 0.2, y, 0.3)], [0.55, 0.50, 0.44, 0.42, 0.55], m, 12)
        blob((x + s * 0.55, y + 0.3, 0.35), (0.95, 0.75, 0.45))
    if eyes:
        g = K.glow("fk_flameeyes2", "#ffb02a", 16.0)
        for s in (-1, 1):
            c = Vector((0.3 + s * 0.48, 1.72, 9.35))
            B.grid(lambda u, v, c=c: c + 0.17 * Vector((math.cos(6.2832 * u) * math.sin(math.pi * v), math.sin(6.2832 * u) * math.sin(math.pi * v), math.cos(math.pi * v))), 14, 9, g, flip=True)
    B.build(parent=hub)
    ks = fl(rise or [[0, 1]])
    for f in range(1, END):
        v = lerpk(ks, (f - 1) / fps())
        hub.location.z = -13.0 * (1 - v)
        key(hub, "location", f=f)


def poster(k):
    p = os.path.join(BK.ROOT, "assets", "textures", "toon", "wanted.jpg")
    m, nt, b = T._nt("poster")
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(p, check_existing=True)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], im.inputs[0])
    nt.links.new(im.outputs[0], b.inputs["Base Color"])
    T._set(b, Roughness=0.9)
    m["snowed"] = True
    B = K.FB("poster")
    w, h = 2.4, 3.2
    B.grid(lambda u, v: ((0.5 - u) * w, 0.05 + 0.05 * math.sin(u * 7) * v + 0.10 * max(0, 0.18 - v) * 3, (v - 0.5) * h), 20, 24, m, lambda u, v: (u, v), flip=False)
    B.build(parent=k.root)
    N = K.FB("nails")
    for x, z in ((-1.05, 1.45), (1.05, 1.45)):
        N.tube([(x, 0.02, z), (x, 0.12, z)], 0.07, K.mats()["iron"], 8)
    N.build(parent=k.root)


def rolls(k, show=()):
    cols = ("#b3202a", "#1f6b46", "#2d5fae", "#e0a526")
    m0 = T.clay("roll_card", "#c9a878", 0.9, 0)
    for i, c in enumerate(cols):
        hub = empty("roll", ((i - 1.5) * 1.05, 0, 0), k.root)
        B = K.FB("roll")
        mm = paper_mat() if i == 0 else T.clay("roll%d" % i, c, 0.3, 0, 0.5, 0.3)
        B.tube([(0, 0, 0.0), (0, 0, 0.02), (0, 0, 3.3), (0, 0, 3.32)], [0.40, 0.44, 0.44, 0.40], mm, 26)
        B.tube([(0, 0, -0.04), (0, 0, 3.42)], 0.17, m0, 16)
        if i:
            for q in range(7):
                B.tube([(0.445 * math.cos(a), 0.445 * math.sin(a), 0.4 + 0.42 * q + 0.05 * math.sin(4 * a)) for a in [j * math.pi / 12 for j in range(25)]], 0.028, T.clay("roll_line", "#f5ead0", 0.4, 0) if not bpy.data.materials.get("roll_line") else bpy.data.materials["roll_line"], 5)
        B.build(parent=hub)
        if show:
            t0 = float(show[min(i, len(show) - 1)])
            for f in range(1, END):
                e = (f - 1) / fps() - t0
                hub.location.z = 0 if e > 0.24 else 5.0 * (1 - sm(0, 0.16, e)) if e < 0.16 else 0.25 * math.sin((e - 0.16) / 0.08 * math.pi)
                hub.scale = (1, 1, 1) if e >= 0 else (0.001,) * 3
                key(hub, "location", "scale", f=f)


def rope(k, pts=(), r=0.09, pull=None):
    B = K.FB("rope")
    twist(B, pts, r)
    B.build(parent=k.root)


def sleeper(k, who="granny", color="#3d6fb3", face="sleep", breathe=0.0):
    """Someone asleep on a mattress under a quilt, head toward local -y."""
    B = K.FB("sleeper")
    linen = K.film_mat("rm_linen2", "cloth", 1.1, "#e6dccb", 1.0, 1.4, bump=0.35, rough=0.95, spec=0.1, sat=0.3)
    q = K.film_mat("sl_quilt" + color.strip("#"), "quilt", 5.0, color, 0.6, 1.25, bump=0.6, rough=0.95, spec=0.1)
    r = BK.build(who, "%s_%d" % (who, len(bpy.data.collections)))
    sz, th = r["data"]["size"], math.radians(64)                    # propped up on big pillows so the face shows
    y0, z0 = 2.7, 1.15
    pt = lambda h, f_: (y0 - math.sin(th) * h + math.cos(th) * f_, z0 + math.cos(th) * h + math.sin(th) * f_)
    B.box((0, 0, 0.35), (3.6, 7.2, 0.7), linen, ch=0.25)
    for h, t_, w in ((4.55 * sz, 0.9, 3.1), (3.2 * sz, 0.8, 2.9)):
        y, z = pt(h, -0.95)
        B.box((0, y, z), (w, 1.7, t_), linen, (-26, 0, 0), ch=0.28)
    B.build(parent=k.root)
    r["root"].parent = k.root
    r["root"].rotation_euler = (th, 0, 0)
    r["root"].location = (0, y0, z0)
    for m_ in r["parts"]["Head"].data.materials[:1]:
        for n in m_.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                n.image = bpy.data.images.load(BK.face_path(r["data"], face), check_existing=True)
    hub = empty("quilt", (0, 0, 0), k.root)
    B = K.FB("quilt")

    def f(u, v):
        x = (u - 0.5) * 4.7
        h = 3.05 * sz * (1 - v) - 0.5 * v
        ax = abs(x)
        y, z = pt(h, 0.72 * sz + 0.55 * math.exp(-((h - 0.15) / 0.5) ** 2) + 0.07 * noise.noise((x * 1.1, h * 1.1, 2)) + 0.04 * noise.noise((x * 3, h * 3, 5)))
        z -= 1.7 * max(0, ax - 1.55) + 1.3 * max(0, -h / 0.5) ** 2
        return (x, y + 0.35 * max(0, -h / 0.5), max(0.12, z))
    B.grid(f, 50, 60, q, lambda u, v: (u * 4.7, v * 4.4))
    B.grid(lambda u, v: Vector(f(u, 0.10 * v)) + Vector((0, 0.01, 0.05)), 50, 5, linen, lambda u, v: (u * 4.6, v))
    B.build(parent=hub)
    if breathe:
        for f_ in range(1, END, 3):
            hub.scale = (1, 1, 1 + 0.02 * breathe * math.sin((f_ - 1) / fps() * 2.4 + len(who)))
            key(hub, "scale", f=f_)


def door_bar(k, at=0.0):
    """A thick wooden bar that drops into two iron brackets across the double doors, and a big padlock."""
    m = K.mats()
    B = K.FB("brackets")
    for s_ in (-1, 1):
        for x in (1.0, 2.35):
            B.box((s_ * x, 0.35, 3.0), (0.35, 0.75, 1.1), m["iron"], ch=0.05)
            B.box((s_ * x, 0.75, 3.45), (0.35, 0.16, 1.1), m["iron"], ch=0.05)
    B.build(parent=k.root)
    hub = empty("bar", (0, 0.45, 3.1), k.root)
    B = K.FB("bar")
    B.box((0, 0, 0), (6.6, 0.5, 0.85), m["planks"], ch=0.08)
    g = K.flat("lockgold", "#d9a441", 0.28, 0.6, 0.9)
    B.box((0, 0.55, -0.35), (1.0, 0.45, 0.95), g, ch=0.14)
    B.tube([(0.30 * math.cos(a), 0.55, 0.12 + 0.42 * math.sin(a)) for a in [i * math.pi / 12 for i in range(13)]], 0.09, K.flat("lockst", "#aeb4bb", 0.3, 0.6, 0.9), 10)
    B.tube([(0, 0.76, -0.28), (0, 0.80, -0.28)], [0.12, 0.10], m["iron"], 12)
    B.build(parent=hub)
    t0 = float(at)
    for f in range(1, END):
        e = (f - 1) / fps() - t0
        z = 7.0 if e < -0.25 else 7.0 * (1 - sm(-0.25, 0.0, e) ** 1.0) if e < 0 else 0.35 * abs(math.sin(e * 16)) * math.exp(-e * 9)
        hub.location.z = 3.1 + z
        key(hub, "location", f=f)


def hall_clock(k, hour=7.0, spin=None):
    """Grandfather clock, 8.6 tall, facing +y. hour: what it shows; spin [[t, hours], ...] moves the hands."""
    ok, gold = K.film_mat("hc_oak", "planks", 4.5, "#4d2812", 0.85, 1.6, bump=0.45, rough=0.4, spec=0.5, sat=0.6), K.flat("hc_gold", "#d9a441", 0.28, 0.6, 0.9)
    B = K.FB("clock")
    B.box((0, 0, 0.6), (2.5, 1.5, 1.2), ok, ch=0.1)
    B.box((0, 0, 1.3), (2.2, 1.3, 0.3), ok, ch=0.08)
    for s_ in (-1, 1):
        B.box((s_ * 0.85, 0, 3.4), (0.25, 1.1, 4.0), ok, grain="z", ch=0.04)
    B.box((0, -0.4, 3.4), (1.7, 0.2, 4.0), ok, grain="z", ch=0)
    B.box((0, 0, 5.5), (2.3, 1.35, 0.3), ok, ch=0.08)
    B.box((0, -0.05, 6.7), (2.1, 1.15, 2.2), ok, grain="z", ch=0.06)
    B.box((0, 0, 7.95), (2.6, 1.5, 0.3), ok, ch=0.1)
    B.tube([(0, 0, 8.1), (0, 0, 8.3), (0, 0, 8.6), (0, 0, 8.85), (0, 0, 9.1)], [0.5, 0.25, 0.30, 0.2, 0.02], gold, 18)
    face = T.clay("hc_face", "#f6ecd2", 0.5, 0.0)
    ink = T.clay("hc_ink", "#201812", 0.6, 0)
    B.tube([(0, 0.52, 6.75), (0, 0.60, 6.75)], [0.90, 0.88], face, 44)
    B.tube([(0.95 * math.cos(a), 0.60, 6.75 + 0.95 * math.sin(a)) for a in [i * math.pi / 24 for i in range(49)]], 0.09, gold, 10)
    B.build(parent=k.root)
    for i in range(12):
        a = math.radians(90 + 30 * (i + 1))                      # +x is screen left: clockwise on screen
        text_ob(str(i + 1), 0.27, (0.70 * math.cos(a), 0.61, 6.75 + 0.70 * math.sin(a)), (90, 0, 180), ink, k.root, 0.004)
    hands = []
    for L, w, y in ((0.42, 0.075, 0.66), (0.66, 0.05, 0.69)):
        h = empty("hand", (0, y, 6.75), k.root)
        H = K.FB("hand")
        H.box((0, 0, L / 2 - 0.06), (w, 0.02, L), ink, ch=0.005)
        H.box((0, 0, L - 0.10), (w * 2.1, 0.02, w * 2.1), ink, (0, 45, 0), ch=0.005)
        H.build(parent=h)
        hands.append(h)
    pen = empty("pend", (0, 0.05, 5.2), k.root)
    P = K.FB("pend")
    P.box((0, 0, -1.3), (0.07, 0.05, 2.6), gold, ch=0.01)
    P.tube([(0, -0.05, -2.7), (0, 0.0, -2.7), (0, 0.08, -2.7)], [0.42, 0.44, 0.36], gold, 26)
    P.build(parent=pen)
    ks = fl(spin or [[0, hour]])
    for f in range(1, END):
        t = (f - 1) / fps()
        v = lerpk(ks, t)
        hands[0].rotation_euler = (0, -math.radians(30 * v), 0)
        hands[1].rotation_euler = (0, -math.radians(360 * v), 0)
        pen.rotation_euler = (0, math.radians(11 * math.sin(t * math.pi)), 0)
        for o in hands + [pen]:
            key(o, "rotation_euler", f=f)


def notice_board(k):
    m = K.mats()
    B = K.FB("board")
    for s_ in (-1, 1):
        B.box((s_ * 2.1, 0, 3.0), (0.4, 0.4, 6.4), m["beam"], ch=0.05, jit=0.02)
    for i in range(5):
        B.box((0, 0.05, 2.6 + 0.8 * i), (4.4, 0.18, 0.77), m["planks"], ch=0.04, jit=0.02)
    B.box((0, 0.1, 6.6), (5.2, 1.0, 0.25), m["beam"], (-14, 0, 0), ch=0.05)
    B.grid(lambda u, v: ((2 * u - 1) * 2.65, 0.1 + (2 * v - 1) * 0.6, 6.72 - 0.15 * (2 * v - 1) + 0.28 * ((1 - abs(2 * u - 1) ** 5) * (1 - abs(2 * v - 1) ** 4)) ** 0.6), 24, 8, K.snow_mat())
    B.build(parent=k.root)


def nightcap(k, fall=0.0, h=4.0):
    """A red knitted nightcap that drops out of the chimney and lands."""
    hub = empty("cap", (0, 0, 0), k.root)
    B = K.FB("cap")
    kn = K.film_mat("cap_red", "cloth", 1.2, "#b3202a", 0.95, 1.3, bump=0.9, rough=0.95)
    fl_ = T.clay("cap_fluff", "#efe6d4", 0.95, 0.1, 0.1, bump=0.8, scale=16)
    B.tube([(0, 0, 0.30), (0, 0, 0.55), (0.25, 0.05, 0.85), (0.70, 0.1, 0.80), (1.05, 0.15, 0.30)], [0.62, 0.52, 0.36, 0.22, 0.08], kn, 20)
    B.tube([(0, 0, 0.0), (0, 0, 0.04), (0, 0, 0.32), (0, 0, 0.36)], [0.60, 0.74, 0.74, 0.60], fl_, 24)
    B.grid(lambda u, v: Vector((1.08, 0.16, 0.22)) + 0.22 * Vector((math.cos(6.2832 * u) * math.sin(math.pi * v), math.sin(6.2832 * u) * math.sin(math.pi * v), math.cos(math.pi * v))), 16, 10, fl_, flip=True)
    B.build(parent=hub)
    t0 = float(fall)
    for f in range(1, END):
        e = (f - 1) / fps() - t0
        z = float(h) * max(0.0, 1 - max(0.0, e / 0.55) ** 2) if e < 0.55 else 0.30 * abs(math.sin((e - 0.55) * 14)) * math.exp(-(e - 0.55) * 8)
        hub.location.z = z
        hub.rotation_euler = (0.9 * max(0.0, 1 - max(0, e) / 0.55), 0, 2.5 * max(0.0, 1 - max(0, e) / 0.55))
        key(hub, "location", "rotation_euler", f=f)


def blizzard(k, n=1500, speed=9.0, box=(34, 26, 24), centre=(0, -4, 0)):
    K.snowfall(int(n), tuple(box), tuple(centre), speed, 9, (0.03, 0.075))


XMAS = {n: globals()[n] for n in ("nightcap blizzard sleeper door_bar hall_clock notice_board toon pup van snowball cannon chandelier rug front_doors hearth snow_pile drift prints boots ns_eyes glove roof_thing puffs poster rolls rope").split()}
