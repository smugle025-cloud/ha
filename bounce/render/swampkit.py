"""swampkit: a lush fairy-tale swamp in film quality (path traced, everything made by code). Builds on filmkit (FB batches,
scatter, terrain, fog). Units: studs, +z up. See render/setlib/bog_swamp.py for how the pieces go together.

    m = mats()                         mossy bark, leaves, water, mushrooms, lily pads...
    tree_mesh(seed, H, R)              giant swamp tree: flared roots, crooked limbs, leaf clouds, hanging moss
    fern_mesh, reed_mesh, lily_pads, mushroom, flower_mesh, stump, log, boat_house, shafts, motes
"""
import math
import random

import bpy
from mathutils import Matrix, Vector, noise

import filmkit as K
import sets as S
import toonkit as T

TAU = 2 * math.pi
_M = {}


# ------------------------------------------------------------------ materials

def moss_over(m, amount=0.5, color="#5f7d2a", color2="#8fae3c", scale=0.8, sharp=0.10):
    """Moss on everything that faces up (like filmkit.snow_cover, for one material)."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    N, L = K._N(nt), nt.links.new
    ge, sp, nz, n2 = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise")
    L(ge.outputs["Normal"], sp.inputs[0])
    for n, s in ((nz, scale), (n2, 6.0)):
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = s, 6.0
        L(ge.outputs["Position"], n.inputs["Vector"])
    v = N.math("MULTIPLY_ADD", nz.outputs["Fac"], 1.3, N.math("MULTIPLY", sp.outputs["Z"], 0.55))
    mr = N("ShaderNodeMapRange")
    L(v, mr.inputs[0])
    e = 1.30 - amount
    mr.inputs[1].default_value, mr.inputs[2].default_value = e - sharp, e + sharp
    gc = N.mix(n2.outputs["Fac"], color, color2)
    bc = b.inputs["Base Color"]
    old = bc.links[0].from_socket if bc.is_linked else tuple(bc.default_value)
    L(N.mix(mr.outputs[0], old, gc), bc)
    return m


def leaf_mat(name, stops, trans=0.45, rough=0.5):
    """Leaves: every leaf has its own colour (UV.x is random per leaf) and lets light through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
    N, L = K._N(nt), nt.links.new
    tc, sp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    L(tc.outputs["UV"], sp.inputs[0])
    c = N.ramp(sp.outputs["X"], stops)
    L(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.35
    tr, mx = N("ShaderNodeBsdfTranslucent"), N("ShaderNodeMixShader")
    L(N.mix(0.35, c, "#d8e84a", "MIX"), tr.inputs["Color"])
    mx.inputs[0].default_value = trans
    L(b.outputs[0], mx.inputs[1])
    L(tr.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"])
    return m


def water_mat(name="sw_water", deep="#1f3318", weed=0.50):
    """Dark, still swamp water: mirror-like, tiny ripples, drifting patches of bright green duckweed."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, L = K._N(nt), nt.links.new
    ge = N("ShaderNodeNewGeometry")
    n1, n2, n3 = N("ShaderNodeTexNoise"), N("ShaderNodeTexNoise"), N("ShaderNodeTexVoronoi")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Distortion"].default_value = 0.11, 4.0, 1.4
    n2.inputs["Scale"].default_value, n2.inputs["Detail"].default_value = 1.1, 3.0
    n3.inputs["Scale"].default_value = 7.0
    for n in (n1, n2, n3):
        L(ge.outputs["Position"], n.inputs["Vector"])
    w = N("ShaderNodeMapRange")
    L(N.math("MULTIPLY_ADD", n3.outputs["Distance"], -0.10, n1.outputs["Fac"]), w.inputs[0])
    w.inputs[1].default_value, w.inputs[2].default_value = weed, weed + 0.035
    cs = N("ShaderNodeSeparateColor")
    L(n3.outputs["Color"], cs.inputs[0])
    wc = N.ramp(cs.outputs[0], [(0.0, "#5d8a22"), (0.6, "#86b433"), (1.0, "#b2cf52")])
    L(N.mix(w.outputs[0], deep, wc), b.inputs["Base Color"])
    L(N.math("MULTIPLY_ADD", w.outputs[0], 0.55, 0.05), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.6
    bp = N("ShaderNodeBump")
    L(N.math("ADD", N.math("MULTIPLY", n2.outputs["Fac"], 0.16), N.math("MULTIPLY", N.math("MULTIPLY", w.outputs[0], n3.outputs["Distance"]), 0.5)), bp.inputs["Height"])
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = 0.30, 0.25
    L(bp.outputs[0], b.inputs["Normal"])
    return m


def mud_mat(name="sw_mud", tint="#5a4126", wet=True):
    m = K.film_mat(name, "ground", 7.0, tint, 0.9, 1.25, bump=1.0, rough=0.42 if wet else 0.8, uv=False, spec=0.5, wet=0.6 if wet else 0)
    return m


def spotted_cap(name, c1, c2, glow=0.0):
    """Mushroom cap: rich colour, pale spots, a little inner glow."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N, L = K._N(nt), nt.links.new
    tc, vo = N("ShaderNodeTexCoord"), N("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 1.0
    L(tc.outputs["UV"], vo.inputs["Vector"])
    vo.voronoi_dimensions = "2D"
    f = N("ShaderNodeMapRange")
    L(vo.outputs["Distance"], f.inputs[0])
    f.inputs[1].default_value, f.inputs[2].default_value = 0.24, 0.29
    L(N.mix(f.outputs[0], c2, c1), b.inputs["Base Color"])
    T._set(b, Roughness=0.32, Specular_IOR_Level=0.5, Coat_Weight=0.35, Coat_Roughness=0.2, Subsurface_Weight=0.10, Subsurface_Scale=0.2)
    if glow:
        L(N.mix(f.outputs[0], c2, c1), b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    return m


def mats():
    if _M:
        return _M
    k = K.mats()
    _M.update(k)
    _M.update(
        ground=moss_over(K.film_mat("sw_ground", "ground", 9.0, "#8a7a48", 0.7, 1.4, bump=1.0, rough=0.9, uv=False), 0.52, "#4a6824", "#8a9f3e", 0.30, 0.13),
        mud=mud_mat(), path=mud_mat("sw_path", "#b08a5a"),
        bark=moss_over(K.film_mat("sw_bark", "bark", 6.0, "#8a7358", 0.6, 1.25, bump=1.0, rough=0.85), 0.45, "#4d6b24", "#86a53a", 0.28, 0.16),
        rock=moss_over(K.film_mat("sw_rock", "rock", 7.0, "#9aa08a", 0.6, 1.1, bump=1.0, rough=0.85, uv=False), 0.62, "#4d6b24", "#86a53a", 0.5, 0.10),
        planks=moss_over(K.film_mat("sw_planks", "planks", 5.0, "#dcc09a", 0.7, 2.1, bump=0.9, rough=0.75, sat=0.55), 0.02, "#5b7a28", "#86a53a", 0.7, 0.08),
        hull=moss_over(K.film_mat("sw_hull", "planks", 4.0, "#4fb7b4", 1.0, 3.0, bump=0.9, rough=0.55, sat=0.12), 0.30, "#4a6a26", "#86a53a", 0.42, 0.09),
        stripe=moss_over(K.film_mat("sw_stripe", "planks", 4.0, "#fff2d8", 1.0, 3.6, bump=0.7, rough=0.55, sat=0.12), 0.12, "#4a6a26", "#86a53a", 0.42, 0.09),
        post=K.film_mat("sw_post", "bark", 5.0, "#c9a67c", 0.6, 2.0, bump=0.8, rough=0.8, sat=0.7),
        wall=K.film_mat("sw_wall", "planks", 5.0, "#f0cf98", 0.75, 2.5, bump=0.9, rough=0.7, sat=0.55),
        wall2=K.film_mat("sw_wall2", "planks", 5.0, "#d09a66", 0.8, 2.0, bump=0.9, rough=0.7, sat=0.55),
        door=K.film_mat("sw_door", "planks", 4.0, "#ff8a30", 1.0, 3.2, bump=0.6, rough=0.5, sat=0.12),
        leaf=leaf_mat("sw_leaf", [(0.0, "#25461a"), (0.45, "#3f6d22"), (0.8, "#6d9a2c"), (1.0, "#a7c23f")]),
        leaf2=leaf_mat("sw_leaf2", [(0.0, "#1d4630"), (0.5, "#2f6f45"), (0.85, "#5d9a58"), (1.0, "#9cc06a")]),
        fern=leaf_mat("sw_fern", [(0.0, "#2f5e1c"), (0.6, "#5c9428"), (1.0, "#9cc83c")], 0.4),
        reed=leaf_mat("sw_reed", [(0.0, "#4c6b22"), (0.7, "#86a03a"), (1.0, "#c2b45a")], 0.3),
        beard=leaf_mat("sw_beard", [(0.0, "#5b7040"), (0.6, "#8c9d5c"), (1.0, "#b7bf7e")], 0.35, 0.9),
        pad=leaf_mat("sw_pad", [(0.0, "#2e6b2a"), (0.6, "#4f9638"), (1.0, "#86bd45")], 0.15, 0.35),
        petal=leaf_mat("sw_petal", [(0.0, "#f08fb6"), (0.6, "#f9bfd6"), (1.0, "#fff0f5")], 0.35, 0.4),
        petal2=leaf_mat("sw_petal2", [(0.0, "#f4c23a"), (0.6, "#fbe07a"), (1.0, "#fffbe6")], 0.35, 0.4),
        petal3=leaf_mat("sw_petal3", [(0.0, "#7d5fd0"), (0.6, "#a98cf0"), (1.0, "#e0d4ff")], 0.35, 0.4),
        cattail=T.clay("sw_cattail", "#6b3f1e", 0.95, 0, 0.1, bump=0.15, scale=30),
        stem=T.clay("sw_stem", "#efe3c4", 0.6, 0.15, 0.3, bump=0.05, scale=10),
        gill=T.clay("sw_gill", "#f6e2b8", 0.7, 0.15, 0.2),
        cap_r=spotted_cap("sw_cap_r", "#c92a22", "#fff2dc", 0.05), cap_o=spotted_cap("sw_cap_o", "#e8871e", "#fff0c8", 0.08),
        cap_b=spotted_cap("sw_cap_b", "#2f8fd0", "#d8fbff", 0.9), cap_p=spotted_cap("sw_cap_p", "#a04bc8", "#ffe0fb", 0.35),
        water=water_mat(), rope=T.clay("sw_rope", "#b08a52", 0.9, 0, 0.1, bump=0.4, scale=26),
        gold=K.flat("sw_gold", "#d9a441", 0.28, 0.6, 0.9),
        window=K.window_mat("sw_window", 1.7),
    )
    return _M


# ------------------------------------------------------------------ helpers

def unlink(obs):
    for o in obs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
    return [o.data for o in obs]


def leaf(B, p, d, n, L, W, mat, r, fold=0.25):
    """One pointed leaf from p along d, facing n."""
    d, n = Vector(d).normalized(), Vector(n)
    s = d.cross(n)
    s = s.normalized() if s.length > 1e-4 else Vector((1, 0, 0))
    n = s.cross(d)
    p = Vector(p)
    a, b = p + d * L * 0.45 + s * W * 0.5 + n * fold * W, p + d * L * 0.45 - s * W * 0.5 + n * fold * W
    B.add([p[:], a[:], (p + d * L - n * 0.12 * L)[:], b[:], (p + d * L * 0.45)[:]], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [[(r, 0.5)] * 3] * 4, mat)


def leaf_cloud(B, c, rad, n, rng, mat, size=0.85, flat=0.62):
    """Puffy clump of leaves: brighter on top, darker inside."""
    c = Vector(c)
    for _ in range(n):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
        q = rad * (0.55 + 0.45 * rng.random() ** 0.5)
        p = c + Vector((d.x * q, d.y * q, d.z * q * flat))
        up = (d + Vector((rng.gauss(0, 0.5), rng.gauss(0, 0.5), 0.7 + rng.gauss(0, 0.4)))).normalized()
        dr = Vector((d.x + rng.gauss(0, 0.6), d.y + rng.gauss(0, 0.6), -0.45 + rng.gauss(0, 0.35)))
        s = size * rng.uniform(0.7, 1.3)
        leaf(B, p, dr, up, s * 1.25, s * 0.62, mat, max(0.0, min(1.0, 0.42 + 0.38 * d.z + rng.gauss(0, 0.16))))


def drape(B, p, L, rng, mat, n=9, w=0.10):
    """Hanging beard moss: a curtain of thin wavy strips."""
    p = Vector(p)
    for _ in range(n):
        q = p + Vector((rng.gauss(0, 0.35), rng.gauss(0, 0.35), rng.uniform(-0.1, 0.1)))
        l, ph, a = L * rng.uniform(0.45, 1.1), rng.uniform(0, 6), rng.uniform(0, TAU)
        sx, sy, r = math.cos(a), math.sin(a), rng.random()
        vs, k = [], 6
        for i in range(k + 1):
            u = i / k
            ww = w * (1 - 0.8 * u) * (1 + 0.5 * math.sin(u * 17 + ph))
            c = q + Vector((0.16 * math.sin(u * 5 + ph) * u, 0.16 * math.cos(u * 4 + ph) * u, -l * u))
            vs += [(c.x - sx * ww, c.y - sy * ww, c.z), (c.x + sx * ww, c.y + sy * ww, c.z)]
        B.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)], [[(r, 0.5)] * 4] * k, mat)


# ------------------------------------------------------------------ trees

def tree_mesh(seed, H=46.0, R=3.2, m=None, leafmat="leaf", clumps=34, moss=26, low=0.42, dense=170, lean=0.10, sides=40, vines=5):
    """Giant swamp tree: flared, folded roots, a crooked trunk, wide limbs, clouds of leaves, beard moss and vines."""
    m = m or mats()
    rng = random.Random(seed)
    B = K.FB("swtree%d" % seed, seed)
    nb = rng.randint(6, 8)
    ph = [rng.uniform(0, TAU) for _ in range(4)]
    la = rng.uniform(0, TAU)

    def axis(t):
        k = lean * H * t ** 1.6
        return Vector((math.cos(la) * k + 0.05 * H * math.sin(t * 4 + ph[0]) * t, math.sin(la) * k + 0.05 * H * math.cos(t * 3.4 + ph[1]) * t, H * 0.78 * t))

    def trunk(u, v):
        t = v ** 1.7
        a = TAU * u + 0.5 * t
        c = axis(t)
        z = c.z
        fl = math.exp(-z / (0.085 * H))
        lobe = 0.5 + 0.5 * math.cos(nb * a + ph[2] + 0.6 * math.sin(a + ph[3]))
        r = R * (1.0 - 0.72 * t) * 0.62
        r += R * fl * (0.55 + 1.55 * lobe ** 2.2)                 # root flares
        r *= 1 + 0.10 * noise.noise((math.cos(a) * 2, math.sin(a) * 2, z * 0.18 + seed)) + 0.05 * math.cos(nb * a + ph[2]) * (1 - t)
        return (c.x + r * math.cos(a), c.y + r * math.sin(a), z - 1.6 * fl * (1 - 0.3 * lobe) - 0.4)
    B.grid(trunk, sides, 30, m["bark"], lambda u, v: (u * TAU * R * 0.7, H * 0.78 * v ** 1.7))
    tips = []

    def limb(p, d, L, rad, lv):
        pts, rs, n = [Vector(p)], [rad], 7
        d = Vector(d).normalized()
        for i in range(n):
            d = (d + Vector((rng.gauss(0, 0.22), rng.gauss(0, 0.22), rng.gauss(0.03, 0.16)))).normalized()
            pts.append(pts[-1] + d * L / n)
            rs.append(max(0.05, rad * (1 - 0.82 * ((i + 1) / n))))
        B.tube(pts, rs, m["bark"], 9 - 3 * lv, uscale=1.0)
        if lv < 1:
            for _ in range(3):
                i = rng.randint(3, n - 1)
                a = rng.uniform(0, TAU)
                limb(pts[i], d * 0.6 + Vector((math.cos(a), math.sin(a), rng.uniform(-0.1, 0.6))) * 0.8, L * rng.uniform(0.4, 0.62), rs[i] * 0.7, lv + 1)
        tips.append(pts[-1])
        tips.append(pts[-3])
    nl = 8
    for i in range(nl):
        t = low + (0.97 - low) * (i / (nl - 1)) ** 0.9
        a = la + 2.4 * i + rng.uniform(-0.4, 0.4)
        limb(axis(t), (math.cos(a), math.sin(a), 0.35 + 0.5 * t), H * 0.40 * (1.1 - 0.55 * t), R * 0.34 * (1.15 - 0.6 * t), 0)
    rng.shuffle(tips)
    lm = m[leafmat]
    for p in tips[:clumps]:
        leaf_cloud(B, p + Vector((0, 0, 0.8)), rng.uniform(3.0, 4.8) * H / 46, dense, rng, lm, 1.0 * H / 46 + 0.05)
    for p in rng.sample(tips, min(moss, len(tips))):
        drape(B, p + Vector((rng.gauss(0, 1.2), rng.gauss(0, 1.2), -0.6)), rng.uniform(3.0, 8.0) * H / 46, rng, m["beard"], 10, 0.11)
    for _ in range(vines):
        p = rng.choice(tips) + Vector((0, 0, -0.5))
        L = min(p.z - 6, rng.uniform(8, 20))
        w = rng.uniform(0, 6)
        q = [p + Vector((0.5 * math.sin(k * 0.9 + w), 0.4 * math.cos(k * 0.8 + w), -L * k / 9)) for k in range(10)]
        B.tube(q, [0.09] * 9 + [0.03], m["bark"], 5)
        for k in range(26):
            c = q[0].lerp(q[-1], rng.random()) + Vector((rng.gauss(0, .3), rng.gauss(0, .3), 0))
            leaf(B, c, (rng.gauss(0, 1), rng.gauss(0, 1), -0.8), (rng.gauss(0, 1), rng.gauss(0, 1), 0.6), 0.65, 0.36, lm, rng.uniform(0.4, 0.95))
    return unlink(B.build())


# ------------------------------------------------------------------ small plants

def fern_mesh(seed, m=None, n=11, L=2.4):
    m = m or mats()
    r = random.Random(seed)
    B = K.FB("fern%d" % seed)
    for i in range(n):
        a = TAU * i / n + r.uniform(-0.25, 0.25)
        l, up = L * r.uniform(0.75, 1.15), r.uniform(0.75, 1.15)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for k in range(15):
            t = k / 14
            x = l * (t * 0.95)
            pts.append(Vector((ca * x, sa * x, l * up * (0.95 * t - 0.92 * t * t) + 0.05)))
        c = r.uniform(0.25, 0.9)
        B.tube(pts, [0.035 * (1 - k / 15) + 0.006 for k in range(15)], m["fern"], 4)
        for k in range(1, 14):
            t = k / 14
            w = l * 0.26 * math.sin(math.pi * min(1, 0.16 + 0.9 * t)) ** 0.8
            f = (pts[k + 1 if k < 14 else k] - pts[k - 1]).normalized()
            for s in (-1, 1):
                sd = Vector((-sa * s, ca * s, 0))
                leaf(B, pts[k], sd * 1.0 + f * 0.55 + Vector((0, 0, -0.18)), Vector((0, 0, 1)), w, l * 0.075, m["fern"], min(1, c + r.uniform(-0.1, 0.1)), 0.1)
    return unlink(B.build())


def reed_mesh(seed, m=None, n=22, H=5.2, heads=5, r0=0.9):
    """Cattails: tall blades and brown velvet heads."""
    m = m or mats()
    r = random.Random(seed)
    B = K.FB("reed%d" % seed)
    for i in range(n):
        a, q = r.uniform(0, TAU), r0 * r.random() ** 0.6
        x, y = q * math.cos(a), q * math.sin(a)
        h, b, ln = H * r.uniform(0.55, 1.05), r.uniform(0, TAU), r.uniform(0.1, 0.42)
        w, c = r.uniform(0.07, 0.11), r.random()
        dx, dy, ex, ey = math.cos(b) * ln * h * 0.6, math.sin(b) * ln * h * 0.6, -math.sin(b), math.cos(b)
        vs = []
        for k in range(6):
            s = k / 5
            ww = w * (1 - s ** 2.2) + 0.004
            vs += [(x + dx * s ** 2.2 - ex * ww, y + dy * s ** 2.2 - ey * ww, h * (s - 0.10 * ln * s ** 3) - 0.4), (x + dx * s ** 2.2 + ex * ww, y + dy * s ** 2.2 + ey * ww, h * (s - 0.10 * ln * s ** 3) - 0.4)]
        B.add(vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(5)], [[(c, 0.5)] * 4] * 5, m["reed"])
    for i in range(heads):
        a, q = r.uniform(0, TAU), r0 * 0.7 * r.random()
        x, y, h = q * math.cos(a), q * math.sin(a), H * r.uniform(0.85, 1.15)
        tx, ty = r.gauss(0, 0.04) * h, r.gauss(0, 0.04) * h
        p = lambda s: (x + tx * s, y + ty * s, h * s - 0.4)
        B.tube([p(0), p(0.5), p(0.78)], [0.045, 0.04, 0.035], m["reed"], 5)
        B.tube([p(0.77), p(0.775), p(0.79), p(0.92), p(0.935), p(0.94)], [0.04, 0.11, 0.15, 0.15, 0.11, 0.03], m["cattail"], 10)
        B.tube([p(0.94), p(1.0)], [0.02, 0.008], m["reed"], 4)
    return unlink(B.build())


def pad_mesh(seed, m=None, R=1.0, flower=None):
    """Lily pad with its notch, maybe a flower on it."""
    m = m or mats()
    r = random.Random(seed)
    B = K.FB("pad%d" % seed)
    c = r.uniform(0.2, 0.95)

    def f(u, v):
        a = math.radians(14) + u * (TAU - math.radians(28))
        q = R * v * (1 + 0.04 * math.sin(a * 5 + seed))
        return (q * math.cos(a), q * math.sin(a), 0.03 + 0.10 * R * v ** 5 * (0.7 + 0.5 * math.sin(a * 3 + seed)) + 0.012 * math.cos(a * 11) * v)
    B.grid(f, 34, 7, m["pad"], lambda u, v: (c, 0.5))
    if flower:
        bloom(B, (0.25 * R, 0.1 * R, 0.06), 0.62, m[flower], m["petal2"], r)
    return unlink(B.build())


def bloom(B, c, s, mat, mid, r):
    """Water lily."""
    c = Vector(c)
    for ring, (n, tilt, L) in enumerate(((9, 0.35, 1.0), (8, 0.85, 0.85), (6, 1.5, 0.62))):
        for i in range(n):
            a = TAU * (i + 0.5 * ring) / n
            d = Vector((math.cos(a), math.sin(a), tilt)).normalized()
            leaf(B, c + Vector((0, 0, 0.03 * ring)), d, Vector((-math.cos(a) * tilt, -math.sin(a) * tilt, 1)), s * L, s * 0.36, mat, r.uniform(0.2, 1), 0.35)
    for i in range(8):
        a = TAU * i / 8
        B.tube([c + Vector((0, 0, 0.08)), c + Vector((0.12 * s * math.cos(a), 0.12 * s * math.sin(a), 0.32 * s))], [0.02, 0.035], mid, 4)


def flower_mesh(seed, m=None, mat="petal2", n=7):
    m = m or mats()
    r = random.Random(seed)
    B = K.FB("flowers%d" % seed)
    for _ in range(n):
        x, y, h = r.gauss(0, 0.7), r.gauss(0, 0.7), r.uniform(0.6, 1.5)
        tx, ty = r.gauss(0, 0.15), r.gauss(0, 0.15)
        B.tube([(x, y, -0.2), (x + tx, y + ty, h)], [0.035, 0.022], m["fern"], 4)
        c, s = Vector((x + tx, y + ty, h)), r.uniform(0.22, 0.34)
        for i in range(7):
            a = TAU * i / 7
            leaf(B, c, (math.cos(a), math.sin(a), 0.25), (0, 0, 1), s, s * 0.62, m[mat], r.uniform(0.3, 1.0), 0.1)
        B.tube([c - Vector((0, 0, 0.02)), c + Vector((0, 0, 0.03)), c + Vector((0, 0, 0.07))], [0.07, 0.08, 0.03], m["petal2"] if mat != "petal2" else m["cap_o"], 8)
        for _k in range(3):
            leaf(B, (x, y, r.uniform(0.05, 0.4)), (r.gauss(0, 1), r.gauss(0, 1), 0.5), (0, 0, 1), 0.5, 0.18, m["fern"], r.random(), 0.2)
    return unlink(B.build())


def mushroom(B, c, h=1.0, r=0.6, cap="cap_r", m=None, seed=0, tilt=(0, 0)):
    """Toadstool: bent stem with a frill, domed spotted cap, gills."""
    m = m or mats()
    rg = random.Random(seed)
    B.push(c, (tilt[0], tilt[1], rg.uniform(0, 360)))
    b = 0.12 * h * rg.uniform(0.3, 1.0)
    w = r * 0.30
    B.tube([(0, 0, -0.25 * h), (0, 0, 0.0), (b * 0.6, 0, h * 0.35), (b, 0, h * 0.75), (b, 0, h)], [w * 1.5, w * 1.35, w * 0.95, w * 0.85, w * 0.9], m["stem"], 14)
    B.tube([(b * 0.95, 0, h * 0.72), (b, 0, h * 0.66), (b, 0, h * 0.60)], [w * 0.9, w * 1.35, w * 1.6], m["gill"], 16, cap=False)
    o = rg.uniform(0, 9)

    def cp(u, v):
        a, t = TAU * u, v * 1.70
        rr = r * math.sin(min(t, 1.62)) * (1 + 0.05 * noise.noise((math.cos(a) * 2, math.sin(a) * 2, o)))
        z = h * 0.94 + r * 0.72 * math.cos(t) + (0.0 if t < 1.62 else -0.02)
        return (b + rr * math.cos(a), rr * math.sin(a), z)
    B.grid(cp, 28, 12, m[cap], lambda u, v: (o + 2.1 * v * math.cos(TAU * u), o + 2.1 * v * math.sin(TAU * u)))
    B.grid(lambda u, v: (b + (r * 0.99 * (1 - v) + w * 0.6 * v) * math.cos(TAU * u), (r * 0.99 * (1 - v) + w * 0.6 * v) * math.sin(TAU * u), h * 0.94 - r * 0.09 + r * 0.16 * v + 0.012 * (-1) ** round(u * 56)), 56, 3, m["gill"], flip=True, smooth=False)
    B.pop()


def mushroom_group(B, c, s, cap, m, seed, n=4, zfn=None):
    r = random.Random(seed)
    for i in range(n):
        q = 0 if i == 0 else r.uniform(0.7, 1.5) * s
        a = r.uniform(0, TAU)
        k = s * (1.0 if i == 0 else r.uniform(0.35, 0.7))
        x, y = c[0] + q * math.cos(a), c[1] + q * math.sin(a)
        mushroom(B, (x, y, zfn(x, y) if zfn else c[2]), 1.15 * k, 0.72 * k, cap, m, seed * 7 + i, (r.uniform(-10, 10), r.uniform(-10, 10)))


def log(B, m, a, b, r=0.8, seed=1, shrooms=None):
    """Fallen mossy log with broken ends and shelf mushrooms."""
    rg = random.Random(seed)
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / 8) + Vector((rg.gauss(0, .06), rg.gauss(0, .06), rg.gauss(0, .05))) * r for i in range(9)]
    B.tube(pts, [r * rg.uniform(0.9, 1.08) for _ in range(9)], m["bark"], 14)
    d = (b - a).normalized()
    sd = d.cross(Vector((0, 0, 1))).normalized()
    for i in range(3):
        t = rg.uniform(0.2, 0.8)
        p = a.lerp(b, t)
        q = sd * rg.choice((-1, 1)) + Vector((0, 0, rg.uniform(0.3, 1)))
        B.tube([p, p + q * r * 1.3, p + q * r * 1.9 + d * 0.3], [r * 0.28, r * 0.18, r * 0.05], m["bark"], 7)


def clover_mesh(seed, m=None, n=26):
    """Low clover and fallen leaves for the bare moss."""
    m = m or mats()
    r = random.Random(seed)
    B = K.FB("clover%d" % seed)
    for _ in range(n):
        x, y, h = r.gauss(0, 0.55), r.gauss(0, 0.55), r.uniform(0.06, 0.20)
        c, a0, s = r.uniform(0.3, 1.0), r.uniform(0, TAU), r.uniform(0.11, 0.19)
        for i in range(3):
            a = a0 + TAU * i / 3
            leaf(B, (x, y, h), (math.cos(a), math.sin(a), 0.15), (0, 0, 1), s, s * 0.95, m["fern"], c, -0.08)
        B.tube([(x, y, -0.05), (x, y, h)], [0.012, 0.010], m["fern"], 3)
    for _ in range(4):
        leaf(B, (r.gauss(0, .7), r.gauss(0, .7), 0.05), (r.gauss(0, 1), r.gauss(0, 1), 0.1), (r.gauss(0, .2), r.gauss(0, .2), 1), r.uniform(0.2, 0.4), 0.17, m["reed"], r.uniform(0.6, 1.0), 0.2)
    return unlink(B.build())


# ------------------------------------------------------------------ light

def shafts(spots, color="#fff0b8", strength=0.5, w=5.0, L=60.0, lean=(18, 0), alpha=0.12):
    """Soft sunbeams coming down through the leaves: see-through glowing cards. spots = [(x, y, z of the foot)]."""
    m = bpy.data.materials.new("sw_shaft")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L_ = K._N(nt), nt.links.new
    tc, sp, oi = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeObjectInfo")
    L_(tc.outputs["UV"], sp.inputs[0])
    nz = N("ShaderNodeTexNoise")
    nz.noise_dimensions = "1D"
    nz.inputs["Scale"].default_value = 3.4
    L_(N.math("ADD", sp.outputs["X"], N.math("MULTIPLY", oi.outputs["Random"], 40.0)), nz.inputs["W"])
    ex = N.math("POWER", N.math("SINE", N.math("MULTIPLY", sp.outputs["X"], math.pi)), 1.6)
    ey = N.math("MULTIPLY", N.math("MULTIPLY", sp.outputs["Y"], 2.2, clamp=True), N.math("MULTIPLY", N.math("SUBTRACT", 1.0, sp.outputs["Y"]), 2.5, clamp=True))
    a = N.math("MULTIPLY", N.math("MULTIPLY", ex, ey), N.math("MULTIPLY", N.math("SUBTRACT", nz.outputs["Fac"], 0.25), 2.0, clamp=True))
    a = N.math("MULTIPLY", N.math("MULTIPLY", a, alpha), N("ShaderNodeLightPath").outputs["Is Camera Ray"])
    em, tr, ad, out = N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeAddShader"), N("ShaderNodeOutputMaterial")
    em.inputs[0].default_value = S.hexcol(color)
    L_(N.math("MULTIPLY", a, strength * 8), em.inputs[1])
    L_(em.outputs[0], ad.inputs[0]); L_(tr.outputs[0], ad.inputs[1]); L_(ad.outputs[0], out.inputs[0])
    m["no_fog"] = m["no_haze"] = True
    r = random.Random(4)
    for (x, y, z) in spots:
        ww, l = w * r.uniform(0.7, 1.5), L * r.uniform(0.85, 1.1)
        me = bpy.data.meshes.new("shaft")
        me.from_pydata([(-ww * 0.8, 0, 0), (ww * 0.8, 0, 0), (ww * 0.35, 0, l), (-ww * 0.35, 0, l)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(name="UV").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
        me.materials.append(m)
        o = S._link(bpy.data.objects.new("shaft", me))
        o.location, o.rotation_euler = (x, y, z), (0, math.radians(lean[0] + r.uniform(-4, 4)), 0)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False


def motes(n=220, box=(50, 46, 16), centre=(0, -12, 0.5), color="#fff3b0", strength=3.0, size=(0.022, 0.055), seed=2):
    """Floating pollen / fireflies, drifting slowly."""
    r = random.Random(seed)
    m = K.glow("fk_flamemote%d" % seed, color, strength)
    m["no_fog"] = True
    fps = bpy.context.scene.render.fps
    for layer in range(4):
        vs, fs = [], []
        for i in range(n // 4):
            c = Vector([r.uniform(-b / 2, b / 2) for b in box[:2]] + [r.uniform(0, box[2])])
            q, o = r.uniform(*size), len(vs)
            vs += [c + Vector(d) * q for d in K.ICO_V]
            fs += [tuple(o + j for j in t) for t in K.ICO_F]
        me = bpy.data.meshes.new("motes")
        me.from_pydata([v[:] for v in vs], [], fs)
        me.materials.append(m)
        ob = S._link(bpy.data.objects.new("motes", me))
        ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
        for f in range(1, 280, 6):
            t = (f - 1) / fps
            ob.location = (centre[0] + 0.9 * math.sin(t * 0.5 + layer * 2), centre[1] + 0.6 * math.sin(t * 0.7 + layer), centre[2] + 0.7 * math.sin(t * 0.45 + layer * 1.3))
            ob.keyframe_insert("location", frame=f)


# ------------------------------------------------------------------ Bogg's house: a crooked hut with an upside-down boat for a roof

def text(s, size, mat, parent, loc, rot=(90, 0, 180), depth=0.03, font="Montserrat-900.ttf"):
    import xmasprops as XP
    return XP.text_ob(s, size, loc, rot, mat, parent, depth, font)


def boat_house(m, parent, lit=True):
    """Front = local +y. Hull roof keel-up, plank walls, round-top orange door, brass porthole windows, porch, stovepipe."""
    B, rng = K.FB("boathouse", 5), random.Random(5)
    W, D, H = 12.5, 9.5, 7.2
    # stone feet and floor
    for x in (-W / 2 + .6, 0, W / 2 - .6):
        for y in (-D / 2 + .6, D / 2 - .4, D / 2 + 3.6):
            B.tube([(x, y, -5), (x + rng.uniform(-.2, .2), y, 0.9)], [0.62, 0.5], m["post"], 10)
    B.box((0, 1.8, 0.95), (W + 1.4, D + 5.4, 0.42), m["planks"], ch=0.05)
    n = 18
    for i in range(n):                                                          # porch boards
        x = -W / 2 - 0.5 + (W + 1.0) * (i + 0.5) / n
        B.box((x, D / 2 + 2.3, 1.24), ((W + 1.0) / n * 0.93, 4.5 + rng.uniform(-.25, .25), 0.20), m["planks"], (0, rng.uniform(-1.2, 1.2), 0), ch=0.03, jit=0.02)
    # walls: upright boards of two woods, not quite straight
    def wall(p0, p1, holes=()):
        p0, p1 = Vector(p0), Vector(p1)
        L = (p1 - p0).length
        k = int(L / 0.78)
        yaw = math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x))
        for i in range(k):
            s = (i + 0.5) / k
            p = p0.lerp(p1, s)
            top = H + rng.uniform(-.1, .1)
            segs = [(1.1, top)]
            for a, b, z0, z1 in holes:
                if a < s * L < b:
                    segs = [q for q in ((1.1, z0), (z1, top)) if q[1] - q[0] > 0.1]
            for z0, z1 in segs:
                B.box((p.x, p.y, (z0 + z1) / 2), (L / k * 0.97, 0.36 + rng.uniform(0, .1), z1 - z0), m[rng.choice(("wall", "wall", "wall2"))], (0, rng.uniform(-1, 1), yaw), ch=0.04, jit=0.02)
    y0, y1, x0 = -D / 2, D / 2, W / 2
    wall((-x0, y1, 0), (x0, y1, 0), [(W / 2 - 1.55, W / 2 + 1.55, 1.1, 5.9)])
    wall((-x0, y0, 0), (x0, y0, 0))
    wall((-x0, y0, 0), (-x0, y1, 0))
    wall((x0, y0, 0), (x0, y1, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.tube([(sx * x0, sy * y1, 0.6), (sx * x0 + sx * .1, sy * y1, H + 0.3)], [0.46, 0.40], m["post"], 10)
    # door: rounded top, planks, iron bands, round window
    dw, dh = 2.7, 4.5
    pts = [(-dw / 2, 0), (dw / 2, 0)] + [(dw / 2 * math.cos(math.pi * i / 14), dh - dw / 2 + dw / 2 * math.sin(math.pi * i / 14)) for i in range(15)]
    B.add([(x, y1 + 0.06, 1.35 + z) for x, z in pts], [tuple(range(len(pts)))[::-1]], [[(x * 1.0 + 3, z) for x, z in pts][::-1]], m["door"])
    for i in range(17):                                                         # stone arch round the door
        a = math.pi * i / 16
        B.box(((dw / 2 + .32) * math.cos(a), y1 + 0.18, 1.35 + dh - dw / 2 + (dw / 2 + .32) * math.sin(a)), (0.50, 0.62, 0.62), m["rock"], (0, 90 - math.degrees(a), 0), ch=0.10, jit=0.05)
    for s in (-1, 1):
        for i in range(5):
            B.box((s * (dw / 2 + .32), y1 + 0.18, 1.35 + 0.33 + 0.66 * i), (0.62, 0.62, 0.60), m["rock"], ch=0.10, jit=0.05)
    for z in (2.2, 4.0):
        B.box((-0.25, y1 + 0.14, z), (2.0, 0.08, 0.22), m["iron"], ch=0.02)
    B.tube([(1.0, y1 + 0.08, 3.1), (1.0, y1 + 0.30, 3.1), (1.0, y1 + 0.42, 3.1), (1.0, y1 + 0.46, 3.1)], [0.08, 0.08, 0.17, 0.10], m["gold"], 14)

    def ring(c, r, t, mat, k=26, ax="y"):
        B.tube([(c[0] + r * math.cos(TAU * i / k), c[1], c[2] + r * math.sin(TAU * i / k)) for i in range(k + 1)], t, mat, 8)

    def porthole(c, r):
        B.tube([(c[0], c[1] + 0.02, c[2]), (c[0], c[1] + 0.10, c[2])], r, m["window"] if lit else m["dark"], 26, smooth=False)
        ring((c[0], c[1] + 0.14, c[2]), r, 0.16, m["gold"])
        for a in (0, 90):
            q = math.radians(a)
            B.tube([(c[0] - r * math.cos(q), c[1] + 0.13, c[2] - r * math.sin(q)), (c[0] + r * math.cos(q), c[1] + 0.13, c[2] + r * math.sin(q))], 0.06, m["gold"], 6)
        for i in range(8):
            a = TAU * (i + .5) / 8
            B.tube([(c[0] + r * math.cos(a), c[1] + 0.22, c[2] + r * math.sin(a)), (c[0] + r * math.cos(a), c[1] + 0.32, c[2] + r * math.sin(a))], 0.07, m["gold"], 8)
    for sx in (-1, 1):
        porthole((sx * 4.0, y1 + 0.20, 4.3), 1.05)
        B.box((sx * 4.0, y1 + 0.55, 2.72), (2.9, 0.85, 0.62), m["wall2"], ch=0.05)                # flower box
        for i in range(16):
            fx, fz = sx * 4.0 + rng.uniform(-1.3, 1.3), rng.uniform(0.25, 0.75)
            c = Vector((fx, y1 + 0.55 + rng.uniform(-.3, .4), 3.0 + fz))
            B.tube([(fx, c.y, 2.95), c], 0.025, m["fern"], 4)
            fm = m[rng.choice(("petal", "petal2", "petal3"))]
            for j in range(6):
                a = TAU * j / 6
                leaf(B, c, (math.cos(a), 0.5, math.sin(a)), (0, 1, 0.3), 0.26, 0.17, fm, rng.uniform(.3, 1), 0.1)
            leaf(B, (fx, c.y, 3.0), (rng.gauss(0, 1), 0.8, -0.2), (0, 0, 1), 0.7, 0.3, m["fern"], rng.random(), 0.2)
    # the boat: keel up, overlapping planks, both ends pointed and drooping over the walls
    HL, HW, HH = 23.0, 14.6, 6.6
    strakes = 8

    def hull(u, v):
        s = 2 * u - 1                                                           # along the keel (x)
        full = max(0.0, 1 - abs(s) ** 2.3) ** 0.75                                # pointed at bow and stern
        a = math.pi * (v - 0.5)                                                   # -90..90: gunwale, over the keel, gunwale
        q = strakes * 2 * (v if v > 0.5 else 1 - v)
        lap = 1 - q % 1.0 if v not in (0.0, 1.0) else 0.0                          # every plank stands out over the one below
        y = (HW / 2 * full + 0.10) * math.copysign(abs(math.sin(a)) ** 0.75, a) * (1 + 0.012 * lap)
        z = HH * (0.10 + 0.90 * max(0.0, 1 - abs(s) ** 2.8) ** 0.60) * math.cos(a) ** 0.80 + 0.16 * lap
        droop = -2.1 * abs(s) ** 3.0 * (1 - 0.35 * math.cos(a))
        return (s * HL / 2, y, H + 0.10 + z + droop + 0.14 * noise.noise((s * 2.5, y * .25, 3)))
    st = 2.0 / (strakes * 2)
    for v0, v1, mt in ((0.0, st, "stripe"), (st, 1 - st, "hull"), (1 - st, 1.0, "stripe")):
        nv = max(6, round((v1 - v0) * strakes * 12))
        B.grid(lambda u, v, v0=v0, v1=v1: hull(u, v0 + (v1 - v0) * v), 72, nv, m[mt], lambda u, v, v0=v0, v1=v1: ((v0 + (v1 - v0) * v) * 17.0, u * HL), smooth=False, flip=True)
    B.grid(lambda u, v: tuple(Vector(hull(u, v)) + Vector((0, 0, -0.28))), 40, 20, m["wall2"], lambda u, v: (v * 17.0, u * HL))
    for s in (0.0, 1.0):                                                        # gunwales
        B.tube([hull(i / 48, s) for i in range(49)], 0.27, m["wall2"], 8)
    B.tube([Vector(hull(i / 48, 0.5)) + Vector((0, 0, 0.22)) for i in range(49)], 0.34, m["wall2"], 8)          # keel
    for sx in (-1, 1):                                                          # stem posts
        p = Vector(hull(0.5 + sx * 0.5, 0.5))
        B.tube([p + Vector((-sx * 1.6, 0, 1.5)), p + Vector((-sx * 0.3, 0, 0.5)), p + Vector((sx * 0.25, 0, -0.9)), p + Vector((sx * 0.45, 0, -2.0))], [0.3, 0.36, 0.34, 0.24], m["wall2"], 9)
        for i in range(8):                                                      # end walls close the gap under the hull
            y = (i - 3.5) * 1.12
            B.box((sx * (x0 + .02), y, H + 1.2), (0.34, 1.06, 3.0), m["wall"], ch=0.04)
    for i in range(12):                                                         # front and back: short boards up to the hull
        x = (i - 5.5) * 1.03
        for sy in (-1, 1):
            B.box((x, sy * (y1 - 0.02), H + 0.9), (0.98, 0.34, 2.2), m["wall"], ch=0.04)
    text("S.S. NOPE", 1.25, K.flat("sw_name", "#7a3b1e", 0.6, 0.2), parent, Vector(hull(0.60, 0.80)) + Vector((0, 0.34, 0.1)), (52, 180, 180), 0.02)
    # patches, a crooked stovepipe
    p = Vector(hull(0.36, 0.72))
    B.box(p + Vector((0, 0.10, 0.10)), (2.0, 1.6, 0.16), m["wall"], (-32, 3, 6), ch=0.04)
    p = Vector(hull(0.33, 0.55)) + Vector((0, 0, -0.5))
    ir = m["iron"]
    q = [p, p + Vector((0.05, 0, 2.2)), p + Vector((-0.3, 0, 3.2)), p + Vector((-0.9, 0, 4.1)), p + Vector((-0.9, 0, 5.4))]
    B.tube(q, 0.55, ir, 14)
    B.tube([q[-1] + Vector((0, 0, -0.1)), q[-1] + Vector((0, 0, 0.25))], [0.72, 0.72], ir, 14)
    B.tube([q[-1] + Vector((0, 0, 0.75)), q[-1] + Vector((0, 0, 1.25))], [0.98, 0.05], ir, 14)
    for i in range(4):
        a = TAU * i / 4
        B.tube([q[-1] + Vector((.55 * math.cos(a), .55 * math.sin(a), 0.2)), q[-1] + Vector((.7 * math.cos(a), .7 * math.sin(a), 0.8))], 0.05, ir, 5)
    chim = q[-1]
    r2 = random.Random(9)
    for i in range(46):                                                         # grass, flowers and mushrooms growing on the boat
        u, v = r2.uniform(0.10, 0.90), r2.uniform(0.32, 0.70)
        p = Vector(hull(u, v))
        for _ in range(9):
            leaf(B, p + Vector((r2.gauss(0, .3), r2.gauss(0, .3), -0.05)), (r2.gauss(0, .35), r2.gauss(0, .35), 1), (r2.gauss(0, 1), 1, 0), r2.uniform(.5, 1.1), 0.09, m["fern"], r2.random(), 0.1)
    for i, (u, v, s, cap) in enumerate(((0.52, 0.60, 1.0, "cap_r"), (0.57, 0.64, 0.6, "cap_r"), (0.72, 0.62, 0.8, "cap_o"), (0.20, 0.60, 0.7, "cap_p"), (0.86, 0.60, 0.55, "cap_r"))):
        mushroom(B, Vector(hull(u, v)) - Vector((0, 0, 0.1)), 1.0 * s, 0.75 * s, cap, m, 40 + i, (-12, 0))
    for sx in (-1, 1):                                                          # porch posts, rope rail
        B.tube([(sx * 6.1, D / 2 + 4.2, 0.6), (sx * 6.15, D / 2 + 4.2, 4.2)], [0.28, 0.22], m["post"], 9)
        B.tube([(sx * 2.4, D / 2 + 4.2, 0.6), (sx * 2.4, D / 2 + 4.2, 4.0)], [0.26, 0.20], m["post"], 9)
        for z in (3.6, 2.5):
            B.tube([(sx * (2.4 + 3.7 * i / 8), D / 2 + 4.25, z - 0.35 * math.sin(math.pi * i / 8)) for i in range(9)], 0.09, m["rope"], 7)
    for i in range(3):                                                          # steps
        B.box((0, D / 2 + 5.2 + 0.9 * i, 0.85 - 0.42 * i), (4.0, 1.0, 0.24), m["planks"], ch=0.04, jit=0.03)
    K.lantern(B, m, (2.4, D / 2 + 0.95, 6.2), 0.9)
    K.barrel(B, m, (5.2, D / 2 + 1.5, 1.35), 0.8)
    obs = B.build(parent)
    lampo = K.lamp((2.4, D / 2 + 1.4, 5.3), 120.0, "#ffb45a", 0.3, parent)
    return obs, chim, lampo


def sign(m, parent, lines, w=3.6, h=1.5, post=3.6, loc=(0, 0, 0), yaw=0.0, tilt=5.0, size=0.62, color="#5a1d12", arrow=False):
    """Crooked hand-painted wooden sign on a post, facing +y."""
    e = T._empty("sign", bpy.context.scene.collection, parent, loc)
    e.rotation_euler = (0, math.radians(tilt), math.radians(yaw))
    B, r = K.FB("sign", 3), random.Random(len(lines[0]))
    B.tube([(0, 0, -1), (0.05, 0, post + h * 0.4)], [0.24, 0.19], m["post"], 9)
    n = max(2, round(h / 0.62))
    for i in range(n):
        z = post - h / 2 + h * (i + 0.5) / n
        B.box((r.uniform(-.1, .1), 0.26, z), (w + r.uniform(-.25, .25), 0.16, h / n * 0.94), m["wall"], (0, r.uniform(-1.4, 1.4), 0), ch=0.03, jit=0.03)
    for s in (-1, 1):
        for q in (-1, 1):
            B.tube([(q * w * 0.44, 0.33, post + s * h * 0.36), (q * w * 0.44, 0.37, post + s * h * 0.36)], 0.06, m["iron"], 8)
    B.build(e)
    ink = K.flat("sw_ink", color, 0.7, 0.1)
    for i, t in enumerate(lines):
        text(t, size, ink, e, (0, 0.385, post + (len(lines) / 2 - i - 0.5) * size * 1.12 - size * 0.05), depth=0.012)
    return e
