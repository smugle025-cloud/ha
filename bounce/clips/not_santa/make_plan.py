"""Writes plan.json for "That's Not Santa" (run in this folder: python make_plan.py $PWD). Film look: free cameras everywhere.
+x is the LEFT of the picture, the camera stands on the +y side."""
import json
import re
import sys

CLIP = sys.argv[1]
HALL, BED, TOWN, ROAD, HOUSE = "mansion_hall", "xmas_bedroom", "snow_townhall", "snow_village", "snow_mansion"
beats = []


def W(text, word):
    word, off = (word[:word.rindex("-0.")], word[word.rindex("-0."):]) if "-0." in word else (word, "")
    if off:
        return W(text, word) + off
    word, _, off = word.partition("+")
    ws = [re.sub(r"[^a-z0-9'-]", "", x.lower()) for x in text.split()]
    return "w%d%s" % (ws.index(word), "+" + off if off else "")


def fix(text, v):
    """"@word" / "@word+0.2" anywhere -> "wN+0.2"."""
    if isinstance(v, str) and v.startswith("@"):
        return W(text, v[1:])
    if isinstance(v, (list, tuple)):
        return [fix(text, q) for q in v]
    if isinstance(v, dict):
        return {k: fix(text, q) for k, q in v.items()}
    return v


def beat(text, set_, look, place=None, do=(), **kw):
    kw.setdefault("life", [0, 0])
    kw.setdefault("samples", 6)
    beats.append(dict(text=text, set=set_, look=look, place=place or {}, do=fix(text, list(do)), **fix(text, kw)))


def CAM(at, *keys, **kw):
    return dict(at=at, cam=[list(k) for k in keys], **kw)


def F(who, face, at=0): return dict(who=who, do="face", face=face, at=at, **({"now": True} if at == 0 else {}))


def P(who, pose, at=0, face=None, keep=True):
    d = dict(who=who, do="pose", pose=pose, at=at, keep=keep)
    if at == 0:
        d["now"] = True
    return dict(d, face=face) if face else d


def LOOK(who, turn=0, nod=0, at=0): return dict(who=who, do="look", turn=turn, nod=nod, at=at, **({"now": True} if at == 0 else {}))


def prop(kind, x, y, z=0.0, yaw=0, name=None, path=None, show=None, hide=None, scale=None, **args):
    d = dict(prop=kind, pos=[x, y, z], yaw=yaw, name=name or kind)
    for k, v in (("path", path), ("show", show), ("hide", hide), ("scale", scale)):
        if v is not None:
            d[k] = v
    if args:
        d["args"] = args
    return d


def toon(who, x, y, z=0.0, yaw=0, name=None, path=None, show=None, hide=None, **a): return prop("toon", x, y, z, yaw, name or who, path, show, hide, who=who, **a)


def pup(x, y, z=0.0, yaw=0, path=None, show=None, hide=None, **a): return prop("pup", x, y, z, yaw, "waffles dog", path, show, hide, **a)


def fire(**a): return prop("hearth", 0, -18.2, 0.45, 0, "fire fireplace", w=4.2, **a)


def lamp(x, y, z, energy, color="#ffc890", radius=1.0): return prop("glow_lamp", x, y, z, 0, None, energy=energy, color=color, radius=radius)


CLOSED = prop("front_doors", 0, -17.0, 0, 180, "front doors")
ARMS_UP = {"ra": [150, 0, 12], "la": [150, 0, -12]}

# ------------------------------------------------------------------ the rule
# 0 hook: the red sleeve shoots out of the fireplace and takes him
beat("In this town, kids left home alone on Christmas Eve disappear.", BED, "film_bedroom", samples=9,
     props=[toon("pj_kid", 0, 0, 0, 0, "kids", path=[[0, -3.6, -1.6, -34, 0], [0.30, -3.6, -1.6, -34, 0], [0.42, -3.6, -1.9, -26, 0.5], [0.66, -3.6, -2.5, -12, 1.0], [1.12, -4.0, -4.8, -9, 1.1], [1.44, -4.8, -9.4, -9, 1.0], [2, -5, -13, -9, 1]],
                 faces=[[0, "shock"], [0.24, "scream"]],
                 pose=[[0, {"ra": [20, 0, 0], "la": [20, 0, 0], "rot": [0, 0, 0]}], [0.28, {}], [0.42, dict(ARMS_UP, rot=[12, 0, 0], rl=[24, 0, 0], ll=[-8, 0, 0])], [0.66, {"rot": [36, 0, 0], "rl": [50, 0, 0], "ll": [10, 0, 0]}], [0.88, {"rl": [10, 0, 0], "ll": [56, 0, 0], "ra": [170, 0, 20], "la": [120, 0, -20]}],
                       [1.12, {"rot": [68, 0, 0], "rl": [56, 0, 0], "ll": [16, 0, 0], "ra": [120, 0, 20], "la": [172, 0, -20]}], [1.44, {"rot": [84, 0, 0], "rl": [10, 0, 0], "ll": [40, 0, 0]}]], hide=1.52),
            prop("glove", 0, 0, 0, 68, "arm", [[0, -4.2, -6.4, 68, 2.7], [0.20, -2.9, -3.5, 68, 3.5], [0.30, -2.6, -2.9, 68, 3.6], [0.42, -2.6, -3.1, 68, 3.9], [0.66, -3.0, -4.7, 70, 4.1], [1.12, -3.9, -8.7, 76, 2.9], [1.44, -5.0, -13.6, 80, 2.0], [2, -5, -16, 80, 2]], length=14, r=0.5),
            prop("hearth", -5, -9.0, 0.2, 0, "fireplace", w=2.4, keys=[[0, 0]], smoke=[[0, 0.8]]),
            prop("puffs", -5, -6.8, 1.6, 0, "soot", at=[0.02, 1.42], n=12, r=2.6, color="#3a3836", up=2.4, size=0.75, alpha=0.85),
            prop("nightcap", -4.4, -5.4, 0.25, 0, "nightcap", fall="@disappear-0.35", h=4.2, show="@christmas+0.04"),
            lamp(1.5, 2.6, 6.4, 560), lamp(-5, -9.6, 3.6, 90, "#7fa8ff", 0.4), lamp(-1.5, -1.0, 5.5, 200, "#9fbcff", 0.8), lamp(-1.6, -1.6, 4.4, 260, "#ffd2a0", 0.5)],
     shots=[CAM(0, [0, [3.7, 5.3, 4.4], [-4.0, -3.4, 3.3], 51], [0.42, [3.3, 4.7, 4.3], [-3.8, -3.5, 3.3], 50], [1.46, [1.2, 1.9, 3.8], [-4.6, -7.4, 2.6], 46], shake=0.03),
            CAM("@christmas", [0, [-3.4, 1.3, 2.6], [-4.7, -7, 1.9], 44], [1.5, [-3.8, -0.4, 2.0], [-4.6, -7, 1.3], 40])],
     sfx=[["whoosh", 0.02, 0.9], ["cloth", 0.26, 0.9], ["whoosh", 0.75, 0.9], ["sting_low", 0.05, 0.8], ["giant_step", 1.42, 0.5], ["hit_soft_light", "@disappear+0.2", 0.6]])
# 1 the morning after
beat("In the morning, there's just an empty bed, and wet black boot prints.", BED, "film_bedroom_dawn",
     props=[prop("prints", 0, 0, 0, 0, "boot prints", pts=[[-4.9, -4.4, -6], [-3.9, -3.2, -30], [-3.2, -1.4, -55], [-1.7, -1.2, -72], [-0.6, 0.3, -84], [1.1, -0.1, -92], [2.2, 1.2, -96]]),
            prop("nightcap", -4.4, -5.4, 0.25, 0, "nightcap", fall=-2, h=1), prop("hearth", -5, -9.0, 0.2, 0, "fireplace", w=2.4, keys=[[0, 0]])],
     shots=[CAM(0, [0, [1.6, 5.4, 6.2], [5.4, -4.4, 2.4], 48], [1.5, [2.2, 4.2, 5.9], [5.6, -4.6, 2.5], 46]),
            CAM("@and", [0, [1.6, 4.6, 3.0], [0.6, -0.6, 0.0], 50], [1.4, [-1.6, 4.2, 3.4], [-4.4, -5.6, 1.0], 50])], sfx=[["wood_knock", "@and", 0.3], ["giant_breath", 0.1, 0.25]])

# 2 the poster
BOARD = [prop("notice_board", 0, -4.2, 0, 0, "board"), prop("poster", 0, -4.0, 4.4, 0, "burglars poster")]
beat("The grown-ups say it's burglars.", TOWN, "film_snow", {"granny": [3.5, -2.8, -8], "baker": [-3.6, -2.8, 8]},
     [F("granny", "angry"), F("baker", "angry"), dict(who="granny", do="nod", at="@say"), P("baker", {"larm.swing": 96, "larm.raise": 26}, "@it's", "angry")], props=BOARD + [lamp(0.5, 4.5, 7.0, 520)],
     shots=[CAM(0, [0, [0.5, 15.0, 4.8], [0, -4, 4.2], 48], ["@it's", [0.4, 13.4, 4.8], [0, -4, 4.2], 47], ["@burglars+0.2", [0.1, 4.6, 4.5], [0, -4, 4.3], 42])], sfx=[["wood_knock", "@burglars", 0.6]])

# 3 the town hall
beat("So every Christmas Eve,", TOWN, "film_townfront", {"tilly": [5.6, -0.6, 90], "granny": [8.6, -3.2, 90], "baker": [-6.8, -2.6, -90], "otto_mum": [-3.6, 0.6, -90]},
     [F("tilly", "worried"), F("granny", "worried"), F("baker", "worried"), F("otto_mum", "worried"), dict(who="tilly", do="run", to=[1.6, -7.6], at=0.0), dict(who="granny", do="run", to=[4.6, -11.4], at=0.0),
      dict(who="baker", do="run", to=[-1.0, -11.4], at=0.0), dict(who="otto_mum", do="run", to=[-2.4, -7.0], at=0.05)],
     shots=[CAM(0, [0, [3.0, 13.5, 3.4], [0.4, -20, 12.5], 58], [1.3, [2.0, 11.0, 3.8], [0.2, -20, 11.0], 57])], sfx=[["step_grass", 0.1, 0.6], ["step_grass", 0.4, 0.6], ["step_grass", 0.7, 0.6]])
BEDS = [prop("sleeper", x, -7.4, 0, 0, "sleeps" if n == "baker" else n + " quilt", who=n, color=c, breathe=1.0, face="sleep") for x, n, c in ((7.8, "otto_dad", "#3f5d3a"), (3.9, "granny", "#5b4a86"), (0, "baker", "#b06a2c"), (-3.9, "tilly", "#b3202a"), (-7.8, "otto_mum", "#8a3550"))]
beat("the whole town sleeps in the town hall,", HALL, "film_townhall", props=BEDS + [CLOSED, prop("door_bar", 0, -16.7, 0, 0, "bar", at=-2), lamp(0, 4, 9, 900)],
     shots=[CAM(0, [0, [4.6, 1.6, 8.6], [3.6, -9.5, 2.6], 52], [1.7, [-1.6, 1.6, 8.6], [-1.2, -9.5, 2.6], 52], ease="linear")], sfx=[["giant_breath", 0.2, 0.3]])
beat("and locks the doors.", HALL, "film_townhall", props=[prop("front_doors", 0, -17.0, 0, 180, "doors", open=[[0, 34], [0.22, 0], [9, 0]]), prop("door_bar", 0, -16.7, 0, 0, "bar locks", at="@locks+0.28"), lamp(0, -7, 8, 700)],
     shots=[CAM(0, [0, [0.6, -3.6, 5.0], [0, -17, 4.3], 50], ["@locks+0.28", [0.5, -5.0, 4.8], [0, -17, 4.0], 48], [2, [0.4, -6.4, 4.6], [0, -17, 3.7], 46], shake=0.012)], sfx=[["door_close", 0.18, 0.9], ["metal_heavy", "@locks+0.28", 0.9]])

# ------------------------------------------------------------------ we forgot someone
beat("We were halfway there when I realized we forgot someone.", ROAD, "film_snow", {"otto_out": [0.3, -5.0, 0], "otto_dad": [3.7, -8.4, 0], "otto_mum": [-3.3, -8.2, 0]},
     [F("otto_out", "happy"), F("otto_dad", "happy"), F("otto_mum", "happy"), dict(who="otto_dad", do="walk", to=[3.7, -1.4], at=0.0), dict(who="otto_mum", do="walk", to=[-3.3, -1.2], at=0.0), dict(who="otto_out", do="walk", to=[0.3, 1.6], at=0.0),
      F("otto_out", "shock", "@realized"), P("otto_out", "hands_on_head", "@forgot", "terror")],
     props=[lamp(1.0, 9.0, 7.0, 900)],
     shots=[CAM(0, [0, [1.0, 13.2, 4.8], [0.2, -6, 4.9], 50], [1.0, [0.8, 15.0, 4.6], [0.2, 0, 4.7], 48]),
            CAM("@realized", [0, [0.9, 8.6, 4.5], [0.3, 1.6, 4.1], 40], [1.5, [0.6, 6.7, 4.4], [0.3, 1.6, 4.2], 38])], sfx=[["step_grass", 0.2, 0.5], ["step_grass", 0.6, 0.5], ["step_grass", 1.0, 0.5], ["ui_pop", "@realized", 0.4]])
beat("Waffles. My dog.", HALL, "film_hall_fire", props=[fire(), pup(1.0, -10.4, 0, -8, moves=[[0, "sit"]], head=[[0, [0, 0, 0]], ["@my-0.1", [0, 0, 0]], ["@my+0.15", [2, 24, 0]], ["@dog", [2, 24, 0]], ["@dog+0.15", [0, -20, 0]]]), lamp(2.5, -4, 4.5, 260)],
     shots=[CAM(0, [0, [1.6, -1.2, 3.4], [0.6, -12, 3.6], 46], ["@my-0.1", [1.5, -3.0, 3.0], [0.7, -12, 2.9], 44]),
            CAM("@my", [0, [1.3, -5.6, 2.5], [1.0, -10.4, 1.95], 36], [1.2, [1.2, -6.2, 2.4], [1.0, -10.4, 1.95], 35])], sfx=[["ui_question", "@dog", 0.4]])
beat("So I ran all the way", ROAD, "film_snow", {"otto_out": [-13.0, 2.6, -90]}, [F("otto_out", "worried"), dict(who="otto_out", do="run", to=[13.0, 2.6], at=0.0)], props=[lamp(0, 10, 7, 900)],
     shots=[CAM(0, [0.0000, [-12.75, 13.4, 3.8], [-12.05, 0, 4.0], 46], [0.0833, [-12.60, 13.4, 3.8], [-11.90, 0, 4.0], 46], [0.1250, [-12.15, 13.4, 3.8], [-11.45, 0, 4.0], 46], [0.1667, [-11.40, 13.4, 3.8], [-10.70, 0, 4.0], 46], [0.9167, [3.55, 13.4, 3.8], [4.25, 0, 4.0], 46], ease="linear")], sfx=[["step_grass", 0.1, 0.6], ["step_grass", 0.28, 0.6], ["step_grass", 0.46, 0.6], ["step_grass", 0.64, 0.6], ["step_grass", 0.82, 0.6], ["whoosh", 0.05, 0.4]])
beat("back to our mansion.", HOUSE, "film_snow", {"otto_out": [-8.6, 3.0, -90]}, [F("otto_out", "worried"), dict(who="otto_out", do="run", to=[-0.4, 3.4], at=0.0), dict(who="otto_out", do="turn", yaw=-20, at="@mansion"), F("otto_out", "happy", "@mansion")], props=[lamp(1, 13, 7, 900)],
     shots=[CAM(0, [0, [-0.6, 17.6, 2.8], [0.0, -30, 13.0], 58], [1.2, [0.2, 15.6, 3.2], [0, -30, 14.0], 60])], sfx=[["step_grass", 0.1, 0.6], ["step_grass", 0.28, 0.6], ["step_grass", 0.46, 0.6], ["whoosh", 0.0, 0.4]])
beat("But the snow came down fast, and buried the road behind me.", HOUSE, "film_snow", {"otto_out": [0.6, 5.0, 8]},
     [F("otto_out", "worried"), LOOK("otto_out", 40, 0, "@snow"), F("otto_out", "shock", "@fast"), P("otto_out", "hands_on_head", "@buried", "terror"), LOOK("otto_out", 0, 0, "@behind")],
     props=[prop("drift", 0, -8, 0, 0, "road snow", w=70, d=26, h=6.2, grow=[[0, 0.05], ["@and+0.2", 0.30], ["@road", 1.0], ["@me+1", 1.06]]), prop("blizzard", 0, 0, 0, 0, "snow", n=2400, speed=11, centre=[0, 0, 0]), lamp(1.5, 11, 6.5, 620),
            prop("puffs", 0, -4, 1.0, 0, "snow", at=["@and", "@buried", "@road"], n=16, r=7, up=4.5, size=1.3)],
     shots=[CAM(0, [0, [1.9, 14.0, 4.8], [0.1, -10, 6.6], 52], ["@road+0.2", [1.5, 12.4, 4.9], [0.1, -10, 6.2], 52], shake=0.015),
            CAM("@behind", [0, [1.2, 11.0, 4.5], [0.6, 5, 4.2], 38], [1, [1.1, 10.2, 4.5], [0.6, 5, 4.2], 38])], sfx=[["whoosh", "@snow", 0.6], ["whoosh", "@fast", 0.7], ["giant_step", "@buried", 0.6], ["whoosh", "@road", 0.7]])

# ------------------------------------------------------------------ alone with one rule
HUG = {"arms.swing": [72, 66], "arms.raise": [-24, -18], "head.tilt": 10}
CLOCK = prop("hall_clock", 7.4, -15.9, 0, 0, "clock", hour=7.0)
beat("Now it was just me, Waffles, and eleven hours until morning.", HALL, "film_hall_fire", {"otto": [1.5, -10.4, -10]}, [F("otto", "worried"), LOOK("otto", -16, 10, "@waffles"), F("otto", "happy", "@waffles")],
     props=[fire(), pup(-1.6, -9.8, 0, 14, moves=[[0, "sit"]], head=[[0, [0, 0, 0]], ["@waffles-0.1", [0, 0, 0]], ["@waffles+0.12", [-8, 12, 24]]]), CLOCK, lamp(1, -3, 5.5, 330)],
     shots=[CAM(0, [0, [0.2, 2.2, 4.6], [0, -13, 5.4], 50], ["@waffles+0.5", [0.1, 0.8, 4.2], [0, -13, 4.5], 49]),
            CAM("@eleven", [0, [6.6, -8.8, 6.3], [7.4, -16, 6.2], 40], [1.6, [6.9, -10.4, 6.6], [7.4, -16, 6.6], 34])], sfx=[["wood_knock", "@eleven", 0.35], ["wood_knock", "@hours", 0.35], ["wood_knock", "@until", 0.35], ["wood_knock", "@morning", 0.35]])
beat("And I only knew one rule. Never let the fire go out.", HALL, "film_hall_fire", {"otto": [0.9, -10.6, 150]}, [LOOK("otto", 10, -16), F("otto", "neutral"), dict(who="otto", do="turn", yaw=6, at="@knew-0.1"), LOOK("otto", 0, 0, "@knew-0.1"), F("otto", "worried", "@knew-0.1"), dict(who="otto", do="hide", at="@never")],
     props=[fire(), pup(-0.8, -8.9, 0, 12, moves=[[0, "sit"]], hide="@never"), lamp(1, -3, 5.5, 330)],
     shots=[CAM(0, [0, [0.4, -1.4, 4.6], [0.3, -13, 4.9], 46], ["@rule+0.2", [0.5, -3.0, 4.5], [0.5, -13, 4.7], 44]),
            CAM("@never", [0, [0.4, 1.4, 8.6], [0, -17, 10.6], 45], ["@let+0.25", [0.4, 0.6, 8.4], [0, -17, 10.4], 45], ["@fire+0.15", [0.3, -9.4, 4.2], [0, -18, 2.9], 46], [2.4, [0.2, -10.8, 3.8], [0, -18, 2.6], 44])], sfx=[["sting_low", "@never", 0.35], ["whoosh", "@the", 0.3]])

# ------------------------------------------------------------------ the burglars
beat("Then a van stopped outside.", HOUSE, "film_snow", props=[prop("van", 0, -2.6, 0.05, 0, "van", [[0, -26, -2.4, 0, 0.05], [0.75, -4.0, -2.6, 0, 0.05], ["@van+0.30", 0.2, -2.7, 0, 0.05], ["@van+0.42", 0.5, -2.7, 0, 0.05], ["@van+0.60", 0.1, -2.7, 0, 0.05], [3, 0.1, -2.7, 0, 0.05]]),
            prop("puffs", 3.5, -1.0, 0.3, 0, "snow", at=["@van+0.3"], n=16, r=4.5, up=1.6, size=0.9), lamp(-2, 10, 7, 800)],
     shots=[CAM(0, [0, [-5.0, 17.5, 3.0], [-3.0, -14, 7.4], 54], ["@stopped", [-0.6, 19.6, 3.2], [0.2, -14, 7.6], 54], [1.6, [-0.4, 18.2, 3.4], [0.2, -14, 7.2], 53])], sfx=[["bus_pass", 0.0, 0.8], ["metal_heavy", "@van+0.32", 0.6]])
VAN = prop("van", 0.1, -4.6, 0.05, 0, "van")
beat("Two men got out.", HOUSE, "film_snow", {"twig": [5.8, -1.6, 0], "mudge": [-6.2, -1.6, 0]}, [F("twig", "evil"), F("mudge", "angry"), dict(who="twig", do="jump", dx=-3.3, dy=3.0, height=2.6, at="@men-0.15"), dict(who="mudge", do="jump", dx=3.7, dy=3.0, height=1.6, at="@got-0.1")],
     props=[VAN, prop("puffs", 3.0, 1.6, 0.1, 0, "snow", at=["@men+0.4"], n=9, r=1.8, up=0.8, size=0.5), prop("puffs", -2.8, 1.6, 0.1, 0, "snow", at=["@got+0.45"], n=9, r=2.0, up=0.8, size=0.6), lamp(-1, 11, 7, 800)],
     shots=[CAM(0, [0, [-0.6, 18.6, 3.4], [0.0, -8, 5.6], 51], [1.3, [-0.3, 16.6, 3.6], [0.0, -8, 5.2], 50], shake=0.01)], sfx=[["thud", "@men+0.4", 0.7], ["thud", "@got+0.45", 0.9], ["metal", "@men-0.1", 0.5]])
beat("Twig and Mudge.", HOUSE, "film_snow", {"twig": [3.0, 1.4, 0], "mudge": [-2.8, 1.4, 0]}, [F("twig", "evil"), F("mudge", "angry"), LOOK("twig", -12, 6, 0.1), P("mudge", {"arms.swing": [78, 84], "arms.raise": [-26, -26]}, "@mudge+0.05", "angry")], props=[VAN, lamp(0, 9, 6, 520)],
     shots=[CAM(0, [0, [3.6, 7.6, 4.8], [3.0, 1.4, 5.5], 36], [0.6, [3.5, 7.0, 4.8], [3.0, 1.4, 5.5], 36]), CAM("@mudge-0.1", [0, [-2.2, 7.6, 3.8], [-2.8, 1.4, 4.2], 38], [1, [-2.3, 6.8, 3.8], [-2.8, 1.4, 4.2], 38])], sfx=[["whoosh", 0.0, 0.35], ["whoosh", "@mudge-0.1", 0.35]])
def slip(who, x, y, d, t, name):
    """runs in from the side (d = -1/+1), both feet go up, lands sitting in the snow"""
    T = lambda q: "@burglars%+.2f" % (t + q)
    run = [[0.11 * i, {"rl": [34 if i % 2 else -34, 0, 0], "ll": [-34 if i % 2 else 34, 0, 0], "ra": [-40 if i % 2 else 40, 0, 0], "la": [40 if i % 2 else -40, 0, 0]}] for i in range(9)]
    run[0][1].update(loc=[0, 0, 0], rot=[0, 0, 0])
    run += [[T(-0.12), {"loc": [0, 0.3, 0.1], "rot": [4, 0, 0]}], [T(0.02), {"loc": [0, 0.9, 1.5], "rot": [34, 0, 0], "rl": [104, 0, 8], "ll": [96, 0, -8], "ra": [150, 0, 30], "la": [150, 0, -30]}], [T(0.18), {"loc": [0, 0.5, -1.55], "rot": [6, 0, 0], "rl": [88, 0, 14], "ll": [88, 0, -14]}],
            [T(0.26), {"loc": [0, 0.5, -1.25], "ra": [40, 0, 40], "la": [40, 0, -40]}], [T(0.36), {"loc": [0, 0.5, -1.55], "rot": [0, 0, 0], "ra": [-24, 0, 24], "la": [-24, 0, -24], "head": [0, 0, 0]}], [T(0.60), {"head": [0, 12, 0]}], [T(0.90), {"head": [0, -12, 0]}], [T(1.20), {"head": [0, 10, 0]}]]
    return toon(who, 0, 0, 0, 0, name, path=[[0, x - d * 3.4, y - 1.2, -d * 40, 0], [T(-0.12), x - d * 0.6, y - 0.1, -d * 22, 0], [T(0.18), x, y, 0, 0], [9, x, y, 0, 0]], faces=[[0, "evil" if who == "twig" else "angry"], [T(-0.08), "shock"], [T(0.18), "dizzy"]], pose=run)


beat("The worst burglars in town.", HOUSE, "film_snow",
     props=[VAN, slip("twig", 2.4, 1.6, -1, -0.04, "twig burglars"), slip("mudge", -2.4, 2.0, 1, 0.08, "mudge burglars"), prop("puffs", 2.4, 2.2, 0.3, 0, "snow", at=["@burglars+0.12"], n=12, r=2.8, up=1.8, size=0.7), prop("puffs", -2.4, 2.6, 0.3, 0, "snow", at=["@burglars+0.24"], n=14, r=3.0, up=1.8, size=0.8), lamp(-1, 12, 7, 900)],
     shots=[CAM(0, [0, [-0.4, 17.6, 3.8], [0.0, -4, 4.6], 51], ["@burglars", [-0.3, 16.8, 4.2], [0.0, -2, 3.8], 50], [2.3, [-0.2, 15.6, 5.0], [0.0, 1.0, 2.4], 49])], sfx=[["step_grass", 0.1, 0.6], ["step_grass", 0.3, 0.6], ["whoosh", "@burglars-0.05", 0.6], ["punch", "@burglars+0.14", 0.8], ["punch", "@burglars+0.26", 0.9], ["metal", "@burglars+0.5", 0.4]])
# ------------------------------------------------------------------ getting ready
beat("I had ten minutes, four rolls of wrapping paper, and one really good dog.", HALL, "film_hall", {"otto": [0.6, 0.6, 4]}, [F("otto", "angry"), P("otto", "hips", 0.1, "grin"), F("otto", "smug", "@minutes")],
     props=[dict(prop("rolls", -0.3, 3.0, 0, 0, "rolls wrapping paper"), args=dict(show=["@four", "@rolls", "@of+0.05", "@wrapping"])),
            pup(-0.2, 2.6, 0, -6, show="@one+0.04", helmet=True, moves=[[0, "sit"], ["@really", "bark"]], head=[[0, [0, 0, 0]], ["@really", [0, 8, 0]]]), lamp(-2, 8, 5, 380)],
     shots=[CAM(0, [0, [1.0, 8.4, 4.6], [0.6, 0, 4.2], 42], ["@four-0.1", [0.9, 6.6, 4.4], [0.6, 0, 4.2], 40]),
            CAM("@four-0.05", [0, [1.6, 11.0, 4.8], [-0.1, 1.5, 2.6], 44], [1.4, [1.0, 10.0, 4.6], [-0.1, 1.5, 2.5], 43]),
            CAM("@one", [0, [0.4, 7.8, 2.3], [-0.2, 2.6, 1.9], 38], [1.4, [0.1, 6.7, 2.2], [-0.2, 2.6, 1.95], 37])], not_shown={"minutes": "he is getting ready"},
     sfx=[["hit_soft_light", "@four+0.15", 0.6], ["hit_soft_light", "@rolls+0.15", 0.6], ["hit_soft_light", "@of+0.2", 0.6], ["hit_soft_light", "@wrapping+0.15", 0.6], ["metal", "@one", 0.5]])

# ------------------------------------------------------------------ trap 1: the rug
RUG = [prop("front_doors", 0, -17.0, 0, 180, "front doors", open=[[0, 86], [9, 86]])]
beat("Twig came through the front door.", HALL, "film_hall_door", {"twig": [0, -19.6, 0]}, [F("twig", "evil"), dict(who="twig", do="walk", to=[0, -13.2], at=0.35), LOOK("twig", 24, 0, "@door"), F("twig", "smug", "@door")],
     props=[prop("front_doors", 0, -17.0, 0, 180, "front doors", open=[[0, 0], [0.10, 0], [0.32, 92], [0.45, 82], [0.6, 86], [9, 86]]), prop("rug", 0, -7.8, 0, 0, "rug"), prop("puffs", 0, -16.0, 1.0, 0, "snow", at=[0.14], n=20, r=4.5, up=3, size=0.9), lamp(1, -4, 7, 700)],
     shots=[CAM(0, [0, [1.0, -1.4, 4.4], [0, -17, 4.9], 48], [2.2, [0.7, -3.6, 4.6], [0, -17, 4.9], 46], shake=0.01)], sfx=[["door_open", 0.08, 1.0], ["whoosh", 0.12, 0.7], ["step_wood", "@through", 0.6], ["step_wood", "@front", 0.6]])
beat("But the rug was a trampoline.", HALL, "film_hall_door",
     props=RUG + [prop("rug", 0, -7.8, 0, 0, "rug trampoline", hit=["@rug+0.10", "@trampoline"]),
                  toon("twig", 0, -13.0, 0, 0, faces=[[0, "smug"], ["@rug+0.15", "shock"], ["@trampoline", "scream"]],
                       pose=[[0, {"loc": [0, 0, 0], "ra": [-20, 0, 0], "la": [20, 0, 0], "rl": [22, 0, 0], "ll": [-22, 0, 0]}], [0.18, {"loc": [0, 1.6, 0.05], "ra": [20, 0, 0], "la": [-20, 0, 0], "rl": [-22, 0, 0], "ll": [22, 0, 0]}],
                             ["@rug-0.05", {"loc": [0, 3.4, 1.1], "ra": [30, 0, 0], "la": [-10, 0, 0], "rl": [30, 0, 0], "ll": [0, 0, 0]}], ["@rug+0.12", {"loc": [0, 5.2, 0.35], "rl": [0, 0, 0], "ll": [0, 0, 0], "ra": [40, 0, 14], "la": [40, 0, -14]}],
                             ["@was+0.05", {"loc": [0, 5.2, 2.6], "ra": [120, 0, 20], "la": [120, 0, -20]}], ["@trampoline", {"loc": [0, 5.2, -0.05], "ra": [70, 0, 10], "la": [70, 0, -10], "rot": [0, 0, 0]}],
                             ["@trampoline+0.18", {"loc": [0, 5.3, 6.0], "ra": [165, 0, 24], "la": [165, 0, -24], "rl": [20, 0, 0], "ll": [-20, 0, 0], "rot": [0, 0, 40]}], ["@trampoline+0.50", {"loc": [0, 5.6, 17.0], "rot": [0, 0, 200]}]], hide="@trampoline+0.62"),
                  prop("chandelier", 0, 0, 30.0, 0, "chandelier", path=[[0, 0, -2.4, 0, 60], ["@trampoline+0.60", 0, -2.4, 0, 60], ["@trampoline+0.64", 0, -2.4, 0, 19.0], [9, 0, -2.4, 0, 19.0]], kick=[["@trampoline+0.55", 30]], drop=5.2, energy=900,
                       rider=dict(who="twig", y=2.9, dz=-7.0, faces=[[0, "scream"], ["@trampoline+1.5", "dizzy"]], pose=[[0, {"ra": [172, 0, 4], "la": [172, 0, -4], "rl": [30, 0, 0], "ll": [-20, 0, 0]}]] + [["@trampoline+%.2f" % (0.8 + 0.22 * i), {"rl": [34 if i % 2 else -24, 0, 0], "ll": [-24 if i % 2 else 34, 0, 0]}] for i in range(7)])),
                  lamp(1, -1, 7, 800)],
     shots=[CAM(0, [0, [1.6, 3.6, 5.6], [0, -10.5, 3.0], 50], ["@trampoline", [1.4, 2.6, 4.4], [0, -9, 2.7], 50], ["@trampoline+0.22", [1.3, 0.6, 3.0], [0, -8.4, 7.6], 54], ["@trampoline+0.55", [1.3, 0.6, 3.0], [0, -8.4, 15.0], 58]),
            CAM("@trampoline+0.62", [0, [3.4, 8.6, 9.6], [0, -1, 11.4], 52], [1.4, [2.4, 7.6, 9.4], [0, -1, 11.2], 50])],
     sfx=[["step_wood", 0.1, 0.6], ["boing", "@rug+0.10", 0.7], ["boing", "@trampoline", 1.0], ["whoosh", "@trampoline+0.05", 0.9], ["metal_heavy", "@trampoline+0.6", 0.8], ["metal", "@trampoline+0.9", 0.4]])

# ------------------------------------------------------------------ trap 2: the marshmallow cannon
beat("Mudge came through the window.", HALL, "film_hall_window",
     props=[toon("mudge", 0, -13.0, 0, 0, faces=[[0, "evil"], ["@window", "angry"]], pose=[[0, {"loc": [0, -9.0, 2.8], "rot": [30, 0, 0], "ra": [130, 0, 10], "la": [130, 0, -10], "rl": [-30, 0, 0], "ll": [20, 0, 0]}], ["@came", {"loc": [0, -4.4, 3.9], "rot": [16, 0, 0]}],
                       ["@through+0.10", {"loc": [0, -2.0, 3.0], "rot": [-8, 0, 0], "rl": [40, 0, 0], "ll": [30, 0, 0]}], ["@window-0.05", {"loc": [0, 0, 0], "rot": [0, 0, 0], "ra": [60, 0, 20], "la": [60, 0, -20], "rl": [0, 0, 0], "ll": [0, 0, 0], "torso": [16, 0, 0]}],
                       ["@window+0.22", {"torso": [-6, 0, 0], "ra": [20, 0, 26], "la": [20, 0, -26]}]]),
            prop("puffs", 0, -15.0, 2.8, 0, "snow", at=["@came+0.05", "@window-0.05"], n=16, r=3.4, up=1.5, size=0.7), lamp(1.5, -4, 6, 650)],
     shots=[CAM(0, [0, [1.6, -1.6, 4.4], [0, -17, 5.8], 50], ["@window", [1.2, -3.0, 4.2], [0, -14, 4.5], 48], [2, [1.0, -4.4, 4.2], [0, -13, 4.0], 44])], sfx=[["whoosh", 0.05, 0.7], ["thud", "@window-0.05", 1.0]])
MARSH = prop("cannon", 0.6, -2.6, 0, 0, "marshmallow cannon", fire=["@cannon-0.25", "@cannon+0.35"], aim=[-0.6, -9.6, 2.4], n=11, burst=0.5)
HIT = [[0, {"torso": [-6, 0, 0], "ra": [20, 0, 26], "la": [20, 0, -26], "loc": [0, 0, 0], "rot": [0, 0, 0]}], ["@cannon+0.10", {}], ["@cannon+0.22", {"torso": [-20, 0, 0], "ra": [110, 0, 30], "la": [110, 0, -30], "loc": [0, -0.7, 0]}]]
for i in range(6):
    HIT.append(["@cannon+%.2f" % (0.36 + 0.14 * i), {"torso": [-26 if i % 2 else -14, 0, 8 if i % 2 else -8], "loc": [0, -0.9 - 0.25 * i, 0], "ra": [130 if i % 2 else 80, 0, 30], "la": [80 if i % 2 else 130, 0, -30]}])
HIT.append(["@cannon+1.32", {"torso": [0, 0, 0], "ra": [10, 0, 30], "la": [10, 0, -30]}])
beat("But I had the marshmallow cannon.", HALL, "film_hall_window", {"otto": [1.9, -0.4, 176]}, [F("otto", "smug"), P("otto", {"arms.swing": [74, 74], "arms.raise": [-14, -14]}, 0), F("otto", "joy", "@cannon-0.2")],
     props=[MARSH, toon("mudge", 0, -13.0, 0, 0, faces=[[0, "sus"], ["@marshmallow+0.1", "shock"], ["@cannon+0.12", "pain"]], pose=HIT, hide="@cannon+0.62"), toon("mudge_m", 0, -13.0, 0, 0, "mudge", faces=[[0, "pain"], ["@cannon+1.35", "dizzy"]], pose=HIT, show="@cannon+0.62"),
            lamp(2, -9.5, 6, 420), lamp(1.5, -4, 7, 500), prop("puffs", 0, -13.5, 3.0, 0, "marshmallow", at=["@cannon+0.12", "@cannon+0.5"], n=9, r=1.8, up=1.0, size=0.45, color="#fff4ee")],
     shots=[CAM(0, [0, [-0.8, -10.4, 3.4], [1.3, 0, 3.5], 42], ["@marshmallow+0.4", [-0.6, -9.0, 3.2], [1.3, 0, 3.4], 40]),
            CAM("@cannon-0.35", [0, [6.0, -0.6, 4.4], [0.0, -10.4, 3.2], 52], [0.95, [5.4, -1.6, 4.4], [-0.2, -11.4, 3.2], 50], shake=0.02),
            CAM("@cannon+0.62", [0, [1.0, -5.0, 3.8], [0, -14.3, 3.7], 44], [1.6, [0.7, -6.6, 3.8], [0, -14.6, 3.7], 42])],
     sfx=[["wood_knock", 0.1, 0.4]] + [["punch_light", "@cannon%s" % s, 0.7] for s in ("-0.2", "+0.0", "+0.12", "+0.25", "+0.4", "+0.52", "+0.66", "+0.8")] + [["boing", "@cannon-0.25", 0.5], ["boing", "@cannon+0.35", 0.5]])

# ------------------------------------------------------------------ trap 3: the snowball
beat("So they ran for the stairs.", HALL, "film_hall", {"twig": [-7.0, 1.0, -90], "mudge_m": [-11.0, 2.4, -90]}, [F("twig", "terror"), F("mudge_m", "scream"), dict(who="twig", do="run", to=[2.6, -2.2], at=0.0), dict(who="mudge_m", do="run", to=[-1.8, -1.4], at=0.0), dict(who="twig", do="turn", yaw=-20, at="@stairs"), dict(who="mudge_m", do="turn", yaw=20, at="@stairs+0.1"), LOOK("twig", 0, -14, "@stairs+0.1"), LOOK("mudge_m", 0, -14, "@stairs+0.2")], props=[lamp(-2, 8, 6, 700)],
     shots=[CAM(0, [0, [-5.0, 12.4, 4.6], [-6.0, 0, 4.6], 50], [0.75, [0.6, 13.0, 4.6], [0.4, -6, 5.2], 52], [2, [0.6, 12.0, 4.8], [0.4, -8, 6.0], 52])], sfx=[["step_wood", 0.05, 0.7], ["step_wood", 0.2, 0.7], ["step_wood", 0.35, 0.7], ["step_wood", 0.5, 0.7], ["step_wood", 0.65, 0.7]])
TOPOTTO = toon("otto", 1.7, -14.4, 7.2, -6, faces=[[0, "smug"]], pose=[[0, {"ra": [68, 0, -36], "la": [76, 0, 34]}], ["@mistake-0.05", {"head": [0, 0, 0]}], ["@mistake+0.2", {"head": [8, 10, 0]}]])
beat("Big mistake.", HALL, "film_hall", props=[TOPOTTO, pup(-1.0, -13.9, 7.2, 10, helmet=True, rope=True, moves=[[0, "stand"]]), prop("rope", 0, 0, 0, 0, "cord", pts=[[-2.7, -13.4, 8.7], [-4.0, -14.2, 8.2], [-5.2, -15.8, 9.8], [-5.6, -16.4, 19]]), lamp(0.5, -7.5, 11, 420)],
     shots=[CAM(0, [0, [0.6, -1.6, 7.0], [0.5, -14.3, 9.8], 46], [1.4, [0.5, -3.6, 7.8], [0.5, -14.3, 9.7], 45])], sfx=[["ui_error", "@mistake", 0.4]], not_shown={"mistake": "the smirk is the mistake"})
beat("Waffles pulled the rope.", HALL, "film_hall", props=[pup(-1.0, -13.9, 7.2, 10, helmet=True, rope=True, wag=1.6, moves=[[0, "growl"], ["@pulled-0.08", "tug"]]), toon("otto", 1.7, -14.4, 7.2, -14, faces=[[0, "smug"], ["@rope+0.3", "joy"]], pose=[[0, {"ra": [68, 0, -36], "la": [76, 0, 34], "head": [0, 0, -20]}]]),
            prop("rope", 0, 0, 0, 0, "cord", pts=[[-2.7, -13.4, 8.7], [-4.0, -14.2, 8.2], [-5.2, -15.8, 9.8], [-5.6, -16.4, 19]]), prop("puffs", 0.0, -14.5, 14.5, 0, "snow", at=["@rope+0.35"], n=14, r=3.5, up=-1.2, size=0.6), lamp(1.5, -5.5, 9.6, 420)],
     shots=[CAM(0, [0, [-0.6, -3.8, 9.6], [-0.5, -14.0, 9.4], 42], [1.8, [-0.8, -5.8, 9.4], [-0.8, -14.0, 9.0], 41], shake=0.012)], sfx=[["cloth", "@pulled", 0.8], ["wood_knock", "@rope", 0.7], ["giant_creak", "@rope+0.1", 0.7]])
beat("A snowball the size of a car rolled down the grand staircase,", HALL, "film_hall", {"twig": [2.4, -4.0, 0], "mudge_m": [-2.4, -3.4, 0]},
     [F("twig", "evil"), F("mudge_m", "worried"), F("twig", "scream", "@snowball+0.1"), F("mudge_m", "scream", "@snowball+0.15"), P("twig", "both_arms_up", "@size"), P("mudge_m", "both_arms_up", "@size+0.1"), dict(who="twig", do="run", to=[2.4, 2.2], at="@down"), dict(who="mudge_m", do="run", to=[-2.4, 2.8], at="@down")],
     props=[prop("snowball", 0, -14.4, 12, 0, "snowball", [[0, 0, -14.8, 0, 17.5], [0.24, 0, -14.6, 0, 10.8], [0.40, 0, -14.3, 0, 11.2], [0.55, 0, -14.0, 0, 10.8], ["@car", 0, -12.4, 0, 10.8], ["@rolled+0.1", 0, -10.4, 0, 9.7], ["@grand", 0, -5.6, 0, 5.4], ["@staircase+0.15", 0, -3.0, 0, 3.7], ["@staircase+0.62", 0, 0.2, 0, 3.6]],
                 r=3.6, roll=[[0, 0], [0.55, 8], ["@car", -30], ["@rolled+0.1", -75], ["@grand", -170], ["@staircase+0.15", -240], ["@staircase+0.62", -300]]),
            prop("puffs", 0, -14.0, 7.6, 0, "snow", at=[0.22], n=16, r=4.5, up=1.6, size=0.8), prop("puffs", 0, -6.0, 1.5, 0, "snow", at=["@grand", "@staircase"], n=12, r=4.5, up=2.5, size=0.7), lamp(0, 6, 9, 900), lamp(0, -8, 14, 500)],
     shots=[CAM(0, [0, [0.9, 8.4, 2.6], [0, -12, 8.6], 54], ["@car", [0.8, 8.8, 2.4], [0, -12, 7.8], 56], ["@staircase", [0.6, 12.4, 2.8], [0, -8, 5.8], 58], ["@staircase+0.62", [0.5, 14.8, 3.4], [0, -4, 4.4], 58], shake=0.03)],
     sfx=[["giant_step", 0.2, 1.0], ["giant_step", "@rolled", 0.7], ["giant_step", "@down", 0.8], ["giant_step", "@grand", 0.9], ["giant_step", "@staircase", 1.0]])
beat("flattened them both,", HALL, "film_hall", {"twig": [2.4, 2.2, 0], "mudge_m": [-2.4, 2.8, 0]}, [F("twig", "scream"), F("mudge_m", "scream"), P("twig", "both_arms_up"), P("mudge_m", "both_arms_up"), dict(who="twig", do="hide", at=0.24), dict(who="mudge_m", do="hide", at=0.24)],
     props=[prop("snowball", 0, 0, 3.6, 0, "snowball", [[0, 0, -2.0, 0, 3.6], [0.24, 0, 2.6, 0, 3.7], [0.62, 0, 13, 0, 3.6], [1.0, 0, 26, 0, 3.6]], r=3.6, roll=[[0, 0], [0.24, -75], [1.0, -420]]),
            toon("twig", 2.5, 6.0, 0.06, -8, "twig flat", show=0.24, flat=0.06, faces=[[0, "dizzy"]], pose=[[0, {"ra": [0, 0, 70], "la": [0, 0, -70], "rl": [0, 0, 16], "ll": [0, 0, -16]}]]), toon("mudge_m", -2.5, 6.0, 0.06, 8, "mudge flat", show=0.24, flat=0.06, faces=[[0, "dizzy"]], pose=[[0, {"ra": [0, 0, 70], "la": [0, 0, -70], "rl": [0, 0, 14], "ll": [0, 0, -14]}]]),
            prop("puffs", 0, 1.8, 0.4, 0, "snow", at=[0.22], n=14, r=6.0, up=1.4, size=0.55), lamp(0, 5, 10, 800)],
     shots=[CAM(0, [0, [0.6, 15.0, 11.0], [0, 1.6, 1.8], 50], [0.3, [0.5, 15.0, 13.0], [0, 3.6, 0.8], 50], [0.9, [0.4, 13.6, 14.0], [0, 3.8, 0.2], 48], shake=0.03)], sfx=[["giant_step", 0.22, 1.0], ["punch", 0.24, 0.9], ["plate", 0.6, 0.4]])
beat("and smashed into the fireplace.", HALL, "film_hall_fire", props=[prop("snowball", 0, 2, 3.6, 0, "snowball", [[0, 0, 0.5, 0, 3.6], ["@smashed", 0, -8, 0, 3.6], ["@smashed+0.26", 0, -15.2, 0, 3.7], [3, 0, -15.4, 0, 3.7]], r=3.5, roll=[[0, 0], ["@smashed+0.26", -300]], hide="@smashed+0.30"),
            fire(keys=[[0, 1], ["@smashed+0.26", 1], ["@smashed+0.34", 0.0]], smoke=[[0, 0], ["@smashed+0.35", 0], ["@smashed+0.8", 1.0]]), prop("snow_pile", 0, -16.0, 0.4, 0, "snow", r=4.4, ry=2.5, h=2.3, show="@smashed+0.28"), prop("snow_pile", 0.6, -12.6, 0, 0, "snow", r=3.6, ry=2.6, h=0.7, seed=3, show="@smashed+0.28"),
            prop("puffs", 0, -14.6, 2.6, 0, "snow", at=["@smashed+0.24", "@smashed+0.34"], n=22, r=7.0, up=5.5, size=1.5, life=1.0), lamp(1, -4, 8, 700)],
     shots=[CAM(0, [0, [2.6, 2.4, 6.6], [0, -17, 4.0], 54], ["@smashed+0.26", [2.2, 0.6, 6.0], [0, -17, 3.9], 54], [2.6, [1.4, -2.6, 5.0], [0, -17, 3.6], 50], shake=0.035)], sfx=[["giant_step", "@smashed+0.2", 1.0], ["whoosh", 0.05, 0.9], ["plate", "@smashed+0.35", 0.6], ["giant_breath", "@fireplace", 0.35]])

# ------------------------------------------------------------------ I won
TW, MU = (8.2, -2.6), (12.0, -2.2)
beat("Five minutes later, they were wrapped, taped, and under the tree with a bow on top.", HALL, "film_hall", {"otto": [4.9, -0.6, -20]}, [F("otto", "grin"), dict(who="otto", do="nod", at="@tree")],
     props=[toon("twig", *TW, 0, -4, wrapped=True, faces=[[0, "dizzy"], ["@under", "worried"]], pose=[[0, {"rot": [0, 0, -1080]}], ["@wrapped+0.1", {"rot": [0, 0, 0]}]]), toon("mudge", *MU, 0, 6, wrapped=True, faces=[[0, "dizzy"], ["@under", "sad"]], pose=[[0, {"rot": [0, 0, 1080]}], ["@taped", {"rot": [0, 0, 0]}]]),
            pup(6.4, 2.4, 0, -20, show="@under+0.04", helmet=True, moves=[[0, "sit"], ["@bow", "bark"]]), lamp(8, 6, 7, 800)],
     shots=[CAM(0, [0, [9.6, 10.8, 4.8], [10.0, -3, 4.2], 50], ["@wrapped+0.1", [9.6, 9.4, 4.8], [10.0, -3, 4.0], 49]), CAM("@taped-0.05", [0, [10.8, 6.0, 3.8], [11.8, -2.2, 3.4], 46], ["@and+0.05", [11.0, 5.0, 3.8], [11.9, -2.2, 3.4], 45]),
            CAM("@under", [0, [7.4, 13.8, 5.4], [8.1, -5, 6.4], 60], [2.2, [7.4, 12.8, 5.4], [8.1, -5, 5.9], 59])], sfx=[["cloth", 0.05, 0.8], ["cloth", 0.4, 0.8], ["cloth", 0.8, 0.8], ["cloth", "@taped", 0.9], ["sparkle", "@bow", 0.5]])
beat("I won.", HALL, "film_hall", {"otto": [1.0, 0.4, 4]}, [F("otto", "joy"), P("otto", "both_arms_up", 0.08, "joy")], props=[pup(-1.0, 2.0, 0, 10, helmet=True, moves=[[0, "bark"]]), prop("puffs", 0.4, -1, 6, 0, "confetti", at=[0.05], n=10, r=4, up=2, size=0.3, color="#ffd257"), lamp(-1, 8, 6, 500)],
     shots=[CAM(0, [0, [0.4, 12.6, 3.4], [0.3, -2, 4.5], 48], [1.0, [0.3, 11.2, 3.4], [0.3, -2, 4.6], 47])], sfx=[["ui_confirm", 0.05, 0.5]], not_shown={"won": "arms up"})

# ------------------------------------------------------------------ they are hiding
WTW = lambda face, **k: toon("twig", 0, 0, 0, 0, wrapped=True, faces=face, **k)
beat("But Twig wasn't mad. He was shaking.", HALL, "film_hall", props=[toon("twig", *TW, 0, 0, "wrapped man", wrapped=True, shake=1.6, shakes=[["@mad+0.3", 99]], faces=[[0, "worried"], ["@he", "terror"]], pose=[[0, {}]]), toon("mudge", 12.4, -3.4, 0, 6, wrapped=True, faces=[[0, "worried"]]), lamp(7, 5, 6, 520)],
     shots=[CAM(0, [0, [7.4, 5.0, 5.4], [8.4, -2.6, 4.9], 42], ["@mad+0.2", [7.5, 4.4, 5.4], [8.4, -2.6, 5.0], 41]), CAM("@he", [0, [7.9, 2.6, 5.5], [8.3, -2.6, 5.5], 36], [1.6, [8.0, 1.9, 5.5], [8.3, -2.6, 5.55], 34])], sfx=[["cloth", "@he", 0.4], ["cloth", "@shaking", 0.4]])
beat("\"Kid,\" he whispered, \"we're not here to rob you.", HALL, "film_hall", {"otto": [5.2, 0.8, -46]}, [F("otto", "happy"), F("otto", "sus", "@not"), LOOK("otto", -14, -8, 0.1)],
     props=[toon("twig", *TW, 0, 12, wrapped=True, shake=1.0, faces=[[0, "terror"], ["@he", "talk"], ["@here", "worried"]], pose=[[0, {"torso": [0, 0, 0]}], ["@he", {"torso": [10, 6, 0]}]]), lamp(7, 5, 6, 480)],
     shots=[CAM(0, [0, [6.9, 3.6, 5.5], [8.0, -2.6, 5.3], 40], ["@whispered+0.2", [7.1, 2.4, 5.6], [8.1, -2.6, 5.4], 38]), CAM("@we're", [0, [8.0, 8.2, 4.8], [5.3, 0.8, 4.2], 38], [1.6, [7.7, 7.2, 4.7], [5.3, 0.8, 4.2], 37])], sfx=[["giant_breath", 0.3, 0.2]], not_shown={"rob": "he says he is not here to rob"})
beat("We're hiding.\"", HALL, "film_hall", props=[toon("twig", *TW, 0, 4, wrapped=True, shake=1.2, faces=[[0, "terror"]], pose=[[0, {"torso": [6, 0, 0]}]]), lamp(7.4, 3, 6, 360)],
     shots=[CAM(0, [0, [8.0, 2.0, 5.6], [8.3, -2.6, 5.5], 31], [1.3, [8.1, 1.4, 5.6], [8.3, -2.6, 5.55], 29])], sfx=[["sting_low", "@hiding", 0.45]], not_shown={"hiding": "his face says it"})
beat("\"Hiding from who?\"", HALL, "film_hall", {"otto": [5.2, 0.8, -30]}, [F("otto", "sus"), F("otto", "worried", "@who")], props=[pup(3.0, 2.2, 0, -14, moves=[[0, "sit"]], head=[[0, [0, 0, 0]], ["@who", [0, 22, 0]]]), lamp(6, 6, 6, 420)],
     shots=[CAM(0, [0, [5.6, 11.6, 4.2], [4.3, 0.8, 3.6], 42], [1.1, [5.4, 10.4, 4.1], [4.3, 0.8, 3.6], 41])], not_shown={"hiding": "asking"})
beat("Mudge stared at the fireplace.", HALL, "film_hall", props=[toon("mudge", *MU, 0, -4, wrapped=True, faces=[[0, "worried"], ["@fireplace", "terror"]], pose=[[0, {"head": [0, 0, 0]}], ["@stared", {}], ["@stared+0.3", {"head": [0, 0, -46]}]]), lamp(11, 4, 5.5, 420)],
     shots=[CAM(0, [0, [11.2, 4.0, 4.4], [12.2, -2.2, 4.2], 40], [1.8, [11.5, 2.6, 4.4], [12.2, -2.2, 4.3], 36])], not_shown={"fireplace": "next shot"})
beat("\"Please tell me that fire is still lit.\"", HALL, "film_hall", {"otto": [5.2, 0.8, -16]}, [F("otto", "worried"), F("otto", "shock", "@still"), LOOK("otto", -36, 0, "@still")],
     props=[toon("mudge", *MU, 0, -10, wrapped=True, shake=1.0, faces=[[0, "terror"], ["@tell", "talk"], ["@that", "terror"]], pose=[[0, {"head": [0, 0, -46]}], ["@please+0.15", {"head": [0, 0, 8]}]]), lamp(8, 5, 6, 480)],
     shots=[CAM(0, [0, [11.4, 3.0, 4.5], [12.2, -2.2, 4.3], 36], ["@that", [11.5, 2.4, 4.5], [12.2, -2.2, 4.3], 35]), CAM("@fire", [0, [5.6, 10.0, 4.3], [4.5, 0.8, 3.8], 40], [1.6, [5.5, 8.0, 4.4], [4.9, 0.8, 4.0], 38])])

# ------------------------------------------------------------------ it is here
SNOWED = [prop("snow_pile", 0, -16.6, 0.4, 0, "snow", r=4.0, ry=2.2, h=1.5), prop("snow_pile", 0.6, -12.6, 0, 0, "snow", r=3.2, ry=2.2, h=0.5, seed=3)]
LOW = [prop("snow_pile", 0.4, -19.9, 0.4, 0, "snow", r=3.8, ry=1.0, h=1.2), prop("snow_pile", 0.2, -15.6, 0.3, 0, "snow", r=3.6, ry=1.5, h=0.35, seed=3), prop("snow_pile", 0.6, -12.6, 0, 0, "snow", r=3.2, ry=2.2, h=0.4, seed=5)]
LOW += [prop("hearth", 0, -18.2, 0.45, 0, "fire", w=4.2, keys=[[0, 0]], smoke=[[0, 0.4]], logs=False)]
COLD = SNOWED + [prop("hearth", 0, -18.2, 0.45, 0, "fire fireplace", w=4.2, keys=[[0, 0]], smoke=[[0, 0.8]])]
beat("It wasn't.", HALL, "film_hall_fire_dark", props=SNOWED + [prop("hearth", 0, -18.2, 0.45, 0, "fire", w=4.2, keys=[[0, 0.16], ["@wasn't", 0.12], ["@wasn't+0.35", 0]], smoke=[[0, 0.7]]), lamp(3, -6, 7, 320, "#7f9fe0", 1.5)],
     shots=[CAM(0, [0, [0.6, -3.0, 5.6], [0, -17, 5.8], 52], [1.8, [0.3, -7.6, 4.2], [0, -17, 4.0], 48])], sfx=[["sting_low", "@wasn't", 0.9], ["giant_breath", "@wasn't+0.4", 0.5]])
beat("Waffles started to growl.", HALL, "film_hall_fire_dark", {"otto": [2.6, -6.4, 10]}, [F("otto", "worried"), F("otto", "terror", "@growl")], props=COLD + [pup(0.0, -4.6, 0, 6, wag=0.0, moves=[[0, "stand"], ["@started-0.1", "growl"]]), lamp(1.0, 2.0, 5.0, 480, "#a9c0f2", 0.8)],
     shots=[CAM(0, [0, [0.9, 3.6, 3.2], [1.0, -5.0, 2.9], 46], ["@growl", [0.4, 1.8, 2.4], [0.2, -5.0, 2.1], 40], [2.4, [0.2, 0.6, 2.2], [0.0, -5.0, 1.8], 38])], sfx=[["giant_breath", "@started", 0.8], ["giant_breath", "@growl+0.5", 0.7]])
beat("Something heavy landed on the roof.", HOUSE, "film_snow",
     props=[prop("roof_thing", 9.6, -46, 38, 0, "something", [[0, 9.6, -46, 0, 74], ["@landed-0.10", 9.6, -46, 0, 74], ["@landed+0.10", 9.6, -45.4, 0, 37.6], ["@landed+0.22", 9.6, -45.4, 0, 38.6], ["@landed+0.36", 9.6, -45.4, 0, 38.0], [9, 9.6, -45.4, 0, 38.0]], scale=0.8, eyes=True),
            prop("puffs", 9.6, -43.5, 38.5, 0, "snow", at=["@landed+0.08", "@landed+0.14"], n=20, r=9, up=6, size=1.7, life=1.1)],
     shots=[CAM(0, [0, [4.0, -4.0, 27.0], [7.0, -46, 38.5], 48], ["@landed", [4.4, -8.0, 28.5], [8.2, -46, 40.0], 46], [3, [5.4, -15.0, 32.0], [9.4, -46, 42.6], 42], shake=0.03)], sfx=[["whoosh", "@heavy", 0.8], ["giant_step", "@landed+0.08", 1.0], ["giant_creak", "@roof", 0.8]])
GROUP = [toon("twig", 4.2, -2.4, 0, -10, wrapped=True, shake=1.2, faces=[[0, "terror"]], pose=[[0, {"head": [18, 0, 0]}]]), toon("mudge", -4.0, -2.6, 0, 12, wrapped=True, shake=1.0, faces=[[0, "scream"]], pose=[[0, {"head": [18, 0, 0]}]])]
beat("Ho. Ho. Ho.", HALL, "film_hall_black", {"otto": [0.6, 0.0, 0]}, [F("otto", "terror"), LOOK("otto", 0, -26)],
     props=GROUP + [pup(-1.0, 2.6, 0, 8, wag=0, moves=[[0, "growl"]], head=[[0, [24, 0, 0]]]), prop("chandelier", 0, -4.0, 19.0, 0, "chandelier", kick=[["w0", 9], ["w1", 10], ["w2", 12]], drop=5.2, lit=False), prop("puffs", 1.5, -2.0, 17.0, 0, "dust", at=["w0+0.05", "w1+0.05", "w2+0.05"], n=12, r=5, up=-3.0, size=0.45, life=1.1, color="#b9b3a6", alpha=0.6),
                    lamp(2, 8, 7, 1500, "#a9c0f2", 1.2), lamp(-6, -2, 9, 900, "#7f9fe0", 1.5), lamp(-3.5, 7, 6, 900, "#a9c0f2", 1.0), lamp(4, 2, 12.5, 1300, "#a9c0f2", 1.0)],
     shots=[CAM(0, [0, [2.2, 8.0, 3.4], [0.2, -5, 14.5], 56], [0.9, [2.1, 7.6, 3.3], [0.2, -5, 14.7], 55], shake=0.03),
            CAM("w1-0.05", [0, [0.4, 16.2, 9.6], [0.0, -1.6, 3.2], 51], [1.0, [0.3, 15.0, 9.2], [0.0, -1.6, 3.2], 50], shake=0.03),
            CAM("w2-0.05", [0, [0.9, 8.6, 4.4], [0.5, 0, 3.9], 42], [1.8, [0.7, 6.2, 4.4], [0.55, 0, 4.1], 39], shake=0.02)],
     sfx=[["giant_step", "w0", 0.9], ["giant_step", "w1", 0.9], ["giant_step", "w2", 1.0]])
B1, B2, B3 = [1.9, -18.9, 8, 0.25], [-0.2, -18.7, -5, -0.3], [-2.2, -19.0, 10, 0.3]
BLUE = [lamp(3.0, -9.0, 5.5, 1300, "#a9c0f2", 0.8), lamp(-5, -7, 8, 1000, "#7f9fe0", 1.5), lamp(3.0, -19.6, 3.0, 330, "#7fb0ff", 0.4), lamp(-3.0, -19.6, 3.0, 330, "#7fb0ff", 0.4), lamp(0.2, -14.2, 1.2, 60, "#a9c0f2", 0.6)]


def legs(*t): return prop("boots", 0, 0, 0.36, 0, "dark legs", legs=[[a] + b for a, b in t], top=9.5, dur=0.30)


def poof(*t): return prop("puffs", 0, -17.0, 1.0, 0, "soot snow", at=list(t), n=12, r=3.2, up=1.4, size=0.5, color="#aeb6c4", alpha=0.6)


beat("A big black boot came down the chimney.", HALL, "film_hall_fire_black", props=LOW + BLUE + [legs(["@boot-0.12", B1]), poof("@boot+0.16"), poof("w0+0.2")],
     shots=[CAM(0, [0, [-0.4, -5.4, 3.6], [0.2, -17, 3.9], 48], ["@boot-0.1", [-0.2, -6.6, 2.8], [0.8, -17, 3.2], 46], [2.6, [0.5, -9.0, 1.9], [1.5, -17, 2.2], 42], shake=0.014)], sfx=[["claw_scratch", 0.1, 0.6], ["giant_step", "@boot+0.16", 1.0], ["metal", "@boot+0.3", 0.4]])
beat("Then another.", HALL, "film_hall_fire_black", props=LOW + BLUE + [legs([-2, B1], ["@another-0.05", B2]), poof("@another+0.22")],
     shots=[CAM(0, [0, [1.2, -8.6, 2.0], [0.8, -17, 2.5], 44], [1.2, [0.8, -8.2, 2.0], [0.6, -17, 2.6], 44], shake=0.014)], sfx=[["giant_step", "@another+0.22", 1.0]])
beat("Then another.", HALL, "film_hall_fire_black", props=LOW + BLUE + [legs([-2, B1], [-2, B2], ["@another-0.05", B3]), poof("@another+0.22")],
     shots=[CAM(0, [0, [-0.6, -7.8, 2.2], [-0.3, -17, 2.9], 46], [1.8, [-0.3, -6.4, 2.7], [0, -17, 3.4], 48], shake=0.014)], sfx=[["giant_step", "@another+0.22", 1.0], ["sting_low", "@another+0.35", 0.7]])
B4, B5, B6 = [2.9, -16.3, 22, 0.2], [0.9, -16.0, -14, -0.2], [-1.2, -16.1, 12, 0.25]
B4, B5 = [0.85, -19.9, 14, 0.2], [-1.2, -20.0, -10, -0.2]
beat("Santa only has two.", HALL, "film_hall_fire_black", props=LOW + BLUE + [legs([-2, B1], [-2, B2], [-2, B3], ["@two+0.05", B4], ["@two+0.35", B5]), poof("@two+0.32", "@two+0.62"),
            prop("ns_eyes", 0, 0, 0, 0, "eyes", [[0, 0.3, -18.1, 0, 13.0], ["@two+0.85", 0.3, -18.1, 0, 13.0], ["@two+1.35", 0.3, -18.1, 0, 4.3], ["@two+1.45", 0.3, -18.1, 0, 4.6], [9, 0.3, -18.1, 0, 4.5]], head=True, keys=[[0, 0], ["@two+1.50", 0], ["@two+1.60", 1]], blink=["@two+1.95"]),
            prop("glove", 0, 0, 0, 90, "arm", [[0, -2.4, -20, 86, 3.4], ["@two+1.95", -2.4, -20, 86, 3.4], ["@two+2.20", -1.8, -15.0, 86, 3.3], ["@two+2.50", -0.8, -10.6, 84, 3.4], [9, -0.65, -9.8, 84, 3.5]], length=17, r=0.5, curl=0.35)],
     shots=[CAM(0, [0, [-2.2, -5.6, 3.4], [-0.3, -17, 2.8], 46], ["@two+0.7", [-1.2, -3.6, 3.7], [-0.1, -17, 3.4], 47]), CAM("@two+0.75", [0, [0.5, -3.6, 3.8], [0.2, -17, 3.9], 46], [2.6, [0.1, -5.2, 4.0], [0.2, -17, 4.1], 45], shake=0.018)],
     sfx=[["giant_step", "@two+0.35", 1.0], ["giant_step", "@two+0.65", 1.0], ["giant_creak", "@two+0.9", 0.8], ["sting_low", "@two+1.5", 1.0], ["giant_breath", "@two+1.6", 1.0], ["whoosh", "@two+2.1", 1.0]])
for b in beats[36:]:
    b["samples"] = 9                                            # dark scenes: cleaner shadows
SHOWN = {0: dict(home="the bedroom"), 1: dict(bed="the bedroom set"), 4: dict(hall="inside the town hall"), 7: dict(dog="Waffles"), 10: dict(road="the drive in front of the mansion"), 17: dict(dog="Waffles"), 18: dict(door="front doors"),
         22: dict(stairs="the grand staircase"), 24: dict(rope="in his teeth"), 25: dict(staircase="the grand staircase"), 30: dict(twig="wrapped"), 38: dict(landed="on the roof"), 40: dict(boot="boots", chimney="fireplace")}
for i, d in SHOWN.items():
    beats[i]["not_shown"] = dict(beats[i].get("not_shown", {}), **d)

json.dump({"title": "That's Not Santa", "caption_y": 0.70, "caption_y_beats": {}, "caption_hold": 0.45, "belly": False,
           "cast": {n: n for n in ("otto", "otto_out", "twig", "mudge", "mudge_m", "otto_mum", "otto_dad", "granny", "baker", "tilly")}, "beats": beats}, open(CLIP + "/plan.json", "w"), indent=1)
have = " ".join(b["text"] for b in beats).split()
want = open(CLIP + "/script.txt").read().split()
assert have == want, next((i, a, b) for i, (a, b) in enumerate(zip(have, want)) if a != b)
print(len(beats), "beats, words match the script")
