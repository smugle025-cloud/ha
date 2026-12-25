"""bog_swamp: a sunny fairy-tale swamp: giant mossy trees, still green water with lily pads, glowing mushrooms, sunbeams, and
Bogg the troll's crooked hut under an upside-down boat. Characters stand on the mossy bank around y 0 (x -13..13, y -6..9);
the water starts at y -9, a plank walk leads to the hut at (4, -25). Look "film_swamp". The hut hangs on the empty
"bog_house" (the prop house_sink moves it). Look keys: "house": False leaves it out, "signs": False takes the two signs away,
"sunk": start height of the hut. Built for "Too Ugly? Boing!"."""
import math
import random

import bpy
from mathutils import Vector, noise

import filmkit as K
import sets as S
import swampkit as W
import toonkit as T

WATER = -0.62
HX, HY = 4.0, -26.0                                              # the hut
ISLES = [(HX, HY - 2, 11.0, 1.2), (-18, -23, 7.5, 2.0), (28, -21, 8.0, 2.2), (-30, -40, 12, 2.5), (-6, -52, 13, 2.4), (30, -52, 14, 2.8), (52, -34, 12, 2.6), (-54, -26, 13, 2.8),
         (8, -84, 18, 3.0), (-36, -84, 20, 3.0), (52, -86, 20, 3.0)]


def ground(x, y):
    n = noise.noise((x * 0.10, y * 0.10, 4.0))
    bank = T.smooth(-9.6, -6.0, y + 1.8 * noise.noise((x * 0.16, 1.7, 0.0)) + 0.020 * x * x * (1 if x < 0 else 0.4) * (abs(x) < 16))
    h = -3.0 + 3.0 * bank
    for ix, iy, r, hh in ISLES:
        d = math.hypot(x - ix, (y - iy) * 1.15) / r * (1 + 0.22 * noise.noise((x * 0.13 + ix, y * 0.13, 0.5)))
        h = max(h, -3.0 + (3.0 + hh * 0.45) * T.smooth(1.0, 0.55, d) + hh * 0.45 * T.smooth(0.5, 0.0, d))
    side = T.smooth(13.0, 24.0, abs(x)) * T.smooth(-9, -4, y)
    h += side * (1.9 + 1.2 * n) + (0.16 * n + 0.05 * noise.noise((x * 0.5, y * 0.5, 9.0))) * (1 if y > -8 else 0.8)
    h += 0.05 * max(0.0, y - 12)
    return h


def build(rng, lk):
    m = W.mats()
    rng = random.Random(21)
    K.terrain("sw_ground", ground, -78, -110, 78, 40, 1.1, m["ground"])
    # a worn muddy path across the bank and down to the plank walk
    def path(u, v):
        x = 3.4 - 1.3 * math.sin(u * 3) + (v - 0.5) * (4.8 + 1.0 * noise.noise((u * 6, 3, 1)))
        y = 13 - 21.5 * u
        return (x, y, ground(x, y) + 0.05 - 0.22 * abs(2 * v - 1) ** 3 + 0.05 * noise.noise((x, y, 5)))
    B = K.FB("sw_path")
    B.grid(path, 50, 12, m["path"], flip=True)
    B.build()
    me = bpy.data.meshes.new("water")
    me.from_pydata([(-260, -300, WATER), (260, -300, WATER), (260, -4, WATER), (-260, -4, WATER)], [], [(0, 1, 2, 3)])
    me.materials.append(m["water"])
    S._link(bpy.data.objects.new("water", me))

    # ---- giant trees
    big = [W.tree_mesh(3, 52, 3.4, m, "leaf", 40, 34), W.tree_mesh(8, 46, 3.0, m, "leaf2", 38, 34), W.tree_mesh(14, 58, 3.8, m, "leaf", 44, 30)]
    far = [W.tree_mesh(31, 50, 2.6, m, "leaf2", 30, 14, dense=110, sides=26, vines=2), W.tree_mesh(32, 44, 2.3, m, "leaf", 28, 14, dense=110, sides=26, vines=2)]

    def put(ms, x, y, s, yaw, z=None):
        for me_ in ms:
            o = S._link(bpy.data.objects.new("swtree", me_))
            o.location, o.rotation_euler, o.scale = (x, y, (ground(x, y) if z is None else z) - 0.3), (0, 0, math.radians(yaw)), (s,) * 3
    put(big[0], -19, -23, 0.95, 40)
    put(big[2], 28.5, -21, 0.92, 200)
    put(big[1], -23, 1, 0.80, 100)
    put(big[1], 25, 3, 0.78, 260)
    put(big[0], -31, -41, 1.0, 150)
    put(big[2], -5, -54, 0.9, 10)
    put(big[1], 31, -53, 1.05, 80)
    put(big[0], 53, -35, 1.0, 230)
    put(big[2], -55, -27, 0.95, 300)
    r2 = random.Random(5)
    spots = [(8, -86), (-20, -80), (-40, -86), (24, -82), (50, -88), (-62, -70), (70, -72), (-80, -48), (82, -50), (-8, -104), (36, -108), (-34, -110), (62, -110), (-66, -108), (14, -122), (-50, -128), (48, -130), (-14, -134), (-90, -90), (92, -92),
             (-46, 34), (46, 36), (-14, 52), (18, 54), (-34, 60), (40, 64), (0, 70), (-64, 20), (66, 22), (-70, 50), (72, 54)]
    for x, y in spots:
        put(r2.choice(far), x, y, r2.uniform(0.85, 1.25), r2.uniform(0, 360), None if abs(x) < 70 and -108 < y < 38 else -1.5)

    # ---- plants
    def scatter(ms, pts, s, zoff=0.0, tilt=0.05):
        for x, y in pts:
            z, yaw, k = ground(x, y) + zoff, r2.uniform(0, W.TAU), r2.uniform(*s)
            for me_ in r2.choice(ms):
                o = S._link(bpy.data.objects.new("plant", me_))
                o.location, o.rotation_euler, o.scale = (x, y, z), (r2.gauss(0, tilt), r2.gauss(0, tilt), yaw), (k,) * 3

    def on_path(x, y):
        return abs(x - (3.4 - 1.3 * math.sin(max(0, min(1, (13 - y) / 21.5)) * 3))) < 3.2 and y > -10

    def stage(x, y):
        return abs(x) < 12.5 and -5.0 < y < 30
    grass = [K.grass_mesh(s, m["fern"], 60, 1.0, 1.1) for s in (1, 2, 3, 4)]
    for ms in grass:                                                       # a colour for every blade
        for me_ in ms:
            uv = me_.uv_layers[0].data
            i = 0
            for p in me_.polygons:
                c = (hash((p.index // 3) * 7919) % 100) / 100
                for li in p.loop_indices:
                    uv[li].uv = (c, 0.5)
    pts = []
    for _ in range(9000):
        x, y = r2.uniform(-60, 60), r2.uniform(-72, 24)
        if ground(x, y) < WATER + 0.25 or on_path(x, y) or math.hypot(x - HX, y - HY) < 7.5:
            continue
        near = stage(x, y)
        if r2.random() > (0.30 if near else 0.55) or noise.noise((x * .17, y * .17, 2)) < (0.02 if near else -0.25):
            continue
        pts.append((x, y))
    scatter(grass, [p for p in pts if not stage(*p)][:1500], (0.8, 1.6))
    scatter(grass, [p for p in pts if stage(*p)][:120], (0.35, 0.6))
    clover = [W.clover_mesh(s, m) for s in (1, 2, 3, 4)]
    scatter(clover, [(x, y) for x, y in ((r2.uniform(-15, 15), r2.uniform(-7, 15)) for _ in range(420)) if not on_path(x, y) and noise.noise((x * .3, y * .3, 31)) > -0.12][:230], (0.7, 1.3))
    ferns = [W.fern_mesh(s, m) for s in (1, 2, 3)]
    fp = [(x, y) for x, y in ((r2.uniform(-62, 62), r2.uniform(-70, 20)) for _ in range(2600)) if ground(x, y) > WATER + 0.4 and not stage(x, y) and not on_path(x, y) and math.hypot(x - HX, y - HY) > 8.5 and noise.noise((x * .12, y * .12, 7)) > 0.02]
    scatter(ferns, fp[:230], (0.8, 1.7))
    scatter(ferns, [(-12.8, -5.4), (-11.4, -6.6), (12.6, -5.6), (14, -3), (-14.2, -1), (15.5, 2.5), (-15.5, 4)], (0.9, 1.4))
    reeds = [W.reed_mesh(s, m) for s in (1, 2, 3)]
    rp = [(x, y) for x, y in ((r2.uniform(-60, 60), r2.uniform(-80, -6)) for _ in range(5000)) if -2.0 < ground(x, y) < WATER + 0.25 and not (abs(x - 3) < 7 and y > HY) and noise.noise((x * .10, y * .10, 12)) > 0.06]
    rp = [(x, y) for x, y in rp if not (-15 < x < 20 and y > -22)]
    scatter(reeds, rp[:130], (0.8, 1.35), 0.0, 0.03)
    scatter(reeds, [(-11.8, -8.6), (-13.4, -9.4), (13.4, -9.4), (15.2, -8.8), (-9.9, -20.5), (13.5, -20)], (0.85, 1.15), 0.0, 0.03)
    flw = [W.flower_mesh(s, m, f) for s, f in ((1, "petal2"), (2, "petal3"), (3, "petal"))]
    scatter(flw, [(x, y) for x, y in ((r2.uniform(-40, 40), r2.uniform(-60, 14)) for _ in range(900)) if ground(x, y) > WATER + 0.5 and not (abs(x) < 9 and -4.5 < y < 30) and not on_path(x, y) and math.hypot(x - HX, y - HY) > 8][:120], (0.7, 1.2))

    # ---- lily pads on the water
    pads = [W.pad_mesh(s, m, 1.0) for s in range(1, 6)] + [W.pad_mesh(11, m, 1.0, "petal"), W.pad_mesh(12, m, 1.1, "petal3")]
    done = []
    for _ in range(7000):
        x, y = r2.uniform(-55, 55), r2.uniform(-78, -8)
        s = r2.uniform(0.55, 1.6)
        if ground(x, y) > WATER - 0.35 or noise.noise((x * .09, y * .09, 21)) < -0.02 or any((x - a) ** 2 + (y - b) ** 2 < (s + c) ** 2 * 0.95 for a, b, c in done) or (abs(x - 3.2) < 2.6 and y > HY):
            continue
        done.append((x, y, s))
        for me_ in (r2.choice(pads[:5]) if r2.random() < 0.80 else r2.choice(pads[5:])):
            o = S._link(bpy.data.objects.new("pad", me_))
            o.location, o.rotation_euler, o.scale = (x, y, WATER + 0.01), (0, 0, r2.uniform(0, W.TAU)), (s,) * 3
        if len(done) > 300:
            break

    # ---- mushrooms, rocks, logs
    B = K.FB("sw_bits", 3)
    for i, (x, y, s, c) in enumerate(((-9.6, -4.6, 1.5, "cap_r"), (10.6, -5.2, 1.25, "cap_o"), (-13.5, -8.0, 1.7, "cap_p"), (16.5, -7.5, 1.9, "cap_r"), (-16.5, 3.0, 1.4, "cap_o"), (17.5, 4.5, 1.6, "cap_b"),
                                      (-14.0, -15.2, 2.4, "cap_b"), (22.0, -13.6, 2.6, "cap_o"), (-24, -20, 2.8, "cap_r"), (13.4, -21.5, 1.5, "cap_b"), (-6.4, -22.5, 1.6, "cap_o"), (34, -28, 3.0, "cap_p"), (-25, -36, 3.2, "cap_b"), (0, -48, 3.2, "cap_b"), (24, -46, 3.4, "cap_r"))):
        W.mushroom_group(B, (x, y, 0), s, c, m, 60 + i, 5, lambda a, b: ground(a, b) - 0.05)
    W.log(B, m, (-12.5, -11.0, -0.8), (-3.0, -14.0, -0.55), 0.85, 3)
    W.log(B, m, (13.5, -13.0, -0.7), (20.5, -9.0, -0.1), 1.0, 4)
    W.log(B, m, (-20.0, 7.0, 1.2), (-13.5, 9.5, 0.9), 0.9, 6)
    for i, (x, y, s, c) in enumerate(((-9.5, -11.9, 0.55, "cap_o"), (-6.5, -12.9, 0.45, "cap_o"), (16.5, -11.2, 0.7, "cap_p"))):
        W.mushroom_group(B, (x, y, 0.05), s, c, m, 90 + i, 3)
    if lk.get("house", True):                                               # plank walk to the hut
        for i in range(17):
            y = -7.2 - 0.86 * i
            x = 3.0 + 1.0 * i / 16 + 0.15 * math.sin(i)
            B.box((x, y, 0.12 + 0.03 * math.sin(i * 2)), (3.6 + 0.3 * math.sin(i * 3), 0.76, 0.18), m["planks"], (0, 2 * math.sin(i * 1.7), 2.5 * math.sin(i * 2.3)), ch=0.03, jit=0.03)
            if i % 4 == 1:
                for s in (-1, 1):
                    B.tube([(x + s * 1.7, y, -3), (x + s * 1.72, y, 1.6)], [0.22, 0.17], m["bark"], 8)
        for s in (-1, 1):
            B.tube([(3.0 + 1.0 * i / 16 + s * 1.72, -7.2 - 0.86 * i, 1.35 - 0.3 * abs(math.sin((i - 1) * math.pi / 4))) for i in range(1, 17)], 0.07, m["rope"], 6)
    B.build()
    rocks = [K.rock_mesh(s, m["rock"]) for s in (1, 2, 3)]
    rs = [(x, y, ground(x, y) - 0.1) for x, y in ((r2.uniform(-60, 60), r2.uniform(-70, 16)) for _ in range(500)) if not stage(x, y) and not on_path(x, y) and ground(x, y) > -2.0 and math.hypot(x - HX, y - HY) > 8][:70]
    K.scatter(rocks, rs + [(-11.0, -8.2, -0.6), (9.2, -8.0, -0.4), (-2.6, -8.6, -0.7), (8.0, -9.4, -0.8)], r2, (0.6, 1.9))

    # ---- the hut
    if lk.get("house", True):
        e = T._empty("bog_house", bpy.context.scene.collection, None, (HX, HY, 0.75 + float(lk.get("sunk", 0))))
        e.rotation_euler = (0, math.radians(2.0), math.radians(4))
        obs, chim, lamp = W.boat_house(m, e)
        e["chim"] = tuple(chim)
    if lk.get("house", True) and lk.get("signs", True):
        se = T._empty("bog_signs", bpy.context.scene.collection, None, (0, 0, 0))
        W.sign(m, se, ["GO AWAY"], 4.2, 1.35, 3.0, (8.6, -5.2, ground(8.6, -5.2)), -14, 5, 0.78)
        W.sign(m, se, ["NO", "NEIGHBORS"], 4.4, 2.1, 3.2, (-3.0, -6.4, ground(-3.0, -6.4)), 10, -4, 0.72)

    # ---- light: sunbeams, haze, floating pollen
    W.shafts([(-9, -16, -1), (-3, -30, -1), (12, -17, -1), (18, -34, -1), (-21, -33, -1), (4, -46, -1), (34, -44, -1), (-34, -56, -1)], lk.get("shaft", "#fff0b0"), lk.get("shaft_gain", 0.5), 7.0, 62, (20, 0))
    k = lk.get("mist_card") or {}
    K.mist_cards(rng, [(-22, -34, WATER), (22, -38, WATER), (0, -62, WATER), (-44, -70, WATER), (44, -70, WATER)], k.get("color", "#d7e6a8"), k.get("strength", 0.6), 70, 13, k.get("alpha", 0.4), 0.2)
    W.motes(260, (56, 36, 15), (0, -17, 0.3), "#fff2b0", 2.6)
