"""filmkit: realistic set pieces for the "film" looks (path traced with Cycles, see blender_render.py engine="cycles").

Materials use assets/textures/film (made by tools/make_film_textures.py). Everything is built with FB (a mesh batch with
real UVs in studs, so wood grain follows every beam). Units: 1 stud, +z up, characters are ~5 studs tall, houses face +y.

    B = FB("houses"); m = mats()
    cottage(B, m, x, y, z, yaw, rng, lit=True); B.build()
    pine_meshes() + scatter(...)          instanced forest
    film_sky(scene, lk)                   moon, stars, thin clouds (look keys: moon, night_sky)
    height_fog(lk)                        analytic height + distance fog in every material (look key: fog)
"""
import math
import os
import random
import shutil

import bpy
from mathutils import Matrix, Vector, noise

import sets as S

ROOT = S.ROOT
TEX = os.path.join(ROOT, "assets", "textures", "film")


# ------------------------------------------------------------------ materials

def _img(name, raw=False):
    p = os.path.join(TEX, name)
    if not os.path.isfile(p):                       # not in git (21 MB): painted by code on first use, ~10 s
        import subprocess
        py = os.environ.get("TOWN_PY") or shutil.which("python3") or shutil.which("python")      # set by settings.blender_exe
        subprocess.run([py, os.path.join(ROOT, "bounce", "tools", "make_film_textures.py")], check=True)
    im = bpy.data.images.load(p, check_existing=True)
    if raw:
        im.colorspace_settings.name = "Non-Color"
    return im


def film_mat(name, tex, tile=6.0, tint="#ffffff", mix=0.0, bright=1.0, rough=0.85, bump=0.5, spec=0.3, uv=True,
             sat=1.0, wet=0.0, rot=0.0):
    """Principled material from a film texture. uv=True: mesh UVs in studs (FB); False: box projection on object
    coordinates. tint/mix: colour multiply and its amount. wet: darker + glossier in the low parts."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile,) * 3
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot))
    L(tc.outputs["UV" if uv else "Object"], mp.inputs["Vector"])

    def tx(f, raw):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = _img(f, raw)
        if not uv:
            n.projection = "BOX"
            n.projection_blend = 0.3
        L(mp.outputs[0], n.inputs["Vector"])
        return n.outputs["Color"]

    col, hgt = tx(tex + "_col.jpg", False), tx(tex + "_hgt.png", True)
    if mix or bright != 1.0 or sat != 1.0:
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        hs.inputs["Saturation"].default_value = sat
        hs.inputs["Value"].default_value = bright
        L(col, hs.inputs["Color"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
        mx.inputs[0].default_value = mix
        L(hs.outputs[0], mx.inputs[6])
        mx.inputs[7].default_value = S.hexcol(tint)
        col = mx.outputs[2]
    L(col, b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = min(1.0, bump)
    bp.inputs["Distance"].default_value = 0.035 * tile * max(1.0, bump)
    L(hgt, bp.inputs["Height"])
    L(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = spec
    if wet:
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs[1].default_value, mr.inputs[2].default_value = 0.15, 0.7
        mr.inputs[3].default_value, mr.inputs[4].default_value = rough * (1 - wet), rough
        L(hgt, mr.inputs[0])
        L(mr.outputs[0], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = rough
    return m


def flat(name, color, rough=0.6, spec=0.3, metal=0.0, emit=0.0):
    m = S.mat(name, color, rough, emit, spec)
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metal
    return m


def glow(name, color, strength):
    """Pure light (window panes, flames). Gets fog like everything else."""
    m = S.emit_mat(name, color, strength)
    del m["no_haze"]
    return m


def window_mat(name="fk_window", strength=3.2):
    """Warm lit window: brighter in the middle, uneven like old glass and curtains."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    L = nt.links.new
    tc, nz = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.55
    L(tc.outputs["Object"], nz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.3, S.hexcol("#c2571a")
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = 0.68, S.hexcol("#ffc36a")
    L(nz.outputs["Fac"], r.inputs[0])
    em, out = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
    em.inputs["Strength"].default_value = strength
    L(r.outputs[0], em.inputs["Color"])
    L(em.outputs[0], out.inputs["Surface"])
    return m


_M = {}


def mats():
    """The shared material set (built once per scene)."""
    if _M:
        return _M
    _M.update(
        plaster=film_mat("fk_plaster", "plaster", 9.0, bump=0.35, rough=0.92),
        plaster2=film_mat("fk_plaster2", "plaster", 9.0, "#c9b8a8", 0.8, bump=0.35, rough=0.92),
        plaster3=film_mat("fk_plaster3", "plaster", 9.0, "#b7b9ae", 0.8, bump=0.35, rough=0.92),
        stone=film_mat("fk_stone", "stonewall", 6.5, bump=1.0, rough=0.88),
        rock=film_mat("fk_rock", "rock", 9.0, bump=1.0, rough=0.9, uv=False),
        beam=film_mat("fk_beam", "planks", 5.0, "#4a3a2e", 0.85, 0.8, bump=0.7, rough=0.8),
        planks=film_mat("fk_planks", "planks", 5.0, bump=0.8, rough=0.75),
        greywood=film_mat("fk_greywood", "planks", 5.0, "#b9b4ac", 0.7, 1.15, bump=0.9, rough=0.85, sat=0.45),
        door=film_mat("fk_door", "planks", 4.2, "#7c4a34", 0.8, 1.0, bump=0.8, rough=0.7),
        shutter=film_mat("fk_shutter", "planks", 3.6, "#3f5a4c", 0.9, 1.3, bump=0.6, rough=0.75, sat=0.4),
        shutter2=film_mat("fk_shutter2", "planks", 3.6, "#6e3a34", 0.9, 1.3, bump=0.6, rough=0.75, sat=0.4),
        shingles=film_mat("fk_shingles", "shingles", 8.0, bump=1.0, rough=0.8, wet=0.25),
        shingles2=film_mat("fk_shingles2", "shingles", 8.0, "#b98a70", 0.8, 1.05, bump=1.0, rough=0.82, wet=0.25),
        cobble=film_mat("fk_cobble", "cobble", 9.0, bump=1.0, rough=0.8, wet=0.45, uv=False),
        ground=film_mat("fk_ground", "ground", 15.0, bump=0.9, rough=0.95, uv=False),
        bark=film_mat("fk_bark", "bark", 5.0, bump=1.0, rough=0.9),
        iron=flat("fk_iron", "#1c1b1c", 0.45, 0.5, 0.7),
        brass=flat("fk_brass", "#7a5a2a", 0.35, 0.5, 0.9),
        dark=flat("fk_dark", "#0b0a0c", 0.25, 0.6),
        window=window_mat(),
        flame=glow("fk_flame", "#ffab4a", 38.0),
        flame_far=glow("fk_flame_far", "#ffa040", 16.0),
    )
    return _M


# ------------------------------------------------------------------ mesh batch

def _R(rot):
    return Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ \
        Matrix.Rotation(math.radians(rot[0]), 4, "X")


class FB:
    """Mesh batch: one mesh per material, UVs in studs (v along the grain). push()/pop() a transform to build things
    in their own space."""

    def __init__(self, name, seed=1):
        self.name, self.parts, self.stack = name, {}, [Matrix()]
        self.rng = random.Random(seed)
        self.smooth = set()

    def push(self, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
        self.stack.append(self.stack[-1] @ Matrix.Translation(loc) @ _R(rot) @ Matrix.Scale(scale, 4))

    def pop(self):
        self.stack.pop()

    def add(self, verts, faces, uvs, mat, smooth=False):
        """uvs: one (u, v) list per face."""
        key = (mat, smooth)
        vs, fs, us = self.parts.setdefault(key, ([], [], []))
        o, M = len(vs), self.stack[-1]
        vs.extend((M @ Vector(v))[:] for v in verts)
        fs.extend(tuple(o + i for i in f) for f in faces)
        us.extend(uvs)

    def box(self, c, size, mat, rot=(0, 0, 0), ch=0.07, jit=0.0, grain="long", loc_first=True):
        """Chamfered box centred on c. grain="long": texture runs along the longest side (beams, boards),
        "z": upright (walls)."""
        h = [s / 2 for s in size]
        ch = min(ch, min(h) * 0.45)
        M = Matrix.Translation(c) @ _R(rot)
        rnd = self.rng
        verts, idx = [], {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    j = [rnd.uniform(-jit, jit) for _ in range(3)] if jit else (0, 0, 0)
                    base = (sx * h[0] + j[0], sy * h[1] + j[1], sz * h[2] + j[2])
                    for a in range(3):                      # the corner's vertex on the face with normal axis a
                        p = [base[q] - (0 if q == a else (sx, sy, sz)[q] * ch) for q in range(3)]
                        idx[(sx, sy, sz, a)] = len(verts)
                        verts.append(p)
        la = max(range(3), key=lambda a: size[a]) if grain == "long" else 2
        ou, ov = rnd.uniform(0, 9), rnd.uniform(0, 9)
        faces, uvs = [], []

        def uv(p, a):
            o = [q for q in range(3) if q != a]
            va = la if la in o else (2 if 2 in o else o[1])
            ua = o[0] if o[1] == va else o[1]
            return (p[ua] + ou, p[va] + ov)

        for a in range(3):
            b, c2 = [q for q in range(3) if q != a]
            for s in (-1, 1):
                q = []
                for (i, k) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    sg = [0, 0, 0]
                    sg[a], sg[b], sg[c2] = s, i, k
                    q.append(idx[tuple(sg) + (a,)])
                flip = (s < 0) != (a == 1)
                q = q[::-1] if flip else q
                faces.append(tuple(q))
                uvs.append([uv(verts[i], a) for i in q])
        for a in range(3):                                   # chamfers along axis a
            b, c2 = [q for q in range(3) if q != a]
            for i in (-1, 1):
                for k in (-1, 1):
                    def g(e, n):
                        sg = [0, 0, 0]
                        sg[a], sg[b], sg[c2] = e, i, k
                        return idx[tuple(sg) + (n,)]
                    q = [g(-1, b), g(1, b), g(1, c2), g(-1, c2)]
                    if (i * k < 0) != (a == 1):
                        q = q[::-1]
                    faces.append(tuple(q))
                    uvs.append([uv(verts[t], b) for t in q])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    q = [idx[(sx, sy, sz, a)] for a in range(3)]
                    if sx * sy * sz < 0:
                        q = q[::-1]
                    faces.append(tuple(q))
                    uvs.append([uv(verts[t], 0) for t in q])
        self.add([(M @ Vector(v))[:] for v in verts], faces, uvs, mat)

    def tube(self, pts, radii, mat, sides=8, cap=True, uscale=1.0, smooth=True, phase=0.0):
        """Swept tube through pts (parallel-transport frames), v along the length."""
        pts = [Vector(p) for p in pts]
        n = len(pts)
        t0 = (pts[1] - pts[0]).normalized()
        ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
        u = t0.cross(ref).normalized()
        verts, L, ln = [], [0.0], 0.0
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            u = (u - t * u.dot(t)).normalized()
            w = t.cross(u)
            if i:
                ln += (p - pts[i - 1]).length
                L.append(ln)
            r = radii[i] if hasattr(radii, "__len__") else radii
            for k in range(sides):
                a = 2 * math.pi * k / sides + phase
                verts.append(p + (u * math.cos(a) + w * math.sin(a)) * r)
        rm = max(radii) if hasattr(radii, "__len__") else radii
        circ, ou = 2 * math.pi * rm * uscale, self.rng.uniform(0, 9)
        faces, uvs = [], []
        for i in range(n - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                faces.append((i * sides + k, i * sides + k2, (i + 1) * sides + k2, (i + 1) * sides + k))
                ua, ub = ou + circ * k / sides, ou + circ * (k + 1) / sides
                uvs.append([(ua, L[i]), (ub, L[i]), (ub, L[i + 1]), (ua, L[i + 1])])
        if cap:
            for ring, rev in ((0, True), ((n - 1) * sides, False)):
                f = [ring + k for k in range(sides)]
                faces.append(tuple(f[::-1] if rev else f))
                uvs.append([(math.cos(6.283 * k / sides) * rm, math.sin(6.283 * k / sides) * rm) for k in range(sides)])
        self.add([v[:] for v in verts], faces, uvs, mat, smooth)

    def grid(self, fn, nu, nv, mat, uvfn=None, smooth=True, flip=False):
        """Surface fn(u, v) -> point for u, v in 0..1."""
        verts = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        faces, uvs = [], []
        for j in range(nv):
            for i in range(nu):
                a = j * (nu + 1) + i
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                f = [a, a + 1, a + nu + 2, a + nu + 1]
                if flip:
                    q, f = q[::-1], f[::-1]
                faces.append(tuple(f))
                uvs.append([(uvfn(x / nu, y / nv) if uvfn else (x / nu, y / nv)) for x, y in q])
        self.add(verts, faces, uvs, mat, smooth)

    def build(self, parent=None):
        obs = []
        for (mat, sm), (vs, fs, us) in self.parts.items():
            me = bpy.data.meshes.new(self.name)
            me.from_pydata(vs, [], fs)
            lay = me.uv_layers.new(name="UV")
            lay.data.foreach_set("uv", [c for f in us for p in f for c in p])
            if sm:
                me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.materials.append(mat)
            me.update()
            ob = S._link(bpy.data.objects.new(self.name, me))
            if parent is not None:
                ob.parent = parent
            if mat.name.startswith("fk_flame"):          # the lamp sits inside the flame: it must not block it
                ob.visible_shadow = ob.visible_diffuse = False
            obs.append(ob)
        return obs


# ------------------------------------------------------------------ lantern

def lantern(B, m, c, s=1.0, lit=True, far=False):
    """Iron and glass lantern, handle on top, hanging point = c (top ring), 1.5 studs tall at s=1."""
    B.push(c, scale=s)
    ir = m["iron"]
    B.tube([(0.16 * math.cos(a), 0, -0.12 + 0.14 * math.sin(a)) for a in [i * math.pi / 6 for i in range(13)]], 0.03, ir, 5)
    B.tube([(0, 0, -0.24), (0, 0, -0.34), (0, 0, -0.5), (0, 0, -0.54)], [0.07, 0.12, 0.44, 0.46], ir, 6, smooth=False)
    B.tube([(0, 0, -1.42), (0, 0, -1.36), (0, 0, -1.28)], [0.44, 0.46, 0.38], ir, 6, smooth=False)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        B.box((0.36 * math.cos(a), 0.36 * math.sin(a), -0.92), (0.05, 0.05, 0.78), ir, (0, 0, math.degrees(a)), 0.01)
    B.tube([(0, 0, -1.28), (0, 0, -1.02)], 0.12, m["plaster"], 8)
    if lit:
        fl = m["flame_far"] if far else m["flame"]
        k = 1.9 if far else 1.0
        B.tube([(0, 0, -1.03), (0, 0, -0.98), (0.01, 0, -0.9), (0.0, 0, -0.78), (0.015, 0, -0.62)],
               [0.03 * k, 0.09 * k, 0.11 * k, 0.07 * k, 0.005], fl, 8)
    B.pop()


def lamp(loc, energy=160.0, color="#ff9a45", radius=0.18, parent=None):
    ob = S.point(loc, color, energy, radius)
    if parent is not None:
        ob.parent = parent
    return ob


# ------------------------------------------------------------------ cottage

def _window(B, m, c, w, h, lit, shutters=None, yaw=0.0):
    """Window in a wall facing local +y, centre c (on the wall face)."""
    B.push(c, (0, 0, yaw))
    B.box((0, -0.02, 0), (w, 0.1, h), m["window"] if lit else m["dark"], ch=0.0)
    f = m["beam"]
    for sx in (-1, 1):
        B.box((sx * (w / 2 + 0.1), 0.12, 0), (0.26, 0.4, h + 0.4), f, jit=0.015)
    B.box((0, 0.12, h / 2 + 0.12), (w + 0.6, 0.44, 0.28), f, jit=0.015)
    B.box((0, 0.2, -h / 2 - 0.12), (w + 0.8, 0.6, 0.26), f, jit=0.015)
    B.box((0, 0.06, 0), (0.1, 0.12, h), f, ch=0.02)
    for q in (-1, 1):
        B.box((0, 0.06, q * h / 6), (w, 0.12, 0.08), f, ch=0.02)
    if shutters is not None:
        for sx in (-1, 1):
            for j in range(3):
                B.box((sx * (w / 2 + 0.38 + 0.36 * j), 0.18, 0), (0.33, 0.1, h + 0.1), shutters, ch=0.02, jit=0.01)
            for z in (-h * 0.32, h * 0.32):
                B.box((sx * (w / 2 + 0.74), 0.26, z), (1.02, 0.08, 0.16), shutters, ch=0.02)
    B.pop()


def cottage(B, m, x, y, z=0.0, yaw=0.0, rng=None, w=15.0, d=12.0, h=9.0, lit=True, lantern_on=True, light=False,
            detail=True, door_open=0.0, chimney=True, roof=None, wall=None, skip_front=None):
    """A crooked stone, plaster and timber cottage, door + lantern on its +y side. light=True adds a real lamp at the
    lantern (keep these for houses near the camera). Returns the lantern position (world)."""
    rng = rng or random.Random(int(x * 7 + y * 13))
    wall = wall or m[rng.choice(["plaster", "plaster2", "plaster3"])]
    roof = roof or m[rng.choice(["shingles", "shingles", "shingles2"])]
    sh = m[rng.choice(["shutter", "shutter2"])]
    bm = m["beam"]
    B.push((x, y, z), (0, 0, yaw))
    st = h * 0.36
    B.box((0, 0, st / 2 - 2.5), (w + 0.5, d + 0.5, st + 5.0), m["stone"], grain="z", ch=0.12)
    B.box((0, 0, (st + h) / 2), (w, d, h - st), wall, grain="z", ch=0.05)
    rise = d * 0.62
    for sx in (-1, 1):                                                   # gables
        X = sx * w / 2
        tri = [(X, -d / 2, h), (X, d / 2, h), (X, 0, h + rise)]
        B.add(tri, [(0, 1, 2) if sx > 0 else (2, 1, 0)], [[(p[1], p[2]) for p in (tri if sx > 0 else tri[::-1])]], wall)
        for sy in (-1, 1):
            L = math.hypot(d / 2, rise)
            B.box((X + sx * 0.1, sy * d / 4, h + rise / 2), (0.3, L, 0.42), bm,
                  (-sy * math.degrees(math.atan2(rise, d / 2)), 0, 0), jit=0.03)
        B.box((X + sx * 0.1, 0, h + rise * 0.42), (0.3, d * 0.56, 0.4), bm, jit=0.03)
        B.box((X + sx * 0.1, 0, h + rise * 0.7), (0.28, 0.4, rise * 0.55), bm, jit=0.03)
        if detail:
            _window(B, m, (X + sx * 0.06, 0, h + rise * 0.2), 1.5, 1.9, lit and rng.random() < 0.7, None, -90 * sx)
    for sx in (-1, 1):                                                   # timber frame
        for sy in (-1, 1):
            B.box((sx * (w / 2 - 0.1), sy * (d / 2 - 0.1), (st + h) / 2), (0.62, 0.62, h - st), bm, jit=0.04)
    for sy in (-1, 1):
        for zz in (st + 0.1, h - 0.15):
            B.box((0, sy * (d / 2 + 0.02), zz), (w + 0.3, 0.42, 0.46), bm, jit=0.03)
        if detail:
            for sx in (-1, 1):
                B.box((sx * w * 0.42, sy * (d / 2 + 0.02), (st + h) / 2), (0.3, 0.3, (h - st) * 1.08), bm, (0, sx * 24, 0), jit=0.02)
    for sx in (-1, 1):
        for zz in (st + 0.1, h - 0.15):
            B.box((sx * (w / 2 + 0.02), 0, zz), (0.42, d + 0.3, 0.46), bm, jit=0.03)
        if detail:
            B.box((sx * (w / 2 + 0.02), 0, (st + h) / 2), (0.3, 0.4, h - st), bm, jit=0.02)
    ov, ex = 1.3, 1.4                                                    # roof: two sagging slabs
    sl = math.hypot(d / 2, rise)
    seed = rng.uniform(0, 99)

    def slab(sy, top):
        def f(u, v):                                                     # u along the ridge, v ridge -> eave
            X = (u - 0.5) * (w + 2 * ex)
            sag = -0.55 * math.sin(math.pi * u) * (1 - 0.4 * v)
            k = v * (1 + ov / sl)
            n = 0.16 * noise.noise((X * 0.35 + seed, v * 3 * sy, seed))
            off = 0.42 if top else 0.0
            ny, nz = rise / sl, (d / 2) / sl
            return (X, sy * (k * d / 2 + off * ny), h + rise * (1 - k) + sag + n + off * nz + 0.12)
        return f
    for sy in (-1, 1):
        L = sl + ov
        B.grid(slab(sy, True), 14, 8, roof, lambda u, v: (u * (w + 2 * ex) + seed, -v * L), flip=sy > 0, smooth=False)
        B.grid(slab(sy, False), 14, 2, bm, lambda u, v: (v * L, u * w), flip=sy < 0, smooth=False)
        a, b = slab(sy, True), slab(sy, False)
        B.grid(lambda u, v: tuple(Vector(b(u, 1)).lerp(Vector(a(u, 1)), v)), 14, 1, bm, lambda u, v: (v * .4, u * w), flip=sy > 0, smooth=False)
        for ue in (0, 1):
            B.grid(lambda u, v: tuple(Vector(b(ue, u)).lerp(Vector(a(ue, u)), v)), 8, 1, bm, lambda u, v: (v * .4, u * L),
                   flip=(ue == 1) == (sy > 0), smooth=False)
    if XMAS.get("on"):
        _xmas_cottage(B, m, slab, w, d, h, rise, sl, ov, rng, lit, x, y)
    r0 = slab(1, True)
    B.tube([(r0(u / 10, 0)[0], 0, r0(u / 10, 0)[2] + 0.02) for u in range(11)], 0.3, roof, 6, smooth=False)
    if chimney:
        cx, cy = -w * 0.27, -d * 0.12
        B.box((cx, cy, h + rise * 0.75), (2.1, 2.1, rise * 1.3), m["stone"], grain="z", ch=0.12, jit=0.05)
        B.box((cx, cy, h + rise * 1.42), (2.6, 2.6, 0.45), m["stone"], grain="z", ch=0.1, jit=0.05)
        for q in (-0.5, 0.5):
            B.tube([(cx + q, cy, h + rise * 1.42), (cx + q, cy, h + rise * 1.42 + 1.1)], [0.36, 0.3], m["bark"], 8)
    fy = d / 2                                                           # front: door, windows, lantern
    dx = w * 0.06
    if skip_front is None:
        B.box((dx, fy + 0.22, 3.1), (4.0, 0.34, 6.6), bm, ch=0.08, jit=0.04)
        B.push((dx - 1.55, fy + 0.3, 0), (0, 0, door_open))
        if door_open:
            B.push((1.55, -0.02, 0), (0, 0, -door_open)); B.box((0, 0.02, 2.95), (3.1, 0.3, 5.9), m["dark"], ch=0.0); B.pop()
        for j in range(5):
            B.box((0.31 + 0.62 * j, 0.14, 2.95), (0.6, 0.2, 5.8 + rng.uniform(-0.05, 0.05)), m["door"], ch=0.03, jit=0.01)
        for zz in (1.2, 4.7):
            B.box((1.35, 0.28, zz), (2.6, 0.07, 0.26), m["iron"], ch=0.02)
        B.tube([(2.7 + 0.16 * math.cos(a), 0.34, 2.9 + 0.2 * math.sin(a)) for a in [i * math.pi / 5 for i in range(11)]], 0.045, m["iron"], 5)
        B.pop()
        B.box((dx, fy + 1.2, 0.1), (4.8, 2.2, 0.5), m["stone"], grain="z", ch=0.12, jit=0.06)
        for q in (-1, 1):
            _window(B, m, (dx + q * w * 0.325, fy + 0.3, st + 2.0), 2.3, 2.7, lit, sh if detail else None)
    lx, lz = dx + 2.75, 6.6
    B.box((lx, fy + 0.75, lz), (0.16, 1.4, 0.16), m["iron"], ch=0.03)
    B.box((lx, fy + 0.5, lz - 0.35), (0.1, 0.9, 0.1), m["iron"], (38, 0, 0), ch=0.02)
    lantern(B, m, (lx, fy + 1.3, lz - 0.04), 1.15, lantern_on, far=not light)
    wp = B.stack[-1] @ Vector((lx, fy + 1.3, lz - 1.05))
    B.pop()
    if light and lantern_on:
        lamp(wp, 190.0)
    return wp


# ------------------------------------------------------------------ winter: snow on everything, Christmas lights

XMAS = {}                 # {"on": True}: cottages get a thick snow roof, icicles, a wreath and coloured lights
BULBS = ("#ff3b2f", "#ffb02e", "#2fd45a", "#3f8bff", "#ff5fb0")


def snow_mat(name="fk_snow", bump=0.5, tint="#e9f0fb"):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L, N = nt.links.new, nt.nodes.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = S.hexcol(tint)
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Specular IOR Level"].default_value = 0.35
    tc = N("ShaderNodeTexCoord")
    n1, n2, ad, bp = N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeMath"), N("ShaderNodeBump")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value = 0.9, 6.0
    n2.inputs["Scale"].default_value = 26.0
    ad.operation = "MULTIPLY_ADD"
    L(tc.outputs["Object"], n1.inputs["Vector"]); L(tc.outputs["Object"], n2.inputs["Vector"])
    L(n2.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 0.10
    L(n1.outputs["Fac"], ad.inputs[2])
    L(ad.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = bump, 0.35
    L(bp.outputs[0], b.inputs["Normal"])
    m["snowed"] = True
    return m


def snow_cover(amount=0.55, skip=()):
    """Settled snow on every upward-facing surface that exists now (call it before the characters are made)."""
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.get("snowed") or m.get("no_fog") or m.get("fogged") or m.name.startswith(skip or "~"):
            continue
        nt = m.node_tree
        outs = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
        b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None or not outs or not outs[0].inputs["Surface"].is_linked:
            continue
        N, L = nt.nodes.new, nt.links.new
        ge, sp, nz, ad, mr = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexNoise"), N("ShaderNodeMath"), N("ShaderNodeMapRange")
        L(ge.outputs["Normal"], sp.inputs[0])
        L(ge.outputs["Position"], nz.inputs["Vector"])
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 5.0
        ad.operation = "MULTIPLY_ADD"
        L(nz.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 0.55
        L(sp.outputs["Z"], ad.inputs[2])
        L(ad.outputs[0], mr.inputs[0])
        e = 1.28 - amount
        mr.inputs[1].default_value, mr.inputs[2].default_value = e - 0.07, e + 0.07
        sn, mx = N("ShaderNodeBsdfDiffuse"), N("ShaderNodeMixShader")
        sn.inputs["Color"].default_value = S.hexcol("#e4ecf8")
        o = outs[0]
        L(mr.outputs[0], mx.inputs[0])
        L(o.inputs["Surface"].links[0].from_socket, mx.inputs[1])
        L(sn.outputs[0], mx.inputs[2])
        L(mx.outputs[0], o.inputs["Surface"])
        m["snowed"] = True


def bulbs_along(B, m, pts, step=0.95, r=0.13, start=0, wire=True):
    """Christmas lights hanging on a wire through pts (coloured bulbs, real light comes from their glow)."""
    P = [Vector(p) for p in pts]
    if wire:
        B.tube(P, 0.03, m["iron"], 5)
    d, k = 0.0, start
    for a, b in zip(P, P[1:]):
        L = (b - a).length
        while d <= L:
            p = a.lerp(b, d / L)
            c = m["bulb%d" % (k % len(BULBS))]
            B.tube([p, p - Vector((0, 0, r * 0.7))], r * 0.42, m["iron"], 6)
            B.tube([p - Vector((0, 0, r * q)) for q in (0.7, 1.1, 1.8, 2.5, 2.9)], [r * 0.5, r * 0.95, r * 1.0, r * 0.55, r * 0.08], c, 8)
            d += step
            k += 1
        d -= L
    return k


def wreath(B, m, c, R=0.62, seed=1):
    """Pine wreath with red berries and a bow, facing +y."""
    r = random.Random(seed)
    c = Vector(c)
    g = [m["fir"], m["fir2"]]
    for i in range(150):
        a = r.uniform(0, 6.2832)
        p = c + Vector((R * math.cos(a), r.uniform(0, 0.16), R * math.sin(a)))
        d = Vector((math.cos(a + r.uniform(-1, 1) + 1.2), r.uniform(0.1, 0.9), math.sin(a + r.uniform(-1, 1) + 1.2))).normalized()
        B.tube([p, p + d * r.uniform(0.16, 0.30)], [0.035, 0.006], r.choice(g), 4)
    for i in range(12):
        a = i * 0.5236 + r.uniform(-.1, .1)
        q = c + Vector((R * math.cos(a), 0.2, R * math.sin(a)))
        B.tube([q - Vector((0, .05, 0)), q - Vector((0, .03, 0)), q + Vector((0, .03, 0)), q + Vector((0, .05, 0))], [0.02, 0.055, 0.055, 0.02], m["berry"], 8)
    bow(B, m["ribbon"], c + Vector((0, 0.24, -R)), 0.42)


def bow(B, mat, c, s=1.0, yaw=0.0):
    """Ribbon bow, facing +y."""
    B.push(c, (0, 0, yaw), s)
    for q in (-1, 1):
        def loop(u, v, q=q):
            a = 2 * math.pi * u
            x, z = 0.42 + 0.42 * math.cos(a), 0.26 * math.sin(a) * (0.35 + 0.65 * (0.5 + 0.5 * math.cos(a)))
            return (q * x, 0.16 * (2 * v - 1) * (0.5 + 0.8 * x), z + 0.14 * x)
        B.grid(loop, 28, 3, mat)
        B.grid(lambda u, v, q=q: (q * (0.06 + 0.42 * u) + 0.15 * (2 * v - 1), 0.06 + 0.05 * math.sin(u * 5), -0.1 - 0.85 * u + (0.12 * abs(2 * v - 1) if u == 1 else 0)), 10, 4, mat)
    B.tube([(0, -0.14, 0.02), (0, -0.09, 0.02), (0, 0.13, 0.02), (0, 0.18, 0.02)], [0.08, 0.15, 0.15, 0.06], mat, 12)
    B.pop()


def _xmas_cottage(B, m, slab, w, d, h, rise, sl, ov, rng, lit, x, y):
    sn = m["snow"]
    seed = rng.uniform(0, 99)
    thick = rng.uniform(0.55, 0.85)

    def top(sy):
        f = slab(sy, True)

        def g(u, v):                                                     # thick, soft layer that curls over the eave
            uu = -0.012 + 1.024 * u
            k = min(v / 0.86, 1.0)
            p = Vector(f(uu, 0.02 + 0.99 * k))
            n = Vector((0, sy * rise / sl, (d / 2) / sl))
            e = min(1.0, min(u, 1 - u) * 14, (1 - k) * 9 + 0.35)
            t = thick * (0.55 + 0.45 * math.sin(math.pi * min(1.0, e) / 2)) * (1 + 0.38 * noise.noise((uu * w * 0.35, k * 3.2 + seed, sy * 3.0)))
            t *= 1.0 if 0.0 < u < 1.0 else 0.05
            if v > 0.86:                                                 # the drooping lip
                q = (v - 0.86) / 0.14
                dr = (0.55 + 0.35 * noise.noise((uu * 9 + seed, 1.0, sy))) * q
                return tuple(p + n * t * (1 - q) + Vector((0, sy * 0.30 * math.sin(math.pi * min(q, 1) * 0.8), -dr)))
            return tuple(p + n * t)
        return g
    for sy in (-1, 1):
        B.grid(top(sy), 36, 26, sn, flip=sy > 0)
    f = slab(1, True)
    for i in range(rng.randint(9, 15)):                                  # icicles
        u = rng.uniform(0.03, 0.97)
        p = Vector(f(u, 1.0)) + Vector((0, 0.06, -0.30))
        L = rng.uniform(0.3, 1.25)
        B.tube([p, p + Vector((0, 0, -L * 0.4)), p + Vector((0, 0, -L))], [0.085, 0.05, 0.006], m["ice"], 6)
    if lit and m.get("bulb0"):
        pts = []
        for i in range(29):
            u = i / 28
            p = Vector(f(u, 1.0))
            pts.append(p + Vector((0, 0.36, -0.50 - 0.30 * abs(math.sin(u * math.pi * 6)))))
        bulbs_along(B, m, pts, 0.95, 0.135, rng.randint(0, 4))
        if y > -40:
            wreath(B, m, (w * 0.06, d / 2 + 0.68, 4.3), 0.62, int(seed))


def winter_mats():
    m = mats()
    if "snow" not in m:
        m["snow"] = snow_mat()
        ice = flat("fk_ice", "#cfe4f7", 0.08, 0.8)
        ice.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.55
        ice["snowed"] = True
        m.update(ice=ice, fir=flat("fk_fir", "#1d4a2c", 0.7), fir2=flat("fk_fir2", "#2c6038", 0.7), berry=flat("fk_berry", "#b3131b", 0.25, 0.6),
                 ribbon=flat("fk_ribbon", "#b5161f", 0.45, 0.5))
        for k in ("fir", "fir2", "berry", "ribbon"):
            m[k]["snowed"] = True                                        # wreaths hang under the eaves: no snow on them
        for i, c in enumerate(BULBS):
            m["bulb%d" % i] = glow("fk_flamebulb%d" % i, c, 9.0)
    return m


_g = 0.5257, 0.8507
ICO_V = [(-_g[0], _g[1], 0), (_g[0], _g[1], 0), (-_g[0], -_g[1], 0), (_g[0], -_g[1], 0), (0, -_g[0], _g[1]), (0, _g[0], _g[1]),
         (0, -_g[0], -_g[1]), (0, _g[0], -_g[1]), (_g[1], 0, -_g[0]), (_g[1], 0, _g[0]), (-_g[1], 0, -_g[0]), (-_g[1], 0, _g[0])]
ICO_F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]


def snowfall(n=2100, box=(70, 60, 34), centre=(0, -25, 0), speed=2.6, seed=3, size=(0.022, 0.05)):
    """Falling snow: a tall block of flakes that slides down and repeats."""
    r = random.Random(seed)
    m = glow("fk_flamesnow", "#dfe9fa", 0.9)
    m["no_fog"] = True
    X, Y, Z = box
    fps = bpy.context.scene.render.fps
    for layer in range(3):
        vs, fs = [], []
        for i in range(n // 3):
            c = Vector((r.uniform(-X / 2, X / 2), r.uniform(-Y / 2, Y / 2), r.uniform(0, Z)))
            q = r.uniform(*size)
            for k in (0, 1):
                o = len(vs)
                cc = c + Vector((0, 0, Z * k))
                vs += [cc + Vector(d) * q for d in ICO_V]
                fs += [tuple(o + j for j in t) for t in ICO_F]
        me = bpy.data.meshes.new("snowfall")
        me.from_pydata([v[:] for v in vs], [], fs)
        me.materials.append(m)
        ob = S._link(bpy.data.objects.new("snowfall", me))
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        v = speed * (0.75 + 0.3 * layer)
        for f in range(1, 260, 2):
            t = (f - 1) / fps
            ob.location = (centre[0] + 0.7 * math.sin(t * 0.7 + layer * 2), centre[1] + 0.4 * math.sin(t * 0.9 + layer), centre[2] - (t * v + layer * 5) % Z)
            ob.keyframe_insert("location", frame=f)


# ------------------------------------------------------------------ nature

def pine_mat():
    m = bpy.data.materials.new("fk_needles")
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    oi, tc, nz = nt.nodes.new("ShaderNodeObjectInfo"), nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.9
    L(tc.outputs["Object"], nz.inputs["Vector"])
    ad = nt.nodes.new("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    L(oi.outputs["Random"], ad.inputs[0])
    ad.inputs[1].default_value = 0.45
    L(nz.outputs["Fac"], ad.inputs[2])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.35, S.hexcol("#0f1c17")
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = 1.0, S.hexcol("#38553c")
    L(ad.outputs[0], r.inputs[0])
    L(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    b.inputs["Specular IOR Level"].default_value = 0.25
    return m


def pine_mesh(seed, H=42.0, R=8.5, mat=None, bark=None):
    """A real-looking spruce: drooping, serrated branches in whorls round a trunk. Returns [meshes]."""
    rng = random.Random(seed)
    B = FB("pine%d" % seed, seed)
    lean = rng.uniform(-0.02, 0.02)
    B.tube([(lean * H * t * t, 0, H * t - 1.5) for t in (0, 0.2, 0.5, 0.8, 1)], [H * 0.018, H * 0.014, H * 0.009, H * 0.004, 0.03], bark, 7)
    z = H * rng.uniform(0.10, 0.16)
    a0 = 0.0
    while z < H * 0.985:
        t = z / H
        rr = R * ((1 - t) ** 0.82) * (0.45 + 0.55 * min(1, t / 0.18)) + 0.25
        n = 9 if t < 0.75 else 7
        a0 += rng.uniform(0.3, 0.9)
        for k in range(n):
            a = a0 + 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
            ln = rr * rng.uniform(0.72, 1.14)
            dr = rng.uniform(0.18, 0.42)
            ca, sa = math.cos(a), math.sin(a)
            seg = max(4, int(5 + ln * 0.5))
            wd = ln * rng.uniform(0.15, 0.22) + 0.12
            vs, fs = [], []
            tz = z + rng.uniform(-0.3, 0.3)
            for i in range(seg + 1):
                s = i / seg
                x = ln * s
                zz = tz - dr * ln * s ** 1.25 + 0.16 * ln * s ** 4
                w = wd * (math.sin(math.pi * min(1, 0.12 + 0.9 * s)) ** 0.7) * (1.0 if i % 2 else 0.55) if i < seg else 0.02
                bk = 0.12 * ln / seg * (0 if i % 2 else 1)
                for sd in (-1, 0, 1):
                    px, py = x + (0 if sd == 0 else (0.35 * w - bk)), sd * w
                    vs.append((px * ca - py * sa + lean * z * t, px * sa + py * ca, zz - (abs(sd) * w * 0.55)))
            for i in range(seg):
                for q in (0, 1):
                    A = i * 3 + q
                    fs.append((A, A + 1, A + 4, A + 3))
            B.add(vs, fs, [[(0, 0)] * 4 for _ in fs], mat)
        z += H * 0.0235 * (1.25 - 0.55 * t) * rng.uniform(0.85, 1.15)
    obs = B.build()
    for o in obs:
        bpy.context.scene.collection.objects.unlink(o)
    return [o.data for o in obs]


def dead_tree(B, mat, base, H=22.0, seed=1, r=1.0, lean=(0, 0), depth=4):
    """Bare twisted tree."""
    rng = random.Random(seed)

    def grow(p, d, L, rad, lv):
        pts, rs, n = [Vector(p)], [rad], 7
        d = Vector(d).normalized()
        for i in range(n):
            d = (d + Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.7))) * 0.24).normalized()
            pts.append(pts[-1] + d * L / n)
            rs.append(max(0.02, rad * (1 - (0.9 if lv else 0.82) * ((i + 1) / n) ** 0.9)))
        B.tube(pts, rs, mat, max(4, 9 - 2 * lv), uscale=1.0)
        if lv >= depth:
            return
        for k in range(rng.randint(2, 4) + (lv == 0) * 2):
            i = rng.randint(2 if lv == 0 else 1, n)
            a = rng.uniform(0, 6.283)
            side = Vector((math.cos(a), math.sin(a), rng.uniform(-0.1, 0.9)))
            grow(pts[i], d * 0.35 + side, L * rng.uniform(0.42, 0.68), rs[i] * 0.72, lv + 1)
    grow(base, (lean[0], lean[1], 1), H * 0.55, r, 0)


def scatter(meshes, spots, rng, s=(0.8, 1.25)):
    """Instances: spots = [(x, y, z)], meshes = list of [mesh, ...] variants."""
    for (x, y, z) in spots:
        ms = rng.choice(meshes)
        sc, yaw = rng.uniform(*s), rng.uniform(0, 6.283)
        for me in ms:
            o = S._link(bpy.data.objects.new("inst", me))
            o.location, o.rotation_euler, o.scale = (x, y, z), (rng.uniform(-.03, .03), rng.uniform(-.03, .03), yaw), (sc,) * 3


def rock_mesh(seed, mat):
    rng = random.Random(seed)
    o = Vector((rng.uniform(0, 99), rng.uniform(0, 99), rng.uniform(0, 99)))
    B = FB("rock%d" % seed)

    def f(u, v):
        a, e = 2 * math.pi * u, math.pi * (v - 0.5)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        q = Vector([max(-0.62, min(0.62, c)) / 0.62 for c in d])         # blocky
        r = 0.75 + 0.42 * noise.fractal(d * 1.1 + o, 1.0, 2.0, 5) + 0.05 * noise.noise(d * 7 + o)
        p = d.lerp(q.normalized() * q.length * 0.72, 0.45) * r
        return (p.x * 1.15, p.y, p.z * 0.72)
    B.grid(f, 36, 20, mat)
    obs = B.build()
    for ob in obs:
        bpy.context.scene.collection.objects.unlink(ob)
    return [ob.data for ob in obs]


def grass_mesh(seed, mat, n=46, h=1.1, r=1.0):
    rng = random.Random(seed)
    B = FB("tuft%d" % seed)
    for _ in range(n):
        a, q = rng.uniform(0, 6.283), r * rng.random() ** 0.7
        x, y = q * math.cos(a), q * math.sin(a)
        hh, b = h * rng.uniform(0.5, 1.15), rng.uniform(0, 6.283)
        ln = rng.uniform(0.15, 0.6) * hh
        w = rng.uniform(0.03, 0.055)
        dx, dy, ex, ey = math.cos(b) * ln, math.sin(b) * ln, -math.sin(b) * w, math.cos(b) * w
        vs = []
        for s in (0, 0.45, 0.8):
            k = 1 - 0.55 * s
            c = (x + dx * s * s, y + dy * s * s, hh * s)
            vs += [(c[0] - ex * k, c[1] - ey * k, c[2]), (c[0] + ex * k, c[1] + ey * k, c[2])]
        vs.append((x + dx, y + dy, hh * 0.94))
        B.add(vs, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 6)], [[(0, 0)] * 4, [(0, 0)] * 4, [(0, 0)] * 3], mat)
    obs = B.build()
    for ob in obs:
        bpy.context.scene.collection.objects.unlink(ob)
    return [ob.data for ob in obs]


def terrain(name, fn, x0, y0, x1, y1, step, mat):
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    B = FB(name)
    B.grid(lambda u, v: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, fn(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)), nx, ny, mat)
    return B.build()


def fence(B, m, pts, zfn=lambda x, y: 0.0, h=3.2, rng=None):
    """Rough wooden rail fence through pts [(x, y), ...]."""
    rng = rng or random.Random(3)
    for (a, b) in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, round(L / 5.5))
        yaw = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        P = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]
        P = [(x, y, zfn(x, y)) for x, y in P]
        for i, (x, y, z) in enumerate(P):
            hh = h * rng.uniform(0.92, 1.12)
            B.tube([(x, y, z - 1), (x + rng.uniform(-.1, .1), y + rng.uniform(-.1, .1), z + hh)], [0.24, 0.19], m["greywood"], 7, smooth=False)
        for (p, q) in zip(P, P[1:]):
            for f in (0.42, 0.82):
                d1, d2 = rng.uniform(-.12, .12), rng.uniform(-.12, .12)
                mid = [(p[c] + q[c]) / 2 for c in range(3)]
                B.tube([(p[0], p[1], p[2] + h * f + d1), (mid[0], mid[1], mid[2] + h * f - 0.06), (q[0], q[1], q[2] + h * f + d2)],
                       [0.13, 0.12, 0.11], m["greywood"], 6, smooth=False)


def barrel(B, m, c, s=1.0):
    B.push(c, scale=s)
    n = 14
    for k in range(n):
        a = 2 * math.pi * k / n
        pts = [((0.95 + 0.22 * math.sin(math.pi * t)) * math.cos(a), (0.95 + 0.22 * math.sin(math.pi * t)) * math.sin(a), 2.7 * t) for t in [i / 6 for i in range(7)]]
        B.tube(pts, 0.235, m["planks"], 5, smooth=False, phase=a)
    B.tube([(0, 0, 2.45), (0, 0, 2.52)], 0.95, m["planks"], 14, smooth=False)
    for z, r in ((0.5, 1.3), (2.15, 1.3)):
        B.tube([(r * math.cos(a), r * math.sin(a), z) for a in [2 * math.pi * i / 20 for i in range(21)]], 0.07, m["iron"], 5)
    B.pop()


def woodpile(B, m, c, yaw=0, L=6, rows=4, rng=None):
    rng = rng or random.Random(5)
    B.push(c, (0, 0, yaw))
    for r in range(rows):
        for k in range(int(L / 0.85) - (r % 2)):
            x = -L / 2 + 0.45 + 0.85 * k + 0.42 * (r % 2)
            rad = rng.uniform(0.34, 0.44)
            B.tube([(x, -1.2 + rng.uniform(-.15, .15), 0.42 + 0.74 * r), (x, 1.2 + rng.uniform(-.15, .15), 0.42 + 0.74 * r)], rad, m["bark"], 8, smooth=False)
    B.pop()


# ------------------------------------------------------------------ sky, moon, fog

def moon_dir(lk):
    mo = lk.get("moon") or {}
    a, e = math.radians(mo.get("az", 150.0)), math.radians(mo.get("elev", 26.0))
    return Vector((-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


class _N:
    """Tiny shader-node helper."""

    def __init__(self, nt):
        self.nt = nt

    def __call__(self, kind, **props):
        n = self.nt.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def put(self, sock, v):
        if hasattr(v, "is_output") or hasattr(v, "links"):
            self.nt.links.new(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        n = self("ShaderNodeMath", operation=op, use_clamp=clamp)
        for s, v in zip(n.inputs, (a, b, c)):
            self.put(s, v)
        return n.outputs[0]

    def mix(self, f, a, b, blend="MIX"):
        n = self("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for i, v in ((0, f), (6, a), (7, b)):
            self.put(n.inputs[i], S.hexcol(v) if isinstance(v, str) else v)
        return n.outputs[2]

    def ramp(self, f, stops):
        r = self("ShaderNodeValToRGB")
        while len(r.color_ramp.elements) < len(stops):
            r.color_ramp.elements.new(0.5)
        for e, (p, c) in zip(r.color_ramp.elements, stops):
            e.position, e.color = p, S.hexcol(c)
        self.put(r.inputs[0], f)
        return r.outputs[0]

    def dot(self, a, b):
        n = self("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        for s, v in zip(n.inputs, (a, b)):
            self.put(s, v)
        return n.outputs["Value"]


def film_sky(scene, lk):
    """Camera sees a painted night: gradient, glow round the moon, stars, thin lit clouds. Light: flat ambient."""
    w = bpy.data.worlds.new("filmsky")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N, L = _N(nt), nt.links.new
    out = N("ShaderNodeOutputWorld")
    tc = N("ShaderNodeTexCoord")
    d = tc.outputs["Generated"]
    sep = N("ShaderNodeSeparateXYZ")
    L(d, sep.inputs[0])
    z = sep.outputs["Z"]
    col = N.ramp(z, lk.get("night_sky") or [(0.0, "#22364f"), (0.12, "#1a2b45"), (0.35, "#101d36"), (1.0, "#070d1d")])
    mo = lk.get("moon")
    if mo:
        md = moon_dir(lk)
        c = N.math("MAXIMUM", N.dot(d, md), 0.0)
        g = N.math("ADD", N.math("MULTIPLY", N.math("POWER", c, 9.0), 0.34 * mo.get("glow", 1.0)),
                   N.math("MULTIPLY", N.math("POWER", c, 140.0), 0.9 * mo.get("glow", 1.0)))
        col = N.mix(g, col, mo.get("glow_color", "#7fa6d8"), "ADD")
    zc = N.math("MAXIMUM", N.math("ADD", z, 0.16), 0.03)
    cb = N("ShaderNodeCombineXYZ")
    L(N.math("DIVIDE", sep.outputs["X"], zc), cb.inputs[0])
    L(N.math("DIVIDE", sep.outputs["Y"], zc), cb.inputs[1])
    if lk.get("stars", 1.0):
        v = N("ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = 62.0
        L(d, v.inputs["Vector"])
        cs = N("ShaderNodeSeparateColor")
        L(v.outputs["Color"], cs.inputs[0])
        st = N.math("MULTIPLY", N.math("SUBTRACT", 1.0, N.math("DIVIDE", v.outputs["Distance"], 0.055), clamp=True),
                    N.math("GREATER_THAN", cs.outputs[0], 0.62))
        st = N.math("MULTIPLY", N.math("MULTIPLY", st, N.math("POWER", cs.outputs[1], 3.0)),
                    N.math("MULTIPLY", N.math("SUBTRACT", z, 0.02), 6.0, clamp=True))
        col = N.mix(N.math("MULTIPLY", st, 2.4 * lk.get("stars", 1.0)), col, "#dfe8ff", "ADD")
    cl = lk.get("clouds_film")
    if cl:
        nz = N("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = cl.get("scale", 1.1)
        nz.inputs["Detail"].default_value = 8.0
        nz.inputs["Roughness"].default_value = 0.6
        L(cb.outputs[0], nz.inputs["Vector"])
        f = N.math("MULTIPLY", N.math("SUBTRACT", nz.outputs["Fac"], cl.get("cover", 0.5)), 5.0, clamp=True)
        f = N.math("MULTIPLY", f, N.math("MULTIPLY", N.math("SUBTRACT", z, 0.01), 7.0, clamp=True))
        col = N.mix(N.math("MULTIPLY", f, cl.get("max", 0.6)), col, cl.get("color", "#2b3f5e"))
    bg = N("ShaderNodeBackground")
    L(col, bg.inputs[0])
    bg.inputs[1].default_value = lk.get("sky_gain", 1.0)
    am, lb = lk["ambient"], N("ShaderNodeBackground")
    # ambient: brighter from above than from below
    tr = N.ramp(N.math("MULTIPLY_ADD", z, 0.5, 0.5), [(0.0, "#0a0a0c"), (0.45, am["color"]), (1.0, am["color"])])
    L(tr, lb.inputs[0])
    lb.inputs[1].default_value = am["strength"]
    lp, mx = N("ShaderNodeLightPath"), N("ShaderNodeMixShader")
    L(lp.outputs["Is Camera Ray"], mx.inputs[0])
    L(lb.outputs[0], mx.inputs[1])
    L(bg.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"])
    if mo and mo.get("size", 1.0):
        _moon(lk, mo)
    return w


def _moon(lk, mo):
    D = 2600.0
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=D * 0.034 * mo.get("size", 1.0))
    ob = bpy.context.object
    ob.name = "moon"
    ob.location = moon_dir(lk) * D
    m = bpy.data.materials.new("moon")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = _N(nt), nt.links.new
    tc, nz = N("ShaderNodeTexCoord"), N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.5, 9.0
    L(tc.outputs["Generated"], nz.inputs["Vector"])
    c = N.ramp(nz.outputs["Fac"], [(0.38, "#7f8791"), (0.5, "#c9d0d8"), (0.62, "#f7f9fb")])
    em, out = N("ShaderNodeEmission"), N("ShaderNodeOutputMaterial")
    L(c, em.inputs[0])
    em.inputs[1].default_value = mo.get("bright", 1.5)
    L(em.outputs[0], out.inputs[0])
    m["no_haze"] = m["no_fog"] = True
    ob.data.materials.append(m)
    ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False


def height_fog(lk):
    """Look key fog = {color, glow, density (per stud at z0), falloff (1/studs), z0, max, start}. Exact exponential height
    fog along every camera ray, mixed into each material as emission; brighter toward the moon. No noise, no cost."""
    fg = lk.get("fog")
    if not fg:
        return
    md = moon_dir(lk)
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.get("no_fog") or m.get("fogged"):
            continue
        nt = m.node_tree
        outs = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
        if not outs or not outs[0].inputs["Surface"].is_linked:
            continue
        N, L = _N(nt), nt.links.new
        o = outs[0]
        src = o.inputs["Surface"].links[0].from_socket
        ge, lp, cam = N("ShaderNodeNewGeometry"), N("ShaderNodeLightPath"), N("ShaderNodeCameraData")
        ps, ins = N("ShaderNodeSeparateXYZ"), N("ShaderNodeSeparateXYZ")
        L(ge.outputs["Position"], ps.inputs[0])
        L(ge.outputs["Incoming"], ins.inputs[0])
        D = cam.outputs["View Distance"]
        b = fg.get("falloff", 0.06)
        zp = N.math("SUBTRACT", ps.outputs["Z"], fg.get("z0", 0.0))
        dz = N.math("MULTIPLY", ins.outputs["Z"], D)                       # camera height above the point
        k = N.math("MULTIPLY", dz, b)
        k = N.math("ADD", k, N.math("MULTIPLY", N.math("COMPARE", k, 0.0, 1e-3), 2e-3))
        integ = N.math("DIVIDE", N.math("SUBTRACT", 1.0, N.math("EXPONENT", N.math("MULTIPLY", N.math("MAXIMUM", N.math("MINIMUM", k, 40.0), -40.0), -1.0))), k)
        dens = N.math("MULTIPLY", N.math("EXPONENT", N.math("MINIMUM", N.math("MULTIPLY", zp, -b), 3.0)), fg.get("density", 0.004))
        De = N.math("MAXIMUM", N.math("SUBTRACT", D, fg.get("start", 8.0)), 0.0)
        tau = N.math("ADD", N.math("MULTIPLY", N.math("MULTIPLY", dens, integ), De), N.math("MULTIPLY", De, fg.get("air", 0.0008)))
        f = N.math("SUBTRACT", 1.0, N.math("EXPONENT", N.math("MULTIPLY", tau, -1.0)))
        f = N.math("MULTIPLY", N.math("MULTIPLY", f, fg.get("max", 0.96)), lp.outputs["Is Camera Ray"])
        g = N.math("POWER", N.math("MAXIMUM", N.math("MULTIPLY", N.dot(ge.outputs["Incoming"], md), -1.0), 0.0), 5.0)
        em = N("ShaderNodeEmission")
        L(N.mix(N.math("MULTIPLY", g, fg.get("glow_max", 0.8)), fg["color"], fg.get("glow", fg["color"])), em.inputs[0])
        mx = N("ShaderNodeMixShader")
        L(f, mx.inputs[0])
        L(src, mx.inputs[1])
        L(em.outputs[0], mx.inputs[2])
        L(mx.outputs[0], o.inputs["Surface"])
        m["fogged"] = True


def mist_cards(rng, spots, color="#6f8fb8", strength=0.5, w=70, h=14, alpha=0.4, drift=0.25):
    """Soft drifting mist banks: upright cards with cloudy see-through noise. spots = [(x, y, z)]."""
    m = bpy.data.materials.new("fk_mist")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = _N(nt), nt.links.new
    tc, oi = N("ShaderNodeTexCoord"), N("ShaderNodeObjectInfo")
    sp = N("ShaderNodeSeparateXYZ")
    L(tc.outputs["UV"], sp.inputs[0])
    va = N("ShaderNodeVectorMath", operation="ADD")
    L(oi.outputs["Location"], va.inputs[1])
    L(tc.outputs["Object"], va.inputs[0])
    mp = N("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.045, 0.045, 0.13)
    L(va.outputs[0], mp.inputs[0])
    nz = N("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.0, 6.0
    L(mp.outputs[0], nz.inputs["Vector"])
    ex = N.math("SINE", N.math("MULTIPLY", sp.outputs["X"], math.pi))
    ey = N.math("MULTIPLY", N.math("POWER", N.math("SUBTRACT", 1.0, sp.outputs["Y"]), 1.4), N.math("MULTIPLY", sp.outputs["Y"], 6.0, clamp=True))
    a = N.math("MULTIPLY", N.math("MULTIPLY", ex, ey), N.math("MULTIPLY", N.math("SUBTRACT", nz.outputs["Fac"], 0.36), 3.2, clamp=True))
    a = N.math("MULTIPLY", N.math("MULTIPLY", a, alpha), N("ShaderNodeLightPath").outputs["Is Camera Ray"])
    em, tr, mx, out = N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial")
    em.inputs[0].default_value, em.inputs[1].default_value = S.hexcol(color), strength
    L(a, mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0])
    m["no_fog"] = m["no_haze"] = True
    for (x, y, z) in spots:
        ww, hh = w * rng.uniform(0.8, 1.4), h * rng.uniform(0.8, 1.3)
        me = bpy.data.meshes.new("mist")
        me.from_pydata([(-ww / 2, 0, 0), (ww / 2, 0, 0), (ww / 2, 0, hh), (-ww / 2, 0, hh)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(name="UV").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
        me.materials.append(m)
        ob = S._link(bpy.data.objects.new("mist", me))
        ob.location = (x, y, z)
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        v = drift * rng.choice((-1, 1)) * rng.uniform(0.6, 1.3)
        for fr in (1, 240):
            ob.location.x = x + v * fr / 24 * 6
            ob.keyframe_insert("location", frame=fr)
