"""toonkit: hand-sculpted characters for the film looks (no Roblox parts), like stop-motion puppets.

Soft clay-like heads with a real nose, ears and cheeks, 3D eyes with irises and eyelids, eyebrows, replacement mouths,
curly / straight hair made of strands, knitted sweaters (assets/textures/toon), mitten or five-finger hands, boots.

    rig = build("otto", "otto_actor")     same dict as rbx_import.import_avatar, so every move, pose and prop works
    rig["toon"].update(face, t)           called every frame: turns a face name into lids, brows, pupils and a mouth

The joints sit where the R6 joints sit (hips 2, shoulders 3.5, neck 4 studs above the feet, times the height), so the
animation engine does not need to know about any of this. Designs live in DESIGNS at the bottom.
"""
import math
import os
import random

import bpy
import bmesh
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import filmkit as K
import sets as S

TEX = os.path.join(S.ROOT, "assets", "textures", "toon")


# ------------------------------------------------------------------ materials

def _nt(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def _set(b, **kw):
    for k, v in kw.items():
        k = k.replace("_", " ")
        if k in b.inputs:
            b.inputs[k].default_value = v


def knit(name, tex, stitches=26, bump=0.9, uv_rows=None):
    """Knitted wool: UVs count stitches (1 unit = 1 stitch sideways / 1 row upwards)."""
    m, nt, b = _nt(name)
    L = nt.links.new
    im = bpy.data.images.load(os.path.join(TEX, tex + "_col.jpg"), check_existing=True)
    hi = bpy.data.images.load(os.path.join(TEX, tex + "_hgt.png"), check_existing=True)
    hi.colorspace_settings.name = "Non-Color"
    cols, rows = im.size[0] / 30.0, im.size[1] / 24.0
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / cols, 1 / rows, 1)
    L(tc.outputs["UV"], mp.inputs["Vector"])
    a, h = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage")
    a.image, h.image = im, hi
    L(mp.outputs[0], a.inputs[0])
    L(mp.outputs[0], h.inputs[0])
    L(a.outputs["Color"], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.05
    L(h.outputs["Color"], bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    _set(b, Roughness=0.95, Specular_IOR_Level=0.12, Sheen_Weight=0.35, Sheen_Roughness=0.45)
    return m


def clay(name, color=None, rough=0.55, sss=0.12, spec=0.35, coat=0.0, bump=0.05, vcol=False, scale=9.0, sheen=0.0):
    """Skin / rubber / cloth with a very light hand-made surface. vcol: colour comes from the mesh ("Col")."""
    m, nt, b = _nt(name)
    L = nt.links.new
    if vcol:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "Col"
        L(at.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = S.hexcol(color)
    _set(b, Roughness=rough, Specular_IOR_Level=spec, Coat_Weight=coat, Coat_Roughness=0.15, Subsurface_Weight=sss,
         Subsurface_Scale=0.12, Sheen_Weight=sheen)
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.42, 0.28)
    if bump:
        tc, nz, bp = (nt.nodes.new("ShaderNode" + x) for x in ("TexCoord", "TexNoise", "Bump"))
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = 5.0
        L(tc.outputs["Object"], nz.inputs["Vector"])
        L(nz.outputs["Fac"], bp.inputs["Height"])
        bp.inputs["Strength"].default_value = 0.35
        bp.inputs["Distance"].default_value = bump
        L(bp.outputs[0], b.inputs["Normal"])
    return m


def eye_mat(name, iris, size=0.50):
    """Eyeball: white, iris with a dark rim and a lighter lower half, pupil. The "size" value node scales the pupil."""
    m, nt, b = _nt(name)
    L, N = nt.links.new, nt.nodes.new
    tc, sp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sp.inputs[0])
    cm = N("ShaderNodeCombineXYZ")
    L(sp.outputs[0], cm.inputs[0])
    L(sp.outputs[2], cm.inputs[1])
    ln = N("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    L(cm.outputs[0], ln.inputs[0])
    ry, v = N("ShaderNodeValue"), N("ShaderNodeValue")         # iris radius, pupil share
    ry.name, v.name = "iris", "pupil"
    ry.outputs[0].default_value, v.outputs[0].default_value = size, 0.45
    dv = N("ShaderNodeMath")
    dv.operation = "DIVIDE"
    L(ln.outputs["Value"], dv.inputs[0])
    L(ry.outputs[0], dv.inputs[1])                             # 1 at the iris edge

    def step(edge, soft):
        r = N("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        L(dv.outputs[0], r.inputs[0])
        if isinstance(edge, float):
            r.inputs[1].default_value, r.inputs[2].default_value = edge - soft, edge + soft
        else:
            a1, a2 = N("ShaderNodeMath"), N("ShaderNodeMath")
            a1.operation = a2.operation = "ADD"
            L(edge, a1.inputs[0]); a1.inputs[1].default_value = -soft
            L(edge, a2.inputs[0]); a2.inputs[1].default_value = soft
            L(a1.outputs[0], r.inputs[1]); L(a2.outputs[0], r.inputs[2])
        return r.outputs[0]

    def mix(f, a, c):
        x = N("ShaderNodeMix")
        x.data_type = "RGBA"
        L(f, x.inputs[0])
        for q, s in ((a, 6), (c, 7)):
            if isinstance(q, str):
                x.inputs[s].default_value = S.hexcol(q)
            else:
                L(q, x.inputs[s])
        return x.outputs[2]
    c0 = S.hexcol(iris)
    lo = N("ShaderNodeMapRange")                               # lighter at the bottom of the iris (light passing through)
    L(sp.outputs[2], lo.inputs[0])
    lo.inputs[1].default_value, lo.inputs[2].default_value = 0.22, -0.32
    hx = lambda k: "#" + "".join("%02x" % int(max(0, min(255, int(iris[i:i + 2], 16) * k + (18 if k > 1 else 0)))) for i in (1, 3, 5))
    ic = mix(lo.outputs[0], hx(0.55), hx(1.45))
    ic = mix(step(0.86, 0.10), ic, hx(0.25))
    ic = mix(step(v.outputs[0], 0.05), "#070608", ic)
    fin = mix(step(1.0, 0.045), ic, "#f4f1ec")
    L(fin, b.inputs["Base Color"])
    _set(b, Roughness=0.12, Specular_IOR_Level=0.6, Coat_Weight=1.0, Coat_Roughness=0.02)
    return m


# ------------------------------------------------------------------ sculpting

def _obj(name, me, mat, parent, col, loc=(0, 0, 0)):
    for m in mat if isinstance(mat, (list, tuple)) else [mat]:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    return ob


def ell(c, r, rot=(0, 0, 0), seg=28):
    """Ellipsoid (vertices, faces)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    M = Matrix.Translation(c) @ K._R(rot) @ Matrix.Diagonal((*(r if hasattr(r, "__len__") else (r, r, r)), 1))
    bm.transform(M)
    me = bpy.data.meshes.new("ell")
    bm.to_mesh(me)
    bm.free()
    return me


def cap(pts, radii, seg=16):
    """Chain of round-ended limbs through pts."""
    B = K.FB("cap")
    P = [Vector(p) for p in pts]
    q, r = [], []
    d = (P[1] - P[0]).normalized()
    for k in (0.98, 0.8, 0.45):
        q.append(P[0] - d * radii[0] * k); r.append(radii[0] * math.sqrt(1 - k * k))
    for a, b in zip(P, radii):
        q.append(a); r.append(b)
    d = (P[-1] - P[-2]).normalized()
    for k in (0.45, 0.8, 0.98):
        q.append(P[-1] + d * radii[-1] * k); r.append(radii[-1] * math.sqrt(1 - k * k))
    B.tube(q, r, "x", seg)
    (vs, fs, _), = B.parts.values()
    me = bpy.data.meshes.new("cap")
    me.from_pydata(vs, [], fs)
    return me


def sculpt(name, meshes, voxel=0.035, smooth=12, paint=None):
    """Melts the pieces together (voxel remesh + smoothing) into one soft clay shape. paint(co) -> rgb per vertex."""
    bm = bmesh.new()
    for me in meshes:
        bm.from_mesh(me)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("tmp_" + name, me)
    bpy.context.scene.collection.objects.link(ob)
    r = ob.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = ob.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, smooth
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    out.name = name
    out.polygons.foreach_set("use_smooth", [True] * len(out.polygons))
    if paint:
        at = out.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", [c for v in out.vertices for c in (*paint(v.co), 1.0)])
    return out


def lin(h):
    return Vector(S.hexcol(h)[:3])


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _sq(c, p):
    return math.copysign(abs(c) ** p, c)


# ------------------------------------------------------------------ mouths: replacement pieces laid on the face

# half width, corner height, middle of the upper lip, middle of the lower lip, teeth, tongue (all relative to the mouth centre)
MOUTHS = {
    "smile": (0.30, 0.09, -0.03, None, 0, 0), "smirk": (0.24, 0.05, -0.01, None, 0, 0, 0.09), "flat": (0.19, 0.0, 0.0, None, 0, 0),
    "frown": (0.23, -0.06, 0.05, None, 0, 0), "wobble": (0.24, -0.02, 0.0, "wave", 0, 0),
    "open": (0.31, 0.09, 0.06, -0.24, 0.085, 1), "laugh": (0.37, 0.13, 0.09, -0.36, 0.10, 1), "grin": (0.36, 0.11, 0.04, -0.12, 1.0, 0),
    "oh": (0.13, -0.02, 0.10, -0.15, 0, 0), "yell": (0.27, -0.04, 0.15, -0.33, 0.07, 1), "cry": (0.31, -0.10, 0.10, -0.20, 0.06, 1),
    "grit": (0.31, -0.02, 0.09, -0.11, 1.0, 0), "talk": (0.21, 0.02, 0.06, -0.12, 0.06, 1), "yuck": (0.26, -0.05, 0.05, -0.07, 0.5, 0),
}
# face name (engine) -> upper lid 0 closed..1 open, lower lid, pupil, brow height, brow tilt (+ = sad / worried), mouth, extras
FACES = {
    "neutral": (0.80, 1.0, 0.46, 0.0, 0.05, "flat"), "happy": (0.86, 0.86, 0.50, 0.05, 0.08, "smile"), "joy": (0.92, 0.80, 0.54, 0.10, 0.10, "laugh"),
    "grin": (0.80, 0.80, 0.48, 0.02, -0.08, "grin"), "smug": (0.52, 0.85, 0.46, 0.05, -0.12, "smirk"), "talk": (0.85, 1.0, 0.46, 0.05, 0.05, "talk"),
    "shock": (1.12, 1.1, 0.26, 0.17, 0.12, "oh"), "scream": (1.15, 1.1, 0.22, 0.18, 0.20, "yell"), "terror": (1.15, 1.1, 0.20, 0.16, 0.36, "wobble"),
    "worried": (0.92, 1.0, 0.36, 0.08, 0.34, "wobble"), "sad": (0.68, 1.0, 0.44, 0.03, 0.40, "frown"), "cry": (0.55, 0.75, 0.42, 0.05, 0.44, "cry"),
    "sob": (0.10, 0.62, 0.42, 0.02, 0.42, "cry"), "teary": (0.82, 0.95, 0.56, 0.08, 0.42, "wobble"), "angry": (0.66, 0.88, 0.38, -0.09, -0.42, "frown"),
    "furious": (0.74, 0.80, 0.30, -0.11, -0.50, "grit"), "evil": (0.60, 0.80, 0.34, -0.06, -0.40, "grin"), "sus": (0.46, 0.72, 0.42, -0.02, -0.14, "flat"),
    "sleep": (0.0, 0.70, 0.45, -0.03, 0.10, "flat"), "pain": (0.08, 0.58, 0.40, -0.10, -0.26, "grit"), "dizzy": (0.62, 0.92, 0.24, 0.06, 0.25, "wobble"),
    "blushing": (0.72, 0.84, 0.52, 0.05, 0.22, "smile"), "love": (0.95, 0.82, 0.62, 0.10, 0.14, "smile"), "blank": (0.85, 1.0, 0.40, 0.0, 0.0, "flat"),
}


class Toon:
    """Moves one character's face: eases between faces over ~0.12 s, blinks, looks where "gaze" says."""

    def __init__(self, d, seed):
        self.__dict__.update(d)
        r = random.Random(seed)
        self.blinks, t = [], r.uniform(0.6, 2.2)
        while t < 60:
            self.blinks.append(t)
            t += r.uniform(1.7, 3.8)
        self.cur, self.last_t = None, None

    def update(self, face, t, vis=True, gaze=(0, 0)):
        f = FACES.get(face or self.rest) or FACES["neutral"]
        want = list(f[:5]) + list(gaze)
        if self.cur is None or self.last_t is None or not 0 < t - self.last_t < 0.2:
            self.cur = want
        else:
            k = 1 - math.exp(-(t - self.last_t) / 0.045)
            self.cur = [a + (b - a) * k for a, b in zip(self.cur, want)]
        self.last_t = t
        up, lo, pup, bh, bt, gx, gz = self.cur
        b = min((abs(t - q) for q in self.blinks), default=9)
        if up > 0.3:
            up *= min(1.0, max(0.0, (b - 0.045) / 0.06))
        s = self.s
        for side, e in self.eyes.items():
            e["ball"].rotation_euler = (math.radians(-gz), 0, math.radians(-gx))
            e["up"].rotation_euler = (math.radians(-6 + 74 * up), 0, 0)
            e["lo"].rotation_euler = (math.radians(6 - 62 * lo), 0, 0)
            br = e["brow"]
            br.location = Vector(e["brow0"]) + Vector((0, 0, bh * s + (0.05 * s if side == self.odd and face in ("smug", "sus") else 0)))
            br.rotation_euler = (0, side * bt, 0)
        self.pupil.outputs[0].default_value = pup
        for n, obs in self.mouths.items():
            for o in obs:
                o.hide_render = (not vis) or n != f[5]


def _face_kit(name, D, head, head_me, col):
    """Eyes, lids, brows, mouths on a sculpted head (front = +y)."""
    s = D.get("face_scale", 1.0)
    bm = bmesh.new()
    bm.from_mesh(head_me)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()

    def on(x, z, off=0.0):
        h = bvh.ray_cast(Vector((x, 4, z)), Vector((0, -1, 0)))
        if h[0] is None:
            return Vector((x, 0, z))
        return h[0] + h[1] * off
    er, ex, ez = D["eye_r"], D["eye_x"], D["eye_z"]
    skin = D["_skin"]
    em = eye_mat(name + "_eye", D["iris"], D.get("iris_r", 0.56))
    lid_m = clay(name + "_lid", D.get("lid", D["skin"]), 0.5, 0.08)
    brow_m = clay(name + "_brow", D["brow"], 0.8, 0.0, 0.15, bump=0.06, scale=26)
    eyes = {}
    for side in (-1, 1):
        p = on(side * ex, ez)
        c = Vector((side * ex, p.y - er * D.get("eye_in", 0.42), ez))
        piv = bpy.data.objects.new("%s_eye%d" % (name, side), None)
        col.objects.link(piv)
        piv.parent, piv.location = head, c
        piv.rotation_euler = (0, 0, math.radians(-side * D.get("eye_out", 9)))
        ball = _obj(name + "_ball", ell((0, 0, 0), 1.0, seg=40), em, piv, col)
        ball.scale = (er, er, er * D.get("eye_tall", 1.08))
        ball.data.polygons.foreach_set("use_smooth", [True] * len(ball.data.polygons))

        def lid(up):
            B = K.FB("lid")
            R = er * 1.075

            def fn(u, v):                             # quarter shell from the lid edge up and back over the ball
                a = math.pi * (u - 0.5) * 1.06
                e = math.radians(112) * v - (0.0 if up else 0.0)
                y, z = math.cos(e), math.sin(e) * (1 if up else -1)
                th = 1.0 + 0.045 * math.exp(-(v / 0.05) ** 2)          # rounded rim
                return (R * math.sin(a) * th, R * math.cos(a) * y * th, R * math.cos(a) * z * th * 1.06 + 0.10 * er * math.cos(a) * (1 if up else -0.4) * math.exp(-v * 3) * 0)
            B.grid(fn, 28, 16, lid_m, flip=not up)

            def rim(u, v):                            # gives the lid some thickness at the edge
                a = math.pi * (u - 0.5) * 1.06
                k = 0.985 + 0.135 * v
                return (R * math.sin(a) * k, R * math.cos(a) * k, 0)
            B.grid(rim, 28, 2, lid_m, flip=up)
            o, = [x for x in _fb_objs(B, piv, col)]
            return o
        U, Lo = lid(True), lid(False)
        B = K.FB("brow")
        bw, bt_, n = D.get("brow_w", 0.27) * s, D.get("brow_t", 0.055) * s, 12
        bz = ez + er * 1.42 + D.get("brow_up", 0.0)
        bc = on(side * ex, bz, 0.05)
        pts, rad = [], []
        for i in range(n + 1):
            u = i / n * 2 - 1
            q = on(side * ex + bw * u, bz - 0.075 * s * u * u, 0.035)
            pts.append(q - bc)
            k = max(0.03, 1 - abs(u) ** 3.2)
            rad.append(bt_ * k * (1.18 - 0.30 * u * side))
        B.tube(pts, rad, brow_m, 10)
        br, = _fb_objs(B, head, col)
        br.location = bc
        eyes[side] = dict(ball=ball, up=U, lo=Lo, brow=br, brow0=tuple(bc))
    # mouths
    dark, teeth, tongue = clay(name + "_mouth", "#3a0d12", 0.6, 0), clay(name + "_teeth", "#f6f0e2", 0.25, 0.0, 0.5, 0.4), clay(name + "_tongue", "#d3575c", 0.4, 0.05)
    lip = clay(name + "_lip", D["lip"], 0.5, 0.06)
    mz, ms = D["mouth_z"], D.get("mouth_s", 1.0)
    mouths = {}
    for mn, spec in MOUTHS.items():
        w, cz, mu, ml, th, tg = spec[:6]
        skew = spec[6] if len(spec) > 6 else 0.0
        w, cz, mu = w * ms, cz * ms, mu * ms
        B = K.FB("mouth_" + mn)
        up = lambda x: cz + (mu - cz) * (1 - (x / w) ** 2) + skew * ms * (x / w)
        if ml is None or ml == "wave":
            pts, rad = [], []
            for i in range(25):
                x = -w + 2 * w * i / 24
                z = up(x) if ml is None else cz + 0.032 * ms * math.sin(x / w * 7.6)
                pts.append(on(x, mz + z, 0.004))
                rad.append(0.021 * ms * (0.75 + 0.25 * (1 - (x / w) ** 2)) * (1.0 if 0 < i < 24 else 0.5))
            B.tube(pts, rad, dark if True else lip, 8)
        else:
            ml *= ms
            dn = lambda x: cz + (ml - cz) * max(0.0, 1 - (x / w) ** 2) ** 0.62
            B.grid(lambda u, v: on(w * (2 * u - 1), mz + dn(w * (2 * u - 1)) * (1 - v) + up(w * (2 * u - 1)) * v, 0.006), 28, 10, dark, flip=True)
            if th:
                def tz(x, v):
                    a, b = up(x), dn(x)
                    if th == 1.0:
                        return b + (a - b) * (0.06 + 0.88 * v)
                    lo = max(b, a - th * ms)
                    return lo + (a - lo) * v
                k = 0.93
                B.grid(lambda u, v: on(w * k * (2 * u - 1), mz + tz(w * k * (2 * u - 1), v), 0.014), 28, 4, teeth, flip=True)
                if th == 1.0:                                       # the line between the rows, and between the teeth
                    B.tube([on(w * .92 * (i / 12 - 1), mz + (up(w * .92 * (i / 12 - 1)) + dn(w * .92 * (i / 12 - 1))) / 2, 0.016) for i in range(25)], 0.007 * ms, dark, 6)
                    for i in range(-3, 4):
                        x = w * i / 4.2
                        B.tube([on(x, mz + tz(x, v), 0.015) for v in (0.0, 0.5, 1.0)], 0.0045 * ms, dark, 5)
            if tg:
                def tw(u, v):
                    x = w * 0.60 * (2 * u - 1)
                    b = dn(x)
                    return on(x, mz + b + 0.012 + (up(0) - ml) * 0.40 * (1 - (2 * u - 1) ** 2) ** 0.6 * v, 0.011)
                B.grid(tw, 16, 5, tongue, flip=True)
            ring = [(w * (2 * i / 24 - 1), up(w * (2 * i / 24 - 1))) for i in range(25)] + \
                   [(w * (1 - 2 * i / 24), dn(w * (1 - 2 * i / 24))) for i in range(1, 25)]
            B.tube([on(x, mz + z, 0.004) for x, z in ring], 0.024 * ms, lip, 8)
        mouths[mn] = _fb_objs(B, head, col)
    pup = em.node_tree.nodes["pupil"]
    return dict(eyes=eyes, mouths=mouths, pupil=pup, s=s, odd=1, rest=D.get("rest", "neutral"))


def _fb_objs(B, parent, col):
    out = []
    before = set(bpy.data.objects)
    for ob in B.build(parent):
        for c in list(ob.users_collection):
            c.objects.unlink(ob)
        col.objects.link(ob)
        out.append(ob)
    return out


# ------------------------------------------------------------------ hair and fur

def curls(B, mat, on_head, rng, n=170, size=0.15, r=0.052, accept=lambda d: True, puff=0.04, turns=1.35):
    """Tight round curls covering the scalp. on_head(dir) -> (point, normal)."""
    done, k = [], 0
    while len(done) < n and k < n * 40:
        k += 1
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        if not accept(d) or any((d - q).length < 0.75 * size for q in done):
            continue
        done.append(d)
        p, nn = on_head(d)
        t = nn.orthogonal().normalized()
        t = Matrix.Rotation(rng.uniform(0, 6.28), 3, nn) @ t
        b = nn.cross(t)
        sz = size * rng.uniform(0.75, 1.25)
        pts, m = [], 16
        a0 = rng.uniform(0, 6.28)
        for i in range(m + 1):
            u = i / m
            a = a0 + 2 * math.pi * turns * u
            q = sz * (0.62 + 0.38 * u) * (1 - 0.55 * u ** 3)
            pts.append(p + nn * (puff + sz * 1.15 * u) + t * math.cos(a) * q + b * math.sin(a) * q)
        B.tube(pts, [r * sz / size * (1.05 - 0.45 * (i / m) ** 2) for i in range(m + 1)], mat, 7)


def strands(name, me, mat, n, length, radius, parent, col, rng, gravity=0.35, curl=0.25, accept=None, comb=None, segs=4, clump=0.0):
    """Real hair: n thin curves growing out of a mesh (fur, fuzz, fringe). Works in Cycles."""
    me.calc_loop_triangles()
    tris = me.loop_triangles
    area = [t.area for t in tris]
    pts, cnt = [], 0
    picks = rng.choices(range(len(tris)), area, k=n * 3)
    V = me.vertices
    roots = []
    for i in picks:
        if cnt >= n:
            break
        t = tris[i]
        a, b = rng.random(), rng.random()
        if a + b > 1:
            a, b = 1 - a, 1 - b
        v0, v1, v2 = (V[j] for j in t.vertices)
        p = v0.co + (v1.co - v0.co) * a + (v2.co - v0.co) * b
        nn = (v0.normal + (v1.normal - v0.normal) * a + (v2.normal - v0.normal) * b).normalized()
        k = accept(p) if accept else 1.0
        if k <= 0 or rng.random() > k:
            continue
        L = length(p) if callable(length) else length
        L *= rng.uniform(0.65, 1.2)
        d = nn.copy()
        if comb:
            d = (d + Vector(comb(p))).normalized()
        d = (d + Vector((rng.gauss(0, curl), rng.gauss(0, curl), rng.gauss(0, curl))) * 0.5).normalized()
        if clump:
            w = Vector((noise.noise(p * 5), noise.noise(p * 5 + Vector((9, 0, 0))), noise.noise(p * 5 + Vector((0, 9, 0)))))
            d = (d + w * clump).normalized()
        q = p.copy()
        pts.append(q.copy())
        for s_ in range(segs):
            q = q + d * (L / segs)
            d = (d + Vector((0, 0, -gravity / segs)) - nn * 0.05 * s_).normalized()
            pts.append(q.copy())
        cnt += 1
    if not cnt:                                             # (an empty curves object crashes Blender)
        return None
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([segs + 1] * cnt)
    cu.attributes["position"].data.foreach_set("vector", [c for p in pts for c in p])
    rad = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    rad.data.foreach_set("value", [radius * (1 - 0.8 * (j / segs) ** 1.5) for _ in range(cnt) for j in range(segs + 1)])
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    col.objects.link(ob)
    ob.parent = parent
    return ob


def hair_mat(name, color, rough=0.55, tip=None):
    m, nt, b = _nt(name)
    b.inputs["Base Color"].default_value = S.hexcol(color)
    L = nt.links.new
    hi, mx, ht = nt.nodes.new("ShaderNodeHairInfo"), nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeHueSaturation")
    mx.data_type = "RGBA"
    L(hi.outputs["Intercept"], mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = S.hexcol(color), S.hexcol(tip or color)
    mr = nt.nodes.new("ShaderNodeMapRange")
    L(hi.outputs["Random"], mr.inputs[0])
    mr.inputs[3].default_value, mr.inputs[4].default_value = 0.72, 1.25
    L(mr.outputs[0], ht.inputs["Value"])
    L(mx.outputs[2], ht.inputs["Color"])
    L(ht.outputs[0], b.inputs["Base Color"])
    _set(b, Roughness=rough, Specular_IOR_Level=0.3)
    return m


# ------------------------------------------------------------------ bodies

SPX, SPZ = 9.0, 11.2                              # stitches per stud: around, upwards


def loft(B, pts, rx, ry, mat, nu=36, sub=5, su=None, sv=None, phase=0.25, wr=0.0, seed=0.0, shape=1.0, v0=0.0, up=(0, 1, 0), pleat=None):
    """Smooth sleeve through pts (Catmull-Rom). rx / ry: half widths at every point (ry along `up`). su: repeats of the
    pattern around (UV units), sv: UV units per stud along. wr: soft wrinkles. pleat(t, a) -> extra radius factor."""
    P = [Vector(p) for p in pts]
    n = len(P)

    def cr(A, i, t):
        g = lambda k: A[max(0, min(n - 1, k))]
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        return 0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
    C, X, Y = [], [], []
    for i in range(n - 1):
        for k in range(sub):
            t = k / sub
            C.append(cr(P, i, t)); X.append(cr(rx, i, t)); Y.append(cr(ry, i, t))
    C.append(P[-1]); X.append(rx[-1]); Y.append(ry[-1])
    m = len(C)
    up = Vector(up)
    Ls, L = [v0], v0
    for a, b in zip(C, C[1:]):
        L += (b - a).length
        Ls.append(L)
    ring = []
    for i, c in enumerate(C):
        t = (C[min(i + 1, m - 1)] - C[max(i - 1, 0)]).normalized()
        w = (up - t * up.dot(t)).normalized()
        u = w.cross(t)
        ring.append((c, u, w))
    circ = 2 * math.pi * max(max(X), max(Y))
    su = su or max(1, round(circ * SPX))
    sv = sv or SPZ

    def fn(uu, vv):
        i = round(vv * (m - 1))
        c, u, w = ring[i]
        a = 2 * math.pi * uu
        k = 1.0
        if wr:
            k += wr * (0.6 * noise.noise((math.cos(a) * 1.2 + seed, math.sin(a) * 1.2, Ls[i] * 2.6)) + 0.4 * noise.noise((math.cos(a) * 2.6, math.sin(a) * 2.6 + seed, Ls[i] * 6)))
        if pleat:
            k *= pleat(Ls[i] - v0, a, L - v0)
        return c + u * (_sq(math.cos(a), shape) * X[i] * k) + w * (_sq(math.sin(a), shape) * Y[i] * k)
    B.grid(fn, nu, m - 1, mat, lambda uu, vv: ((uu - phase) * su, Ls[round(vv * (m - 1))] * sv), flip=True)
    return L - v0


def hand(side, s=1.0, curl=0.5, fingers=4):
    """Pieces of a soft cartoon hand hanging down from (0, 0, 0): palm toward the body, thumb forward."""
    x = -side
    p = [ell((0, 0, -0.17 * s), (0.105 * s, 0.17 * s, 0.17 * s))]
    for i in range(fingers):
        u = i / (fingers - 1) - 0.5
        y = -u * 0.27 * s
        L = (0.21 - 0.05 * abs(u) * 2) * s
        c = curl * (1 + 0.15 * u)
        a, b = Vector((0, y, -0.28 * s)), None
        b = a + Vector((x * 0.25 * c * L, y * 0.12, -L * (0.62 - 0.10 * c)))
        q = b + Vector((x * 0.75 * c * L, y * 0.05, -L * 0.55 * (1 - 0.55 * c)))
        p.append(cap([a, b, q], [0.058 * s, 0.056 * s, 0.050 * s], 12))
    p.append(cap([(x * 0.02 * s, 0.12 * s, -0.10 * s), (x * 0.06 * s, 0.23 * s, -0.20 * s), (x * 0.09 * s, 0.25 * s, -0.31 * s)], [0.062 * s, 0.060 * s, 0.050 * s], 12))
    return p


def mitten(side, s=1.0):
    x = -side
    return [ell((x * 0.02 * s, -0.01, -0.24 * s), (0.125 * s, 0.185 * s, 0.25 * s)), cap([(0, 0.12 * s, -0.13 * s), (x * 0.04 * s, 0.25 * s, -0.23 * s)], [0.075 * s, 0.07 * s], 12)]


def _empty(name, col, parent, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    col.objects.link(e)
    e.parent, e.location = parent, loc
    return e


def build(design, name=None):
    D = dict(DESIGNS[design])
    name = name or design
    if D.get("animal"):
        return D["animal"](name, D)
    rng = random.Random(D.get("seed", 5))
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    root = _empty(name + "_root", col, None)
    size = _empty(name + "_size", col, root)
    size.scale = (D["size"],) * 3
    J, P = {}, {}
    D["_rng"], D["_col"], D["_name"] = rng, col, name
    D["_skin"] = clay(name + "_skin", vcol=True, rough=0.52, sss=D.get("sss", 0.15), bump=0.035)

    def part(pn, parent, jloc, ploc):
        J[pn] = _empty("%s_%s_joint" % (name, pn), col, parent, jloc)
        P[pn] = _empty("%s_%s" % (name, pn), col, J[pn], ploc)
        return P[pn]
    T = part("Torso", size, (0, 0, 3.0), (0, 0, 0))
    hd = part("Head", T, (0, 0, D.get("neck_z", 1.0)), (0, 0, 0))
    sx, ax, sz = D["shoulder_x"], D.get("arm_out", 0.14), D.get("shoulder_z", 0.5)
    bend = {}
    for side, n in ((-1, "Left Arm"), (1, "Right Arm")):
        A = part(n, T, (side * sx, 0, sz), (side * ax, 0, -0.5))
        eb = _empty("%s_%s_elbow" % (name, n), col, A, (-side * ax * 0.35, 0, D.get("elbow_z", -0.22)))
        fa = _empty("%s_%s_fore" % (name, n), col, eb, (side * ax * 0.35, 0, -D.get("elbow_z", -0.22)))
        bend[n] = eb
        D["arm"](D, A, fa, side, (-side * ax, 0, 0.5), Vector((-side * ax * 0.35, 0, D.get("elbow_z", -0.22))))
        P[n] = fa
    for side, n in ((-1, "Left Leg"), (1, "Right Leg")):
        g = part(n, T, (side * D.get("hip_x", 0.42), 0, -1.0), (0, 0, -1.0))
        D["leg"](D, g, side)
    D["torso"](D, T)
    # head: a mesh object stands in for the Roblox head (the face kit hangs on it)
    me = D["head"](D)
    ho = _obj(name + "_headmesh", me, D["_skin"], hd, col, (0, 0, 0))
    kit = _face_kit(name, D, ho, me, col)
    D["hair"](D, ho, me)
    toon = Toon(kit, sum(map(ord, name)))
    toon.elbows, toon.D = bend, D

    def pose(joints):
        for n, e in bend.items():
            r = joints.get(n, (0, 0, 0))[0]
            e.rotation_euler = (math.radians(D.get("elbow0", 10)) + min(0.5, abs(r) * 0.22), 0, 0)
    toon.pose = pose
    pose({})
    toon.update(D.get("rest"), 0.0)
    P["Head"] = ho
    return dict(root=root, joints=J, parts=P, collection=col, height=D["size"], type="R6", root_part="Torso", data=D, toon=toon)


def on_mesh(me, centre):
    bm = bmesh.new()
    bm.from_mesh(me)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    c = Vector(centre)

    def f(d):
        h = bvh.ray_cast(c + d * 4, -d)
        return (h[0], h[1]) if h[0] is not None else (c + d * 0.8, d)
    return f


# ------------------------------------------------------------------ shared body pieces

def sweater_torso(body, ribm, prof, hem=(-1.10, -0.86), collar=0.15, pat_front=15.5, repeats=2, cols=24):
    """Sweater: prof = [(z, half width, half depth), ...] bottom to top; pattern column pat_front faces the camera."""
    def f(D, T):
        B = K.FB("sweater")
        z = [p[0] for p in prof]
        loft(B, [(0, p[3] if len(p) > 3 else 0, p[0]) for p in prof], [p[1] for p in prof], [p[2] for p in prof], body, nu=64, sub=6,
             su=cols * repeats, phase=0.25 - pat_front / (cols * repeats), wr=0.055, seed=3.0, shape=0.9)
        b = prof[0]
        if ribm:
            h0, h1 = hem
            loft(B, [(0, 0, h0), (0, 0, (h0 + h1) / 2), (0, 0, h1)], [b[1] * 0.95, b[1] * 1.0, b[1] * 0.97], [b[2] * 0.95, b[2] * 1.0, b[2] * 0.97], ribm, nu=64, wr=0.02, shape=0.9, sub=4)
            t = prof[-1]
            if collar:
                r = t[1]
                loft(B, [(0, 0, t[0] - 0.10), (0, 0.0, t[0] + collar * 0.25), (0, 0.01, t[0] + collar), (0, 0.01, t[0] + collar * 0.75)],
                     [r * 1.03, r * 1.20, r * 1.08, r * 0.86], [t[2] * 1.03, t[2] * 1.20, t[2] * 1.08, t[2] * 0.86], ribm, nu=48, sub=5, wr=0.03)
        _fb_objs(B, T, D["_col"])
    return f


def sleeve(D, B_up, B_lo, side, sh, el, mat, cuffm, r=(0.30, 0.27, 0.24, 0.20), wrist=-0.84, wr=0.10, cuff=True, pleat=None):
    s = Vector(sh)
    d = Vector((side * 0.02, 0, 0))
    loft(B_up, [s + Vector((-side * 0.24, 0, 0.12)), s + Vector((-side * 0.03, 0, -0.05)), s.lerp(el, 0.5) + d, el, el + Vector((0, 0, -0.10))],
         [r[0] * 0.45, r[0], r[1] * 1.03, r[1], r[1] * 0.80], [r[0] * 0.55, r[0] * 1.02, r[1] * 1.03, r[1], r[1] * 0.80], mat, nu=32, wr=wr, seed=side * 4.0, sub=6, pleat=pleat)
    w = Vector((0, 0, wrist))
    loft(B_lo, [el + Vector((0, 0, 0.13)), el + Vector((0, 0, 0.04)), el.lerp(w, 0.55), w + Vector((0, 0, 0.13)), w + Vector((0, 0, 0.05))],
         [r[1] * 0.70, r[1] * 0.99, r[2] * 1.04, r[2] * 1.05, r[3] * 0.95], [r[1] * 0.70, r[1] * 0.99, r[2] * 1.04, r[2] * 1.05, r[3] * 0.95], mat, nu=32, wr=wr, seed=side * 7.0, sub=6, pleat=pleat)
    if cuff:
        loft(B_lo, [w + Vector((0, 0, 0.12)), w + Vector((0, 0, 0.02)), w + Vector((0, 0, -0.08)), w + Vector((0, 0, -0.06))],
             [r[3] * 1.0, r[3] * 1.06, r[3] * 0.97, r[3] * 0.6], [r[3] * 1.0, r[3] * 1.06, r[3] * 0.97, r[3] * 0.6], cuffm, nu=32, sub=4)


def boot(B, m, sole, lace=None, side=1, z=-1.0, L=0.34, W=0.235, shaft=0.62, r=0.27):
    """Sturdy winter boot, sole on the floor (z)."""
    def up(u, v):
        a = 2 * math.pi * u
        t = v
        if t < 0.5:                                # foot part, squashed ellipse that leans forward
            k = t / 0.5
            q = math.sin(k * math.pi / 2)
            y0, ry, rx = 0.13 - 0.02 * k, L * (1 - 0.0 * k), W
            zz = z + 0.10 + 0.27 * k
            f = max(0.0, math.sin(a))              # toe: lower towards the front
            y = y0 + ry * math.sin(a) * (1 - 0.22 * k * f)
            x = rx * math.cos(a) * (1 + 0.05 * math.sin(k * 3.1))
            zz -= 0.08 * k * f
            k2 = smooth(0.55, 1.0, k)
            y = y * (1 - k2) + (0.02 + r * math.sin(a)) * k2
            x = x * (1 - k2) + (r * math.cos(a)) * k2
            return (x, y, zz)
        k = (t - 0.5) / 0.5
        rr = r * (1 + 0.03 * math.sin(k * 9) + 0.05 * k)
        return (rr * math.cos(a), 0.02 + rr * math.sin(a), z + 0.37 + (shaft - 0.27) * k)
    B.grid(up, 40, 26, m, lambda u, v: (u * 6, v * 4))
    B.grid(lambda u, v: ((W * 1.07) * math.cos(6.2832 * u) * min(1, v * 9), 0.13 + (L * 1.05) * math.sin(6.2832 * u) * min(1, v * 9), z + 0.0 + 0.13 * max(0, (v - 0.111) / 0.889)), 40, 18, sole, smooth=False)


def paint_skin(D, blush=(), spots=0, nose=None, shadow=None):
    """Vertex colours: skin with rosy cheeks, a redder nose, freckles, stubble."""
    base, red = lin(D["skin"]), lin(D.get("blush", "#d9644f"))
    rg = random.Random(9)
    fr = [(rg.choice((-1, 1)) * rg.uniform(0.12, 0.46), rg.uniform(-0.14, 0.04)) for _ in range(spots)]

    def f(p):
        c = base.copy()
        for x, z, r, k in blush:
            if p.y > 0:
                d = math.hypot(abs(p.x) - x, p.z - z)
                c = c.lerp(red, k * math.exp(-(d / r) ** 2))
        if nose and p.y > nose[0]:
            c = c.lerp(red, nose[1] * smooth(nose[0], nose[0] + 0.15, p.y) * math.exp(-((p.x / 0.25) ** 2 + ((p.z - nose[2]) / 0.25) ** 2)))
        for x, z in fr:
            if p.y > 0.2 and math.hypot(p.x - x, p.z - (D.get("cheek_z", 0.7) + z)) < 0.021:
                c = c * 0.62
        if shadow:
            c = c.lerp(lin(shadow[0]), shadow[1](p))
        return c
    return f


# ------------------------------------------------------------------ Otto: nine, big curls, forest-green Christmas sweater

def otto_head(D):
    p = [ell((0, 0, 0.82), (0.80, 0.75, 0.76)), ell((0, 0.10, 0.52), (0.66, 0.62, 0.46)), ell((0, 0.30, 0.26), (0.30, 0.30, 0.18)),
         cap([(0, 0, -0.10), (0, 0.02, 0.35)], [0.24, 0.27]), ell((0, 0.80, 0.70), (0.175, 0.16, 0.145))]
    for s in (-1, 1):
        p += [ell((s * 0.40, 0.40, 0.50), (0.30, 0.30, 0.25)), ell((s * 0.82, -0.04, 0.72), (0.10, 0.17, 0.20), (0, s * 14, 0)), ell((s * 0.88, 0.02, 0.60), (0.07, 0.09, 0.09))]
    return sculpt("otto_head", p, 0.032, 10, paint_skin(D, blush=((0.44, 0.52, 0.22, 0.45),), spots=0, nose=(0.62, 0.35, 0.70)))


def otto_hair(D, ho, me):
    rng, f = D["_rng"], on_mesh(me, (0, -0.02, 0.86))
    m1 = clay("otto_curl", "#33200f", 0.68, 0.0, 0.25, bump=0.07, scale=45, sheen=0.3)
    m2 = clay("otto_curl2", "#4c2e18", 0.68, 0.0, 0.25, bump=0.07, scale=45, sheen=0.3)
    ok = lambda d: d.z > (0.76 if d.y > 0.25 else 0.15 if d.y > -0.15 else -0.38) and not (abs(d.x) > 0.75 and d.z < 0.22 and d.y > -0.25)
    for i, (m, n) in enumerate(((m1, 210), (m2, 150))):
        B = K.FB("curls%d" % i)
        curls(B, m, f, rng, n, 0.150, 0.043, ok, 0.02 + 0.10 * i, 1.8)
        _fb_objs(B, ho, D["_col"])
    B = K.FB("scalp")                               # a dark cap under the curls, no skin showing through
    B.grid(lambda u, v: (lambda d: f(d)[0] + d * 0.035)(Vector((math.cos(6.2832 * u) * math.sin(v * 1.95), math.sin(6.2832 * u) * math.sin(v * 1.95), math.cos(v * 1.95)))
           if not (math.sin(6.2832 * u) > 0.1 and v * 1.95 > 0.70) else Vector((math.cos(6.2832 * u) * math.sin(0.68), math.sin(6.2832 * u) * math.sin(0.68), math.cos(0.68)))), 40, 20, m1)
    _fb_objs(B, ho, D["_col"])


def otto_arm(D, up, lo, side, sh, el):
    B, C = K.FB("slv"), K.FB("slv2")
    sleeve(D, B, C, side, sh, el, knit("o_plain", "otto_plain"), knit("o_rib", "otto_rib"), r=(0.29, 0.27, 0.255, 0.20))
    _fb_objs(B, up, D["_col"]); _fb_objs(C, lo, D["_col"])
    me = sculpt("hand", hand(side, 1.12), 0.017, 8, lambda p: lin(D["skin"]).lerp(lin("#c65f49"), 0.25 * smooth(-0.30, -0.50, p.z)))
    _obj("hand", me, D["_skin"], lo, D["_col"], (0, 0, -0.86))


def otto_leg(D, g, side):
    B = K.FB("leg")
    pj = flannel("otto_pj", "#c23a33", "#f1e4cc", "#8f2424")
    loft(B, [(-side * 0.06, 0, 1.12), (0, 0, 0.8), (0.01 * side, 0.02, 0.1), (0, 0, -0.42), (0, 0, -0.60), (0, 0, -0.56)], [0.36, 0.40, 0.36, 0.33, 0.33, 0.24], [0.38, 0.42, 0.37, 0.34, 0.34, 0.24], pj, nu=36,
         wr=0.10, seed=side * 3.3, su=2, sv=0.85)
    if D.get("boots"):                                       # outdoors: rubber snow boots, fluffy sock tops showing
        rub = clay("otto_boot%d" % side, "#e0a526", 0.28, 0, 0.6, 0.5, bump=0.02)
        boot(B, rub, clay("otto_sole%d" % side, "#3a2a18", 0.8, 0), L=0.40, W=0.25, shaft=0.62, r=0.285)
        loft(B, [(0, 0.02, -0.40), (0, 0.02, -0.28), (0, 0.02, -0.18), (0, 0.02, -0.20)], [0.27, 0.35, 0.33, 0.26], [0.27, 0.35, 0.33, 0.26], knit("otto_bootsock", "cream"), nu=32, wr=0.05)
        _fb_objs(B, g, D["_col"])
        return
    sock = knit("sock%d" % side, "otto_sock_a" if side < 0 else "otto_sock_b")
    loft(B, [(0, 0, -0.42), (0, 0, -0.62), (0, 0.02, -0.76), (0, 0.14, -0.84), (0, 0.32, -0.855), (0, 0.44, -0.87), (0, 0.50, -0.88)], [0.20, 0.205, 0.21, 0.215, 0.215, 0.16, 0.02],
         [0.20, 0.205, 0.20, 0.155, 0.142, 0.115, 0.02], sock, nu=32, wr=0.08, seed=side, su=14, up=(0, 0.8, 0.6))
    B.grid(lambda u, v: (0.19 * math.cos(6.2832 * u) * math.sin(math.pi * v), -0.02 + 0.19 * math.sin(6.2832 * u) * math.sin(math.pi * v), -0.81 + 0.19 * math.cos(math.pi * v)), 20, 12, sock, lambda u, v: (u * 12, v * 6))
    _fb_objs(B, g, D["_col"])


def flannel(name, a, b, c):
    """Soft striped pyjama cloth (procedural, UV: 1 = one stripe pair)."""
    m, nt, bs = _nt(name)
    L, N = nt.links.new, nt.nodes.new
    tc, sp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    L(tc.outputs["UV"], sp.inputs[0])
    mu, fr = N("ShaderNodeMath"), N("ShaderNodeMath")
    mu.operation, fr.operation = "MULTIPLY", "FRACT"
    L(sp.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 7.0
    L(mu.outputs[0], fr.inputs[0])
    r = N("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, S.hexcol(a)
    e[1].position, e[1].color = 0.50, S.hexcol(b)
    for p, cc in ((0.72, c), (0.78, b)):
        x = e.new(p)
        x.color = S.hexcol(cc)
    L(fr.outputs[0], r.inputs[0])
    L(r.outputs[0], bs.inputs["Base Color"])
    nz, bp = N("ShaderNodeTexNoise"), N("ShaderNodeBump")
    nz.inputs["Scale"].default_value = 60
    L(tc.outputs["Object"], nz.inputs["Vector"])
    L(nz.outputs["Fac"], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.5, 0.02
    L(bp.outputs[0], bs.inputs["Normal"])
    _set(bs, Roughness=0.95, Specular_IOR_Level=0.1, Sheen_Weight=0.5)
    return m


def otto_torso(D, T):
    sweater_torso(knit("o_body", "otto_body"), knit("o_rib", "otto_rib"),
                  [(-0.98, 0.76, 0.62), (-0.80, 0.87, 0.71), (-0.35, 0.87, 0.71), (0.15, 0.78, 0.64), (0.50, 0.66, 0.54), (0.74, 0.46, 0.42), (0.90, 0.33, 0.33)], collar=0.17)(D, T)
    B = K.FB("seat")
    loft(B, [(0, 0, -1.38), (0, 0, -1.25), (0, 0, -1.02), (0, 0, -0.8)], [0.35, 0.70, 0.76, 0.6], [0.30, 0.52, 0.60, 0.5], flannel("otto_pj2", "#c23a33", "#f1e4cc", "#8f2424"), nu=40, su=4, sv=0.85)
    _fb_objs(B, T, D["_col"])


# ------------------------------------------------------------------ Twig: tall, thin, long nose, a hat that is too small

def twig_head(D):
    p = [ell((0, -0.02, 0.92), (0.47, 0.50, 0.62)), ell((0, 0.10, 0.42), (0.35, 0.37, 0.34)), ell((0, 0.27, 0.16), (0.17, 0.17, 0.15)),
         cap([(0, -0.04, -0.42), (0, 0.02, 0.35)], [0.17, 0.20]), cap([(0, 0.40, 0.84), (0, 0.72, 0.70), (0, 0.98, 0.52)], [0.11, 0.115, 0.095], 20), ell((0, 0.10, -0.14), (0.09, 0.10, 0.08))]
    for s in (-1, 1):
        p += [ell((s * 0.50, -0.06, 0.74), (0.07, 0.16, 0.22), (0, s * 22, s * -18)), ell((s * 0.24, 0.32, 0.50), (0.15, 0.15, 0.20)), ell((s * 0.10, 0.52, 0.76), (0.07, 0.10, 0.07))]
    stub = ("#7d7f86", lambda q: 0.34 * smooth(0.52, 0.30, q.z) * smooth(0.02, 0.12, q.z) * smooth(-0.05, 0.12, q.y))
    return sculpt("twig_head", p, 0.026, 7, paint_skin(D, blush=((0.25, 0.52, 0.13, 0.30),), nose=(0.62, 0.55, 0.58), shadow=stub))


def twig_hair(D, ho, me):
    col, f, rng = D["_col"], on_mesh(me, (0, 0, 0.9)), D["_rng"]
    hm = clay("twig_hair", "#b5622b", 0.6, 0, 0.3, bump=0.08, scale=40)
    B = K.FB("twig_hair")
    for s in (-1, 1):                                        # wispy side hair sticking out under the hat, thin moustache
        for i in range(9):
            a = math.radians(-50 + 95 * i / 8)
            d = Vector((s * math.cos(a), math.sin(a) * 0.9 - 0.12, 0.20)).normalized()
            p, n = f(d)
            q = p + Vector((s * 0.12, -0.03, -0.10 + rng.uniform(-.03, .03)))
            B.tube([p, p.lerp(q, 0.5) + n * 0.07, q + n * 0.06 + Vector((s * 0.05, 0, -0.08)), q + n * 0.13 + Vector((s * 0.07, 0, -0.10))], [0.05, 0.055, 0.035, 0.004], hm, 8)
        B.tube([(s * 0.015, 0.545, 0.475), (s * 0.12, 0.50, 0.455), (s * 0.24, 0.47, 0.44), (s * 0.35, 0.50, 0.47), (s * 0.41, 0.54, 0.55), (s * 0.37, 0.56, 0.61)], [0.022, 0.036, 0.030, 0.020, 0.013, 0.005], hm, 8)
    _fb_objs(B, ho, col)
    kn, B = knit("twig_beanie", "beanie"), K.FB("beanie")
    loft(B, [(0, -0.06, 1.19), (0, -0.06, 1.33), (0, -0.06, 1.35)], [0.475, 0.495, 0.44], [0.50, 0.52, 0.46], kn, nu=48, su=33, wr=0.02)
    loft(B, [(0, -0.06, 1.27), (0, -0.07, 1.45), (0.01, -0.09, 1.62), (0.02, -0.12, 1.73), (0.02, -0.13, 1.755)], [0.465, 0.44, 0.33, 0.15, 0.02], [0.49, 0.46, 0.34, 0.15, 0.02], kn, nu=48, su=33, wr=0.05)
    _fb_objs(B, ho, col)
    pm = ell((0.03, -0.14, 1.83), 0.10)
    strands("pom", pm, hair_mat("twig_pom", "#e3b04b", 0.9), 1300, 0.12, 0.008, ho, col, rng, 0.05, 0.5)


def coat_mat(name, color, tile=1.3, sheen=0.4):
    m = K.film_mat(name, "cloth", tile, color, 1.0, 1.5, bump=0.35, rough=0.95, spec=0.1, sat=0.2)
    _set(m.node_tree.nodes["Principled BSDF"], Sheen_Weight=sheen)
    return m


def twig_torso(D, T):
    col, cm = D["_col"], coat_mat("twig_coat", "#2f5a63")
    D["_coat"] = cm
    B = K.FB("coat")
    pr = [(-1.62, 0.66, 0.54), (-1.45, 0.62, 0.50), (-1.0, 0.53, 0.42), (-0.55, 0.47, 0.37), (-0.1, 0.47, 0.37), (0.35, 0.52, 0.38), (0.62, 0.47, 0.34), (0.82, 0.29, 0.25), (0.95, 0.20, 0.20)]
    loft(B, [(0, 0, p[0]) for p in pr], [p[1] for p in pr], [p[2] for p in pr], cm, nu=64, sub=7, su=4, sv=1, wr=0.07, seed=1.0, shape=0.85)
    dk = clay("twig_dark", "#16262b", 0.7, 0)
    B.tube([(0.10, 0.385, 0.50), (0.09, 0.40, 0.1), (0.09, 0.385, -0.4), (0.10, 0.43, -0.95), (0.13, 0.535, -1.55)], 0.012, dk, 6)
    bt = clay("twig_button", "#d9a441", 0.35, 0, 0.5, 0.4)
    for i in range(4):
        z = 0.28 - 0.38 * i
        y = 0.40 + (0.05 if z < -0.7 else 0.0)
        for s in (-1, 1):
            B.tube([(s * 0.19, y - 0.045, z), (s * 0.19, y + 0.012, z)], 0.055, bt, 14)
    for s in (-1, 1):                                        # pocket flaps
        B.box((s * 0.33, 0.40, -0.72), (0.26, 0.05, 0.11), cm, (0, 0, -s * 32), ch=0.02)
    sc = knit("twig_scarf", "scarf_twig")
    loft(B, [(0.30 * math.cos(a) * 1.0, 0.27 * math.sin(a) + 0.02, 0.93 + 0.07 * math.sin(a * 2 + 1) - 0.05 * math.sin(a)) for a in [math.radians(20 + 36 * i) for i in range(12)]],
         [0.13] * 12, [0.115] * 12, sc, nu=20, sub=5, wr=0.10, su=12, up=(0, 0, 1))
    loft(B, [(0.17, 0.36, 0.92), (0.23, 0.47, 0.70), (0.22, 0.475, 0.35), (0.25, 0.47, 0.0), (0.24, 0.475, -0.22)], [0.10, 0.145, 0.15, 0.155, 0.16], [0.10, 0.05, 0.045, 0.045, 0.04], sc, nu=20, sub=6, wr=0.08, su=12)
    for i in range(7):
        x = 0.10 + 0.047 * i
        B.tube([(x, 0.475, -0.19), (x, 0.48, -0.36)], [0.020, 0.012], sc, 6)
    _fb_objs(B, T, col)


def glove_mat(name, color):
    return clay(name, color, 0.45, 0.0, 0.45, bump=0.05, scale=16)


def twig_arm(D, up, lo, side, sh, el):
    B, C = K.FB("slv"), K.FB("slv2")
    cm = coat_mat("twig_coat%d" % side, "#2f5a63")
    sleeve(D, B, C, side, sh, el, cm, cm, r=(0.215, 0.19, 0.18, 0.165), cuff=False, wr=0.12)
    dk = coat_mat("twig_cuff%d" % side, "#24474f")
    loft(C, [(0, 0, -0.62), (0, 0, -0.70), (0, 0, -0.84), (0, 0, -0.80)], [0.19, 0.205, 0.20, 0.13], [0.19, 0.205, 0.20, 0.13], dk, nu=28)
    _fb_objs(B, up, D["_col"]); _fb_objs(C, lo, D["_col"])
    _obj("hand", sculpt("hand", hand(side, 1.10, 0.6), 0.016, 5), glove_mat("twig_glove%d" % side, "#3b2a22"), lo, D["_col"], (0, 0, -0.84))


def twig_leg(D, g, side):
    B = K.FB("leg")
    loft(B, [(0, 0, 1.05), (0, 0, 0.6), (0, 0.02, 0.0), (0, 0, -0.5), (0, 0, -0.70)], [0.22, 0.215, 0.19, 0.185, 0.20], [0.24, 0.225, 0.20, 0.19, 0.20], coat_mat("twig_trs%d" % side, "#4b4038"), nu=30, su=2, sv=1, wr=0.12, seed=side * 2.0)
    boot(B, clay("twig_boot%d" % side, "#4a2d1c", 0.42, 0, 0.5, bump=0.06, scale=14), clay("twig_sole%d" % side, "#14100e", 0.8, 0), L=0.40, W=0.185, shaft=0.60, r=0.205)
    _fb_objs(B, g, D["_col"])


# ------------------------------------------------------------------ Mudge: short, wide, puffer jacket, trapper hat

def mudge_head(D):
    p = [ell((0, -0.02, 0.74), (0.66, 0.62, 0.58)), ell((0, 0.10, 0.36), (0.80, 0.66, 0.42)), ell((0, 0.38, 0.10), (0.42, 0.34, 0.24)),
         cap([(0, 0, -0.15), (0, 0, 0.2)], [0.42, 0.45]), ell((0, 0.74, 0.56), (0.235, 0.21, 0.195))]
    for s in (-1, 1):
        p += [ell((s * 0.13, 0.70, 0.50), (0.12, 0.12, 0.10)), ell((s * 0.46, 0.38, 0.40), (0.30, 0.30, 0.26)), ell((s * 0.70, 0.0, 0.55), (0.09, 0.15, 0.17))]
    stub = ("#4a4a52", lambda q: 0.52 * smooth(0.46, 0.24, q.z + 0.10 * abs(q.x)) * smooth(-0.1, 0.15, q.y) * smooth(-0.22, -0.05, q.z))
    return sculpt("mudge_head", p, 0.032, 9, paint_skin(D, blush=((0.46, 0.42, 0.20, 0.42),), nose=(0.70, 0.62, 0.55), shadow=stub))


def mudge_hair(D, ho, me):
    col, rng = D["_col"], D["_rng"]
    chk = K.film_mat("mudge_hat", "cloth", 1.0, "#8e3b2f", 1.0, 1.5, bump=0.4, rough=0.95, sat=0.2)
    f = on_mesh(me, (0, 0, 0.72))
    B = K.FB("trapper")
    loft(B, [(0, -0.05, 0.94), (0, -0.06, 1.12), (0, -0.07, 1.30), (0, -0.08, 1.42), (0, -0.08, 1.45)], [0.70, 0.68, 0.56, 0.28, 0.02], [0.68, 0.66, 0.54, 0.28, 0.02], chk, nu=48, su=4, sv=1, wr=0.05)
    _fb_objs(B, ho, col)
    fur = hair_mat("mudge_fur", "#8a6a4c", 0.8, "#d8bf98")
    pad = sculpt("furband", [cap([(0.66 * math.sin(a), 0.62 * math.cos(a) - 0.03, 1.03 + 0.03 * math.cos(a)) for a in [math.radians(-100 + 20 * i) for i in range(11)]], [0.135] * 11, 12),
                             cap([(0.66 * math.sin(a), 0.62 * math.cos(a) - 0.05, 0.98) for a in [math.radians(95 + 17 * i) for i in range(11)]], [0.10] * 11, 12)] +
                 [cap([(s * 0.74, -0.06, 0.92), (s * 0.83, -0.02, 0.62), (s * 0.86, 0.02, 0.36)], [0.15, 0.17, 0.13], 14) for s in (-1, 1)], 0.04, 4)
    _obj("furband", pad, clay("mudge_pad", "#7a5a3e", 0.9, 0), ho, col)
    strands("mudge_furs", pad, fur, 9000, 0.115, 0.0062, ho, col, rng, 0.35, 0.35, clump=0.55)
    strands("mudge_stub", me, hair_mat("mudge_stubh", "#3b3535", 0.8), 1500, 0.030, 0.0042, ho, col, rng, 0.1, 0.3, segs=2,
            accept=lambda q: 1.0 if (q.y > 0.12 and -0.05 < q.z < 0.33 - 0.12 * abs(q.x) and not (abs(q.x) < 0.36 and 0.10 < q.z)) else 0.0)


def puffer(color, name="puffer"):
    return clay(name, color, 0.34, 0.0, 0.5, 0.25, bump=0.05, scale=5)


def _puff(n):
    return lambda l, a, L: 0.90 + 0.14 * abs(math.sin(math.pi * n * l / L)) ** 0.55 + 0.018 * noise.noise((a * 3, l * 14, 1.0))


def mudge_torso(D, T):
    col, B = D["_col"], K.FB("jacket")
    pu = puffer("#6a4a8c", "mudge_jacket")
    pr = [(-1.12, 0.86, 0.74), (-0.9, 1.02, 0.90), (-0.45, 1.12, 0.99), (0.0, 1.08, 0.93), (0.40, 0.95, 0.78), (0.68, 0.74, 0.62), (0.86, 0.52, 0.47)]
    loft(B, [(0, 0, p[0]) for p in pr], [p[1] for p in pr], [p[2] for p in pr], pu, nu=72, sub=11, su=4, sv=1, shape=0.95, pleat=_puff(6))
    rib = knit("mudge_rib", "mudge_rib")
    loft(B, [(0, 0, -1.30), (0, 0, -1.22), (0, 0, -1.08)], [0.84, 0.90, 0.86], [0.72, 0.78, 0.74], rib, nu=64, wr=0.02)
    loft(B, [(0, 0, 0.80), (0, 0, 0.92), (0, 0, 1.02), (0, 0, 0.97)], [0.52, 0.58, 0.54, 0.44], [0.47, 0.53, 0.50, 0.40], rib, nu=48, wr=0.03)
    zp = clay("mudge_zip", "#e8b84a", 0.3, 0, 0.6, 0.3)
    n = 34
    f = lambda z: next(((p[2] + (q[2] - p[2]) * (z - p[0]) / (q[0] - p[0])) for p, q in zip(pr, pr[1:]) if p[0] <= z <= q[0]), 0.5)
    pts = [(0, f(-1.1 + 1.94 * i / n) * 1.0 + 0.035, -1.1 + 1.94 * i / n) for i in range(n + 1)]
    B.tube(pts, 0.028, zp, 8)
    B.tube([(0, f(0.70) + 0.05, 0.72), (0.02, f(0.6) + 0.08, 0.58)], [0.03, 0.045], zp, 8)
    loft(B, [(0, 0, -1.42), (0, 0, -1.3), (0, 0, -1.05)], [0.45, 0.78, 0.84], [0.40, 0.62, 0.70], coat_mat("mudge_trs", "#39424d"), nu=40, su=4, sv=1)
    _fb_objs(B, T, col)


def mudge_arm(D, up, lo, side, sh, el):
    B, C = K.FB("slv"), K.FB("slv2")
    pu = puffer("#6a4a8c", "mudge_slv%d" % side)
    sleeve(D, B, C, side, sh, el, pu, knit("mudge_cuff%d" % side, "mudge_rib"), r=(0.40, 0.36, 0.34, 0.24), pleat=_puff(3), wr=0.0)
    _fb_objs(B, up, D["_col"]); _fb_objs(C, lo, D["_col"])
    _obj("hand", sculpt("hand", hand(side, 1.30, 0.55, 3), 0.018, 6), glove_mat("mudge_glove%d" % side, "#2c2a30"), lo, D["_col"], (0, 0, -0.87))


def mudge_leg(D, g, side):
    B = K.FB("leg")
    loft(B, [(0, 0, 1.05), (0, 0, 0.6), (0, 0.02, 0.0), (0, 0, -0.45), (0, 0, -0.62)], [0.44, 0.42, 0.36, 0.30, 0.25], [0.44, 0.42, 0.37, 0.30, 0.25], coat_mat("mudge_trs%d" % side, "#39424d"), nu=32, su=2, sv=1, wr=0.13, seed=side * 2.0)
    boot(B, clay("mudge_boot%d" % side, "#6b4a2a", 0.5, 0, 0.4, bump=0.07, scale=14), clay("mudge_sole%d" % side, "#14100e", 0.8, 0), L=0.40, W=0.29, shaft=0.60, r=0.31)
    _fb_objs(B, g, D["_col"])


# ------------------------------------------------------------------ Waffles: small scruffy dog, one ear up, one ear down

def waffles(name, D):
    rng = random.Random(4)
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    root = _empty(name + "_root", col, None)
    size = _empty(name + "_size", col, root)
    size.scale = (D["size"],) * 3
    tan, cream = lin("#c07a3a"), lin("#efdcb8")
    skin = clay(name + "_dogskin", vcol=True, rough=0.9, sss=0.0, bump=0.0)
    fur = hair_mat(name + "_fur", "#b8722f", 0.75, "#dca45e")
    furc = hair_mat(name + "_furc", "#e8d2a8", 0.75, "#fff3da")
    J = {}
    clear = lambda p: 0.0 if D.get("_head") and p.y > 0.2 and math.hypot(abs(p.x) - 0.19, p.z - 0.345) < 0.135 else 1.0

    def piece(n, parent, loc, meshes, cream_at=lambda p: 0.0, fur_n=2500, L=0.085, vox=0.03, sm=6, comb=None, gravity=0.5):
        J[n] = _empty("%s_%s" % (name, n), col, parent, loc)
        me = sculpt(name + n, meshes, vox, sm, lambda p: tan.lerp(cream, cream_at(p)))
        o = _obj("%s_%s_mesh" % (name, n), me, skin, J[n], col)
        if fur_n:
            strands(n + "_f", me, fur, fur_n, L, 0.0052, J[n], col, rng, gravity, 0.45, lambda p: (1.0 - cream_at(p)) * clear(p), comb, clump=0.7)
            strands(n + "_c", me, furc, fur_n, L * 1.05, 0.0052, J[n], col, rng, gravity, 0.45, lambda p: cream_at(p) * clear(p), comb, clump=0.7)
        return J[n], me
    back = lambda p: (0, -0.9, -0.25)
    bd, _ = piece("body", size, (0, 0, 1.02), [ell((0, 0.28, 0.05), (0.42, 0.48, 0.44)), ell((0, -0.30, 0.0), (0.37, 0.50, 0.37)), cap([(0, 0.45, 0.2), (0, 0.68, 0.52)], [0.27, 0.24])],
                  lambda p: smooth(-0.02, -0.22, p.z - 0.35 * max(0, p.y - 0.3)), 8500, 0.12, comb=back)
    for n, x, y in (("legFL", -0.24, 0.48), ("legFR", 0.24, 0.48), ("legBL", -0.24, -0.52), ("legBR", 0.24, -0.52)):
        piece(n, bd, (x, y, -0.18), [cap([(0, 0, 0.05), (0, 0.0, -0.40), (0, 0.0, -0.68)], [0.16, 0.115, 0.11]), ell((0, 0.06, -0.755), (0.13, 0.17, 0.085))], lambda p: smooth(-0.42, -0.56, p.z), 1500, 0.07, 0.025, 4, comb=lambda p: (0, 0, -0.9))
    piece("tail", bd, (0, -0.74, 0.20), [cap([(0, 0, 0), (0, -0.20, 0.16), (0, -0.28, 0.40), (0, -0.16, 0.60), (0, 0.0, 0.62)], [0.09, 0.105, 0.115, 0.10, 0.05])], lambda p: smooth(0.45, 0.6, p.z), 2200, 0.15, 0.025, 4, comb=lambda p: (0, 0, 0.6), gravity=0.1)
    D["_head"] = True
    hd, hm = piece("head", bd, (0, 0.72, 0.62), [ell((0, 0.02, 0.24), (0.47, 0.42, 0.40)), ell((0, 0.40, 0.08), (0.24, 0.30, 0.17)), ell((0, 0.30, -0.02), (0.20, 0.24, 0.12)), ell((-0.2, 0.2, 0.05), (.2, .2, .18)), ell((0.2, 0.2, 0.05), (.2, .2, .18))],
                   lambda p: max(smooth(0.30, 0.44, p.y) * smooth(0.36, 0.2, p.z), smooth(0.10, 0.02, abs(p.x)) * smooth(0.15, 0.25, p.y) * 0.9, smooth(0.0, -0.06, p.z)), 7000, 0.10, comb=lambda p: (p.x * 1.4, -0.7, -0.1 if p.z < 0.4 else 0.35))
    D["_head"] = False
    for s, up_ in ((-1, 0), (1, 1)):                         # left ear flops, right ear stands
        if up_:
            m = [cap([(0, 0, 0), (s * 0.05, 0, 0.20), (s * 0.09, 0.03, 0.42), (s * 0.12, 0.10, 0.50)], [0.13, 0.13, 0.075, 0.03])]
        else:
            m = [cap([(0, 0, 0), (s * 0.13, 0.03, 0.08), (s * 0.24, 0.06, -0.06), (s * 0.27, 0.08, -0.26)], [0.11, 0.12, 0.13, 0.08])]
        e, _ = piece("ear%d" % s, hd, (s * 0.32, -0.02, 0.48), m, lambda p: 0.0, 1500, 0.075, 0.022, 4, comb=lambda p: (0, 0, -0.5))
        e.scale = (1, 0.55, 1)
    nose = clay(name + "_nose", "#17100e", 0.22, 0, 0.6, 0.8, bump=0.03, scale=40)
    _obj("nose", sculpt("nose", [ell((0, 0.715, 0.165), (0.095, 0.07, 0.07)), ell((-0.045, 0.72, 0.145), (0.045, 0.05, 0.045)), ell((0.045, 0.72, 0.145), (0.045, 0.05, 0.045))], 0.012, 3), nose, J["head"], col)
    em = eye_mat(name + "_eye", "#4a2912", 0.86)
    em.node_tree.nodes["pupil"].outputs[0].default_value = 0.62
    lid = clay(name + "_lid", "#8f5a2a", 0.7, 0)
    B = K.FB("dogface")
    for s in (-1, 1):
        o = _obj("eye", ell((0, 0, 0), 1.0, seg=32), em, J["head"], col, (s * 0.19, 0.385, 0.335))
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        o.scale, o.rotation_euler = (0.118,) * 3, (0, 0, math.radians(-s * 14))
        B.grid(lambda u, v, s=s: (s * 0.19 + 0.131 * math.cos(math.pi * u), 0.382 + 0.131 * math.sin(math.pi * u) * math.cos(1.0 + 1.1 * v), 0.335 + 0.131 * math.sin(math.pi * u) * math.sin(1.0 + 1.1 * v)), 16, 8, lid)
        B.tube([(s * 0.02, 0.70, 0.075), (s * 0.07, 0.655, 0.035), (s * 0.15, 0.55, 0.03), (s * 0.20, 0.45, 0.07)], [0.012, 0.014, 0.013, 0.006], nose, 6)
    tg = clay(name + "_tongue", "#e0767c", 0.35, 0.1, 0.5, 0.3)
    B.grid(lambda u, v: (0.075 * math.cos(6.2832 * u) * math.sin(math.pi * v), 0.60 + 0.030 * math.sin(6.2832 * u) * math.sin(math.pi * v) + 0.05 * v, -0.10 * v * 1.6 + 0.02), 16, 12, tg, flip=True)
    _fb_objs(B, J["head"], col)
    B = K.FB("dogscarf")
    kn = knit(name + "_scarf", "red")
    ring = [Vector((0.36 * math.cos(a), 0.62 + 0.30 * math.sin(a), 0.40 + 0.20 * math.sin(a) - 0.10)) for a in [math.radians(36 * i + 100) for i in range(12)]]
    loft(B, ring, [0.085] * 12, [0.11] * 12, kn, nu=16, sub=4, su=12, wr=0.08, up=(0, 0, 1))
    loft(B, [(0.22, 0.84, 0.32), (0.27, 0.90, 0.16), (0.28, 0.86, -0.06), (0.30, 0.84, -0.18)], [0.08, 0.115, 0.12, 0.125], [0.07, 0.04, 0.035, 0.03], kn, nu=16, su=12, wr=0.08)
    _fb_objs(B, bd, col)
    return dict(root=root, joints=J, parts=J, collection=col, height=D["size"], type="dog", root_part="body", data=D)


DESIGNS = {
    "otto": dict(size=0.90, skin="#a8683f", blush="#c4523a", iris="#6a3f1c", lip="#8a4634", brow="#2c1810", lid="#a56640",
                 eye_r=0.225, eye_x=0.295, eye_z=0.955, eye_in=0.36, brow_t=0.047, brow_w=0.23, brow_up=-0.05, mouth_z=0.40, mouth_s=0.92, cheek_z=0.62,
                 shoulder_x=0.68, shoulder_z=0.44, hip_x=0.40, arm_out=0.20, head=otto_head, hair=otto_hair, arm=otto_arm, leg=otto_leg, torso=otto_torso, rest="happy"),
    "twig": dict(size=1.20, skin="#dcaa86", blush="#d2604c", iris="#4f7f6a", lip="#b5705e", brow="#9a4f20", lid="#c08d6c", sss=0.12,
                 eye_r=0.150, eye_x=0.170, eye_z=0.945, eye_in=0.30, iris_r=0.50, brow_t=0.040, brow_w=0.165, brow_up=-0.005, mouth_z=0.315, mouth_s=0.62, face_scale=0.8, neck_z=1.18,
                 shoulder_x=0.50, shoulder_z=0.46, hip_x=0.22, arm_out=0.16, elbow_z=-0.20, head=twig_head, hair=twig_hair, arm=twig_arm, leg=twig_leg, torso=twig_torso, rest="sus"),
    "mudge": dict(size=0.98, skin="#d69a78", blush="#cf4a3c", iris="#5a3a22", lip="#a85c4c", brow="#2f2a2b", lid="#b97e60", sss=0.12,
                  eye_r=0.135, eye_x=0.225, eye_z=0.765, eye_in=0.30, iris_r=0.56, brow_t=0.066, brow_w=0.215, brow_up=-0.01, mouth_z=0.225, mouth_s=0.90, face_scale=0.9, neck_z=0.86,
                  shoulder_x=0.92, shoulder_z=0.30, hip_x=0.44, arm_out=0.24, head=mudge_head, hair=mudge_hair, arm=mudge_arm, leg=mudge_leg, torso=mudge_torso, rest="sus"),
    "waffles": dict(size=1.0, animal=waffles),
}
DESIGNS["otto_out"] = dict(DESIGNS["otto"], boots=True)
