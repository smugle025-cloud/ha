"""metro_plaza: a big sunny modern city around a huge tiled plaza (saved set; metadata in metro_plaza.json).

The plaza (light grey tiles with a darker grid, planters with round trees, benches, street lamps) fills
x/y -40..40 around the origin, open in the middle so crowds and big props fit. Four-lane roads with dashed white
lanes, a yellow centre line, crosswalks and parked/stopped taxis and cars ring the plaza and run between city
blocks. The blocks hold skyscrapers: blue glass towers with window grids, white towers with dark window bands,
red brick mid-rises, grey offices, with rooftop boxes. Far towers fill the horizon. Built for the "golden ticket"
story; shoot aerials with a beat frame {"name": "city", "pos": [0, 0, 0], "size": [160, 160, 20]} and
height "high" (look "aerial"), or stand actors on the plaza (look "day").
"""
import math

import sets as S
from sets import Batch, mat, emit_mat, plane

ROADS = (-258.0, -188.0, -118.0, -48.0, 48.0, 118.0, 188.0, 258.0)
RW = 14.0           # road width
SW = 3.5            # sidewalk width


def _glass(name, color, rough):
    """Reflective tinted glass: dark base, strong clear-coat style specular, a touch of metal for crisp reflections."""
    m = mat(name, color, rough, spec=1.0)
    b = m.node_tree.nodes["Principled BSDF"]
    try:
        b.inputs["Metallic"].default_value = 0.55
        b.inputs["Coat Weight"].default_value = 0.6
        b.inputs["Coat Roughness"].default_value = 0.02
    except KeyError:
        pass
    return m


def _metal(name, color, rough):
    m = mat(name, color, rough, spec=0.6)
    try:
        m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
    except KeyError:
        pass
    return m


def _street_light(B, x, y, yaw, pole, head, glow):
    """Tall curved street light: pole, arm reaching over the road, lamp head."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.box((x, y, 5.0), (0.35, 0.35, 10.0), pole)
    B.box((x, y, 0.4), (0.8, 0.8, 0.8), pole)
    B.box((x + c * 1.6, y + s * 1.6, 10.0), (3.4, 0.25, 0.25), pole, yaw)
    B.box((x + c * 3.2, y + s * 3.2, 9.8), (1.4, 0.6, 0.3), head, yaw)
    B.box((x + c * 3.2, y + s * 3.2, 9.62), (1.1, 0.4, 0.06), glow, yaw)


def _traffic_light(B, x, y, yaw, pole, box_m, red, amber, green):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.box((x, y, 4.0), (0.3, 0.3, 8.0), pole)
    B.box((x + c * 2.2, y + s * 2.2, 7.8), (4.4, 0.22, 0.22), pole, yaw)
    hx, hy = x + c * 4.0, y + s * 4.0
    B.box((hx, hy, 7.0), (0.7, 0.7, 2.0), box_m, yaw)
    for (dz, m) in ((0.6, red), (0.0, amber), (-0.6, green)):
        B.box((hx - s * 0.36, hy + c * 0.36, 7.0 + dz), (0.4, 0.06, 0.4), m, yaw)
        B.box((hx + s * 0.36, hy - c * 0.36, 7.0 + dz), (0.4, 0.06, 0.4), m, yaw)


def _lane_marks(B, white, yellow, c, a0, a1, along_x):
    """Markings on a road whose centre line is at `c`, running from a0 to a1 (along x or along y)."""
    L = a1 - a0
    mid = (a0 + a1) / 2
    for off in (-0.25, 0.25):                                  # double yellow centre line
        B.box((mid, c + off, 0.04) if along_x else (c + off, mid, 0.04),
              (L, 0.22, 0.06) if along_x else (0.22, L, 0.06), yellow)
    k = a0 + 2.0
    while k < a1 - 2.0:                                        # dashed white lane lines
        for off in (-RW / 4, RW / 4):
            B.box((k, c + off, 0.04) if along_x else (c + off, k, 0.04),
                  (3.0, 0.25, 0.06) if along_x else (0.25, 3.0, 0.06), white)
        k += 7.0


def _crosswalk(B, white, x, y, along_x):
    for i in range(-5, 6):
        o = i * 1.25
        B.box((x + o, y, 0.045) if along_x else (x, y + o, 0.045),
              (0.7, 5.0, 0.07) if along_x else (5.0, 0.7, 0.07), white)


def _car(B, rng, x, y, yaw, body, glass, tire):
    L, W = 5.2, 2.4
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    B.box((x, y, 0.95), (L, W, 1.1), body, yaw)
    B.box((x - 0.3 * c, y - 0.3 * s, 1.95), (2.9, W - 0.25, 0.9), glass, yaw)
    B.box((x - 0.3 * c, y - 0.3 * s, 2.45), (2.7, W - 0.35, 0.12), body, yaw)
    for (dx, dy) in ((1.7, 1.15), (1.7, -1.15), (-1.7, 1.15), (-1.7, -1.15)):
        B.box((x + dx * c - dy * s, y + dx * s + dy * c, 0.45), (1.1, 0.35, 0.9), tire, yaw)


def _tree(B, x, y, s, leaf, leaf2, trunk, rng):
    """Leafy round street tree: a tapered trunk and a cluster of rounded many-sided blobs."""
    B.cone((x, y, 0), 0.45 * s, 0.3 * s, 4.2 * s, trunk, 8)
    for (dx, dy, dz, r) in ((0, 0, 4.6, 2.6), (1.3, 0.6, 4.2, 1.8), (-1.2, -0.8, 4.4, 1.9), (0.4, -1.3, 5.6, 1.7),
                            (-0.5, 1.1, 5.9, 1.6), (0.1, 0.1, 6.6, 1.5)):
        m = leaf if rng.random() < 0.55 else leaf2
        cx, cy, cz, rr = x + dx * s, y + dy * s, dz * s, r * s * rng.uniform(0.9, 1.1)
        rot = rng.uniform(0, 1)
        B.cone((cx, cy, cz), rr * 0.75, rr, rr * 0.55, m, 10, rot)          # lower half of a rounded blob
        B.cone((cx, cy, cz + rr * 0.55), rr, rr * 0.7, rr * 0.45, m, 10, rot)
        B.cone((cx, cy, cz + rr), rr * 0.7, 0.0, rr * 0.35, m, 10, rot)


def _glass_tower(B, cx, cy, w, d, h, glass, frame, cap, mullion=True):
    B.box((cx, cy, h / 2), (w, d, h), glass)
    B.box((cx, cy, h + 0.6), (w + 0.6, d + 0.6, 1.2), cap)          # roof edge
    B.box((cx, cy, 0.9), (w + 0.4, d + 0.4, 1.8), frame)              # lobby base
    if not mullion:
        return
    z = 4.0
    while z < h - 0.5:                                                # horizontal floor bands
        B.box((cx, cy, z), (w + 0.16, d + 0.16, 0.35), frame)
        z += 3.6
    for side in (-1, 1):                                              # vertical mullions
        n = max(2, int(w / 3.2))
        for i in range(1, n):
            x = cx - w / 2 + i * w / n
            B.box((x, cy + side * d / 2, h / 2), (0.22, 0.2, h), frame)
        n = max(2, int(d / 3.2))
        for i in range(1, n):
            y = cy - d / 2 + i * d / n
            B.box((cx + side * w / 2, y, h / 2), (0.2, 0.22, h), frame)
    for (dx, dy) in ((-w / 2, -d / 2), (w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2)):
        B.box((cx + dx, cy + dy, h / 2), (0.6, 0.6, h), frame)        # corner posts


def _band_tower(B, cx, cy, w, d, h, wall, band, cap):
    """White/grey tower with dark ribbon windows."""
    B.box((cx, cy, h / 2), (w, d, h), wall)
    z = 3.0
    while z < h - 1.0:
        B.box((cx, cy, z), (w + 0.12, d + 0.12, 1.5), band)
        z += 3.4
    B.box((cx, cy, h + 0.5), (w + 0.5, d + 0.5, 1.0), cap)


def _brick_block(B, rng, cx, cy, w, d, h, brick, win, trim):
    B.box((cx, cy, h / 2), (w, d, h), brick)
    B.box((cx, cy, h + 0.4), (w + 0.6, d + 0.6, 0.8), trim)
    z = 3.0
    while z < h - 1.5:
        for side in (-1, 1):
            n = max(2, int(w / 3.0))
            for i in range(n):
                x = cx - w / 2 + (i + 0.5) * w / n
                B.box((x, cy + side * (d / 2 + 0.02), z), (1.3, 0.12, 1.8), win)
            n = max(2, int(d / 3.0))
            for i in range(n):
                y = cy - d / 2 + (i + 0.5) * d / n
                B.box((cx + side * (w / 2 + 0.02), y, z), (0.12, 1.3, 1.8), win)
        z += 3.4


def _rooftop(B, rng, cx, cy, w, d, h, box_m):
    for _ in range(rng.randint(1, 3)):
        bw, bd = rng.uniform(2, w * 0.4), rng.uniform(2, d * 0.4)
        B.box((cx + rng.uniform(-w / 4, w / 4), cy + rng.uniform(-d / 4, d / 4), h + 1.2 + 1.0),
              (bw, bd, 2.0), box_m)


def build(rng, lk):
    lights = bool(lk.get("night")) and not lk.get("lights_out")
    asphalt = S.asphalt_mat("mp_asphalt")
    side = S.concrete_mat("mp_walk", tint="#d6d3da")
    tile = S.concrete_mat("mp_tile", tint="#b9bcc4")
    grid = mat("mp_grid", "#6b7280", 0.8)
    white = mat("mp_white", "#f4f4f4", 0.6)
    yellow = mat("mp_yellow", "#f2c230", 0.6)
    glass = _glass("mp_glass", "#2f6fbf", 0.03)                      # mirror-like curtain walls: they reflect
    glass2 = _glass("mp_glass2", "#4b8fd6", 0.05)                    # the sky and the towers around them
    glass3 = _glass("mp_glass3", "#1d4a7a", 0.02)
    glass4 = _glass("mp_glass4", "#3a5f6e", 0.04)                    # green-grey tint
    frame = _metal("mp_frame", "#c9d1da", 0.3)
    frame2 = _metal("mp_frame2", "#2b3442", 0.35)
    wall_w = mat("mp_wallw", "#eef0f2", 0.55)
    wall_g = mat("mp_wallg", "#a9b0bb", 0.6)
    band = _glass("mp_band", "#1b2f47", 0.03)
    brick = S._brick_mat("mp_brick", c1="#a55444", c2="#8e4637", mortar="#c9b8b0", scale=1.3)
    brick2 = mat("mp_brick2", "#7a4436", 0.85)
    win = emit_mat("mp_winlit", "#ffd98a", 3.0) if lights else _glass("mp_win", "#24364d", 0.05)
    trim = mat("mp_trim", "#d9cfc4", 0.7)
    roofbox = mat("mp_roofbox", "#8c939e", 0.7)
    leaf = mat("mp_leaf", "#3f8a2e", 0.8)
    leaf2 = mat("mp_leaf2", "#5aa33c", 0.8)
    trunk = mat("mp_trunk", "#6b4a2f", 0.9)
    planter = mat("mp_planter", "#7d8592", 0.7)
    soil = mat("mp_soil", "#4a3628", 0.95)
    bench = mat("mp_bench", "#9a6a3f", 0.7)
    pole = mat("mp_pole", "#39414d", 0.5)
    lamp = emit_mat("mp_lamp", "#fff2c8", 4.0 if lights else 0.6)
    taxi = mat("mp_taxi", "#f5c518", 0.35, spec=0.6)
    car_cols = [mat("mp_car%d" % i, c, 0.3, spec=0.6)
                for i, c in enumerate(("#d9dde3", "#2b2f36", "#c0392b", "#2e6fd1", "#7f8c8d"))]
    cglass = mat("mp_cglass", "#1d2633", 0.05, spec=1.0)
    tire = mat("mp_tire", "#1a1a1a", 0.9)

    plane("mp_ground", -3000, -3000, 3000, 3000, -0.02, asphalt)
    G = Batch("mp_ground_parts")
    P = Batch("mp_plaza")
    # ---- the plaza: tiles with a grid, raised a little
    P.box((0, 0, 0.12), (82.0, 82.0, 0.24), tile)
    for k in range(-40, 41, 8):
        P.box((k, 0, 0.25), (0.4, 82.0, 0.03), grid)
        P.box((0, k, 0.25), (82.0, 0.4, 0.03), grid)
    P.box((0, 0, 0.26), (30.0, 30.0, 0.02), S.concrete_mat("mp_tile2", tint="#a7acb5"))   # centre square
    for (x, y) in ((-34, -34), (34, -34), (-34, 34), (34, 34), (-34, 0), (34, 0), (0, -34), (0, 34),
                   (-18, -34), (18, -34), (-18, 34), (18, 34), (-34, -18), (-34, 18), (34, -18), (34, 18)):
        P.box((x, y, 0.8), (5.0, 5.0, 1.2), planter)
        P.box((x, y, 1.42), (4.3, 4.3, 0.1), soil)
        _tree(P, x, y + 0.0, 1.1, leaf, leaf2, trunk, rng)
    for (x, y, yaw) in ((-26, -30, 0), (26, -30, 0), (-26, 30, 0), (26, 30, 0), (-30, -10, 90), (30, 10, 90)):
        P.box((x, y, 0.75), (4.0, 1.2, 0.25), bench, yaw)
        P.box((x, y, 0.4), (3.6, 0.9, 0.5), pole, yaw)
    lamps = [(-22, -22), (22, -22), (-22, 22), (22, 22), (-40, -40), (40, -40), (-40, 40), (40, 40)]
    for (x, y) in lamps:
        P.box((x, y, 4.0), (0.35, 0.35, 8.0), pole)
        P.box((x, y, 8.2), (1.2, 1.2, 0.5), lamp)
    P.build()

    # ---- roads: sidewalks on every block, markings, crosswalks
    edges = [-330.0] + list(ROADS) + [330.0]
    ivals = [(edges[i] + (RW / 2 if i else 0), edges[i + 1] - (RW / 2 if i + 1 < len(edges) - 1 else 0))
             for i in range(len(edges) - 1)]
    B = Batch("mp_city")
    for c in ROADS:
        for (a0, a1) in ivals:
            _lane_marks(G, white, yellow, c, a0, a1, True)
            _lane_marks(G, white, yellow, c, a0, a1, False)
        for c2 in ROADS:
            _crosswalk(G, white, c2, c - RW / 2 - 3.0, True)
            _crosswalk(G, white, c - RW / 2 - 3.0, c2, False)
    for (x0, x1) in ivals:
        for (y0, y1) in ivals:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            w, d = x1 - x0, y1 - y0
            if abs(cx) < 45 and abs(cy) < 45:
                G.box((cx, cy, 0.1), (w, d, 0.2), side)             # sidewalk ring round the plaza
                continue
            far = max(abs(cx), abs(cy)) > 230
            G.box((cx, cy, 0.15), (w, d, 0.3), side)
            # lots: split the block into 2x2 (or 1x2) buildings with a sidewalk margin
            nx = 2 if w > 40 else 1
            ny = 2 if d > 40 else 1
            for i in range(nx):
                for j in range(ny):
                    lx0 = x0 + SW + i * (w - 2 * SW) / nx
                    ly0 = y0 + SW + j * (d - 2 * SW) / ny
                    lw, ld = (w - 2 * SW) / nx - 2.0, (d - 2 * SW) / ny - 2.0
                    bx, by = lx0 + 1.0 + lw / 2, ly0 + 1.0 + ld / 2
                    ring = max(abs(bx), abs(by))
                    r = rng.random()
                    tall = 0.45 if ring < 100 else (0.8 if ring < 160 else 1.15)   # low near the plaza: drones see in
                    bw, bd = lw * rng.uniform(0.75, 1.0), ld * rng.uniform(0.75, 1.0)
                    if r < 0.45:
                        h = rng.uniform(60, 190) * tall
                        g = (glass, glass2, glass3, glass4)[rng.randint(0, 3)]
                        _glass_tower(B, bx, by, bw, bd, h, g, frame if rng.random() < 0.6 else frame2, frame2,
                                     mullion=not far)
                        if rng.random() < 0.4:                  # setback crown
                            _glass_tower(B, bx, by, bw * 0.6, bd * 0.6, h + rng.uniform(12, 30), g, frame, frame2,
                                         mullion=not far)
                    elif r < 0.7:
                        h = rng.uniform(40, 120) * tall
                        _band_tower(B, bx, by, bw, bd, h, wall_w if rng.random() < 0.6 else wall_g, band, frame2)
                    elif r < 0.88:
                        h = rng.uniform(14, 34)
                        _brick_block(B, rng, bx, by, bw, bd, h, brick if not far else brick2, win, trim)
                    else:
                        h = rng.uniform(20, 50)
                        _band_tower(B, bx, by, bw, bd, h, wall_g, band, frame2)
                    _rooftop(B, rng, bx, by, bw, bd, h, roofbox)
            if not far and rng.random() < 0.8:                    # street trees on the sidewalks
                for k in range(3):
                    _tree(B, x0 + 1.8, y0 + (k + 1) * d / 4, 0.9, leaf, leaf2, trunk, rng)
    # ---- street furniture: street lights along the near roads, traffic lights at the near crossings
    head = _metal("mp_lhead", "#3b4350", 0.4)
    glow = emit_mat("mp_lglow", "#fff4d6", 5.0 if lights else 1.5)
    tbox = mat("mp_tbox", "#1f2329", 0.5)
    tred, tamb = emit_mat("mp_tred", "#ff3b30", 4.0), mat("mp_tamb", "#5a4a1a", 0.4)
    tgrn = mat("mp_tgrn", "#1d3b22", 0.4)
    for c in ROADS:
        if abs(c) > 130:
            continue
        for k in range(-120, 121, 22):
            if any(abs(k - r) < 10 for r in ROADS):
                continue
            off = RW / 2 + 1.2
            _street_light(B, k, c - off, 90, pole, head, glow)
            _street_light(B, k + 11, c + off, -90, pole, head, glow)
            _street_light(B, c - off, k + 11, 0, pole, head, glow)
            _street_light(B, c + off, k, 180, pole, head, glow)
        for c2 in ROADS:
            if abs(c2) > 130:
                continue
            o = RW / 2 + 1.0
            _traffic_light(B, c - o, c2 - o, 0, pole, tbox, tred, tamb, tgrn)
            _traffic_light(B, c + o, c2 + o, 180, pole, tbox, tred, tamb, tgrn)
    # ---- far skyline ring
    for k in range(70):
        a = 2 * math.pi * k / 70 + rng.uniform(-0.03, 0.03)
        r = rng.uniform(360, 520)
        w = rng.uniform(25, 50)
        h = rng.uniform(80, 260)
        g = (glass, glass2, wall_g)[rng.randint(0, 2)]
        B.box((r * math.cos(a), r * math.sin(a), h / 2), (w, w * rng.uniform(0.7, 1.2), h), g, math.degrees(a))
    # ---- traffic: taxis and cars stopped in the lanes
    for c in ROADS:
        for (a0, a1) in ivals:
            for _ in range(2 if abs(c) < 130 else 1):
                t = rng.uniform(a0 + 6, a1 - 6)
                lane = rng.choice((-RW / 4 - 1.7, -RW / 4 + 1.7, RW / 4 - 1.7, RW / 4 + 1.7))
                body = taxi if rng.random() < 0.45 else rng.choice(car_cols)
                if rng.random() < 0.5:
                    _car(B, rng, t, c + lane, 0 if lane > 0 else 180, body, cglass, tire)
                else:
                    _car(B, rng, c + lane, t, 90 if lane < 0 else -90, body, cglass, tire)
    G.build(shadows=False)
    B.build()
    try:
        import bpy
        if lights:
            for (x, y) in lamps:
                L = bpy.data.lights.new("mp_lamp", "POINT")
                L.energy = 800.0
                L.color = (1.0, 0.9, 0.7)
                ob = bpy.data.objects.new("mp_lamp", L)
                bpy.context.scene.collection.objects.link(ob)
                ob.location = (x, y, 7.6)
    except Exception:
        pass
