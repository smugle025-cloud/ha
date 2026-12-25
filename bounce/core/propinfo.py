"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "big_sword":    dict(size=(0.8, 0.5, 5.1), hand=True, grip=(0.0, -0.55, -1.7)),
    "light_bow":    dict(size=(1.6, 0.3, 4.0), hand=True, grip=(0.0, -1.9, -1.7)),
    "light_arrow":  dict(size=(0.8, 8.0, 1.0)),
    "sea_fruit":    dict(size=(1.1, 1.1, 1.4), hand=True),
    "fireball":     dict(size=(1.7, 1.7, 1.8), hand=True),
    "gold_sack":    dict(size=(1.2, 1.2, 1.6), hand=True),
    "fruit_table":  dict(size=(4.4, 2.6, 4.4)),
    "fish":         dict(size=(0.6, 1.8, 0.9)),
    "bubble":       dict(size=(2.0, 2.0, 2.0)),
    "pirate_ship":  dict(size=(11.0, 38.0, 30.0)),
    "clock_tower":  dict(size=(13.0, 13.0, 56.0)),
    "tower_bell":   dict(size=(4.4, 4.4, 3.8)),
    "porch_glow":   dict(size=(1.5, 1.5, 1.5)),
    "dark_eyes":    dict(size=(1.2, 0.2, 0.4)),
    "golden_ticket": dict(size=(6.0, 0.3, 3.0)),
    "sky_portal":   dict(size=(80.0, 80.0, 3.0)),
    "wish_ticket":  dict(size=(1.4, 0.08, 0.7), hand=True),
    "hollow":       dict(size=(16.0, 10.0, 46.0)),
    "glow_lamp":    dict(size=(0.1, 0.1, 0.1)),
    "room_door":    dict(size=(3.9, 0.4, 7.2)),
    "film_lantern": dict(size=(1.0, 1.0, 1.5), hand=True, hold_rot=(-90.0, 0.0, 0.0), grip=(0.0, 0.0, -1.95)),
    "coat_tree":    dict(size=(9.0, 5.0, 12.5)),
    "root_hand":    dict(size=(5.0, 1.5, 3.0)),
    "match_stick":  dict(size=(0.2, 0.2, 1.3), hand=True),
    # "That's Not Santa" (render/xmasprops.py); effects and moving things have no size: they never block a shot
    "toon":         dict(size=(2.0, 1.2, 5.0)),
    "pup":          dict(size=(1.3, 2.0, 2.4)),
    "van":          dict(size=(11.0, 4.8, 6.0)),
    "snowball":     dict(size=(0.1, 0.1, 0.1), seen=(7.0, 0)),
    "cannon":       dict(size=(2.4, 4.0, 2.6)),
    "chandelier":   dict(size=(0.1, 0.1, 0.1), seen=(6, -6)),
    "rug":          dict(size=(7.4, 5.4, 0.6)),
    "front_doors":  dict(size=(5.4, 0.3, 7.6)),
    "hearth":       dict(size=(0.1, 0.1, 0.1), seen=(4, 1.5)),
    "snow_pile":    dict(size=(0.1, 0.1, 0.1), seen=(6, 0.5)),
    "drift":        dict(size=(0.1, 0.1, 0.1), seen=(12, 3)),
    "prints":       dict(size=(0.1, 0.1, 0.1), seen=(5, 0.1)),
    "boots":        dict(size=(0.1, 0.1, 0.1), seen=(4, 2.2)),
    "ns_eyes":      dict(size=(0.1, 0.1, 0.1)),
    "glove":        dict(size=(0.1, 0.1, 0.1), seen=(2, 0)),
    "roof_thing":   dict(size=(0.1, 0.1, 0.1), seen=(9, 6)),
    "puffs":        dict(size=(0.1, 0.1, 0.1), seen=(3, 1)),
    "poster":       dict(size=(2.4, 0.1, 3.2)),
    # "Too Ugly? Boing!" (render/swampprops.py)
    "mirror":       dict(size=(4.6, 1.0, 7.6)),
    "boing":        dict(size=(4.2, 4.2, 1.2)),
    "frog":         dict(size=(1.4, 1.4, 2.0)),
    "tub":          dict(size=(6.4, 3.6, 2.4)),
    "splat":        dict(size=(0.1, 0.1, 0.1), seen=(6, 3)),
    "pan":          dict(size=(2.4, 0.4, 2.4)),
    "towels":       dict(size=(8.4, 0.5, 4.8)),
    "wcake":        dict(size=(3.4, 3.4, 3.4)),
    "mudpie":       dict(size=(1.8, 1.8, 0.9)),
    "crowd":        dict(size=(0.1, 0.1, 0.1), seen=(20, 5)),
    "hearts":       dict(size=(0.1, 0.1, 0.1), seen=(2, 2)),
    "sink":         dict(size=(0.1, 0.1, 0.1)),
    "rope_post":    dict(size=(4.0, 0.5, 4.0)),
    "flyer":        dict(size=(0.1, 0.1, 0.1), seen=(2.4, 3)),
    "mudpool":      dict(size=(0.1, 0.1, 0.1), seen=(4, 0.2)),
    "lilypad":      dict(size=(0.1, 0.1, 0.1), seen=(2, 0.2)),
    "shroom":       dict(size=(1.0, 1.0, 1.2)),
    "bather":       dict(size=(2.0, 1.2, 5.0)),
    "garland":      dict(size=(0.1, 0.1, 0.1), seen=(8, 6)),
    "ptable":       dict(size=(7.0, 2.4, 2.4)),
    "confetti":     dict(size=(0.1, 0.1, 0.1), seen=(4, 3)),
    "rolls":        dict(size=(4.0, 0.9, 3.4)),
    "rope":         dict(size=(0.1, 0.1, 0.1), seen=(3, 8)),
    "sleeper":      dict(size=(3.6, 7.0, 2.4)),
    "door_bar":     dict(size=(0.1, 0.1, 0.1), seen=(5, 3.4)),
    "hall_clock":   dict(size=(2.6, 1.5, 9.0)),
    "notice_board": dict(size=(4.6, 0.5, 6.6)),
    "nightcap":     dict(size=(1.4, 1.4, 1.0)),
    "blizzard":     dict(size=(0.1, 0.1, 0.1), seen=(12, 4)),
    "bell_rope":    dict(size=(0.8, 0.8, 32.0)),
    "trophy":       dict(size=(1.3, 0.9, 1.7), hand=True),
    "talent_stage": dict(size=(17.0, 8.0, 9.6)),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
    "classroom": {"desk%d" % (r * 3 + c + 1): (x - 1.5, y + 1.0, x + 1.5, y + 2.8, 2.86)
                  for r, y in enumerate((1.0, -4.5, -10.0)) for c, x in enumerate((-7.0, 0.0, 7.0))},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "classroom": {"seat%d" % (r * 3 + c + 1): (x, y, 0.0, 1.55)
                  for r, y in enumerate((1.0, -4.5, -10.0)) for c, x in enumerate((-7.0, 0.0, 7.0))},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
