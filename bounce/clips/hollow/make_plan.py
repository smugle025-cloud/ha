"""Writes plan.json for "The Hollow" (run in this folder: python make_plan.py $PWD). Film look: free cameras everywhere."""
import json
import re
import sys

CLIP = sys.argv[1]
V, R = "hollow_village", "hollow_room"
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


def beat(text, set_, place, do=(), **kw):
    kw.setdefault("life", [0, 0])
    beats.append(dict(text=text, set=set_, place=place, do=fix(text, list(do)), **fix(text, kw)))


def CAM(at, *keys, **kw):
    return dict(at=at, cam=[list(k) for k in keys], **kw)


def F(who, face, at=0): return dict(who=who, do="face", face=face, at=at, **({"now": True} if at == 0 else {}))


def P(who, pose, at=0, face=None, keep=True):
    d = dict(who=who, do="pose", pose=pose, at=at, keep=keep)
    if at == 0:
        d["now"] = True
    return dict(d, face=face) if face else d


def prop(kind, x, y, z=0.0, yaw=0, name=None, **args):
    d = dict(prop=kind, pos=[x, y, z], yaw=yaw)
    if name:
        d["name"] = name
    if args:
        d["args"] = args
    return d


def giant(x, y, z, yaw=0, **a): return prop("hollow", x, y, z, yaw, "hollow", **a)


DOOR = prop("room_door", 5.4, -7.9)
FILL = [1.0, 9.0, -1.0, 900]


def LAMP(**a): return prop("film_lantern", 0.8, -6.9, 7.9, 0, "lantern", **a)


LIT = LAMP(fill=FILL)
OUT = LAMP(keys=[[0, 0]], fill=FILL)

# 0 hook: the lantern right in our face, then the camera pulls back and IT is standing over the village
beat("In this village, your lantern can never go out at night.", V, {"wren": [-0.4, 3.2, 14]},
     [F("wren", "worried"), F("wren", "terror", "@never")], look="film_night", samples=14,
     props=[dict(prop("film_lantern", 2.1, 6.4, 7.0, 0, "lantern", energy=420), path=[[0, 2.1, 6.4, 0, 7.0], [3, 2.1, 6.4, 0, 7.0]]),
            dict(giant(1, -66, 6, move="walk", pace=1.0), path=[[0, 1, -70, 0, 6], [2.6, 1, -55, 0, 5]])],
     shots=[CAM(0, [0, [1.0, 10.6, 5.2], [1.9, 5.0, 5.7], 44], ["@can", [0.4, 14.6, 3.4], [0.6, -8, 9.6], 58], ["@night+0.4", [0.1, 15.6, 3.0], [0.6, -10, 12.0], 58])],
     sfx=[["giant_step", 0.1, 0.8], ["giant_creak", 0.4, 0.4], ["giant_step", 1.05, 0.8], ["giant_step", 1.95, 0.8]])

# 1 out of the forest, then its face
beat("Because when the fog comes, the Hollow walks out of the forest and counts our lights.", V, {},
     look="film_night_air",
     props=[dict(giant(6, -128, 14, move="walk", pace=0.9), path=[[0, 6, -134, 0, 14], ["@and+0.2", 4, -114, 0, 12]], hide="@and+0.04"),
            dict(giant(0, -60, 5, move="walk", pace=0.9, pose=[[0, {"torso": [-20, 0, 0], "head": [26, 0, 0]}]]), path=[[0, 0, -62, 0, 5], ["@and", 0, -60, 0, 5], [6, 0, -57, 0, 5]], show="@and+0.04")],
     shots=[CAM(0, [0, [-22, -87, 9.6], [2, -124, 31], 60], ["@forest+0.4", [-21, -88, 9.8], [2, -115, 30], 64]),
            CAM("@and", [0, [7, -24, 43], [0.5, -54, 47], 34], [1.4, [5, -27, 42], [0, -52, 47], 30])],
     sfx=[["giant_step", 0.4, 0.8], ["giant_creak", 0.9, 0.45], ["giant_step", 1.45, 0.85], ["giant_breath", "@and", 0.6]])

# 2 the whole village from above
beat("Forty houses. Forty lanterns.", V, {}, look="film_night_air",
     shots=[CAM(0, [0, [12, 26, 62], [2, -56, 2], 60], [1.8, [4, 10, 50], [0, -64, 5], 60], ease="linear")], sfx=[["whoosh", 0.0, 0.3]])

# 3 a dark house: it bends down to it
beat("If one is dark, it goes inside.", V, {}, look="film_night_dark",
     props=[giant(20, -44, 4, 0, move="idle", pose=[[0, {"torso": [-34, 0, 0]}],
            ["@goes", {"torso": [-66, 0, 0], "neck": [-18, 0, 0], "head": [40, 0, 0], "armL": [92, -8, 0], "armR": [84, 8, 0], "foreL": [16, 0, 0], "foreR": [16, 0, 0], "handL": [-20, 0, 0], "handR": [-20, 0, 0]}],
            ["@inside+0.5", {"torso": [-74, 0, 0], "armL": [104, -4, 0], "armR": [92, 4, 0], "foreL": [10, 0, 0], "foreR": [10, 0, 0], "handL": [-30, 0, 0], "handR": [-30, 0, 0]}]])],
     shots=[CAM(0, [0, [6, 10, 3.2], [18, -22, 15], 60], ["@inside+0.4", [8, 6, 3.0], [18.5, -21, 13], 60])],
     sfx=[["giant_creak", 0.2, 0.7], ["door_open", "@inside", 0.6], ["giant_breath", "@inside", 0.5]])

# 4 Mister Finch, and the flame that dies
beat("Last winter, Mister Finch fell asleep, and his lantern died.", R, {"finch": [-7.2, -3.4, 0]},
     [dict(who="finch", do="sleep", x=-7.2, y=-4.7, z=2.32, yaw=0, at=0, now=True)], look="film_finch", not_shown={"fell": "fell asleep"},
     props=[DOOR, LAMP(keys=[[0, 1], ["@lantern", 1], ["@lantern+0.12", 0.45], ["@lantern+0.24", 0.8], ["@died", 0.25], ["@died+0.18", 0]], fill=FILL),
            dict(giant(0.1, -22, -35.6, 0, move="idle", ribs=False), path=[[0, 0.1, -24, 0, -62], ["@died+0.1", 0.1, -24, 0, -50], ["@died+0.65", 0.1, -22, 0, -35.6], [9, 0.1, -21.6, 0, -35.4]])],
     shots=[CAM(0, [0, [-5.0, -1.3, 8.9], [-7.0, -5.5, 3.2], 50], ["@asleep+0.3", [-5.9, -2.6, 8.5], [-7.15, -5.8, 3.4], 42]),
            CAM("@and", [0, [2.2, 0.8, 5.4], [0.6, -7, 6.0], 48], [1.6, [1.6, -0.8, 5.5], [0.6, -7, 6.0], 48])],
     sfx=[["whoosh", "@lantern", 0.3], ["sting_low", "@died+0.05", 0.75]])

# 5 morning, nobody home
beat("In the morning, his house was empty.", R, {}, look="film_finch_dawn", not_shown={"house": "the empty room"},
     props=[prop("room_door", 5.4, -7.9, 0, 0, None, open=[[0, 72], [1.6, 78]]), OUT],
     shots=[CAM(0, [0, [-0.4, 7.6, 6.6], [-6.4, -4.6, 2.6], 54], [0.35, [-0.2, 7.4, 6.5], [-6.0, -4.6, 2.6], 54], [1.3, [1.6, 6.2, 5.6], [6.9, -8, 3.4], 54], [1.8, [1.9, 5.6, 5.4], [7.0, -8, 3.5], 54])], sfx=[["door_open", 0.1, 0.35]])

# 6 the new tree
beat("But there was a new tree in his yard.", V, {}, look="film_dawn", not_shown={"yard": "the garden with the tree"}, props=[prop("coat_tree", 14, -9.8, 0, -4, "tree", key=900)],
     shots=[CAM(0, [0, [-1, 9, 2.6], [12, -14, 6.4], 52], [1.7, [3.5, 9, 2.8], [13.5, -12, 6.6], 52])])

# 7 ... in his coat
beat("And it was wearing his coat.", V, {"wren": [9.6, -1.4, 6]}, [F("wren", "worried"), F("wren", "terror", "@coat")], look="film_dawn",
     props=[prop("coat_tree", 14, -9.8, 0, 6, "tree", sway=1.6, key=2200)],
     shots=[CAM(0, [0, [12.6, -1.6, 4.0], [14.0, -9.8, 3.2], 40], ["@his", [12.6, -2.4, 5.4], [14.0, -9.8, 7.0], 38], ["@coat+0.5", [12.9, -4.0, 6.2], [14.0, -9.8, 7.3], 38])],
     sfx=[["giant_creak", 0.1, 0.5], ["sting_low", "@coat", 0.7]])


KIDS = {"oda": [0.7, -4.4, 0], "wren": [3.8, -2.2, 48], "tam": [-2.4, -2.0, -46]}
# 8 nobody goes near it
beat("Nobody in the village would go near it.", V, {"bram": [13.4, 3.8, 182], "elsie": [9.6, 4.2, 180], "wren": [11.8, 0.2, 180], "tam": [8.3, 0.4, 180]},
     [F("bram", "worried"), F("elsie", "worried"), F("wren", "shock"), F("tam", "terror")], look="film_dawn",
     props=[prop("coat_tree", 20.5, -8.6, 0, 40, "tree"), prop("glow_lamp", 12, -6, 9, 0, None, energy=2600, color="#ffc9a4", radius=2.0)],
     shots=[CAM(0, [0, [10.6, -10.6, 5.4], [10.9, 2, 4.0], 52], [1.9, [10.7, -12.4, 5.6], [10.9, 2, 4.0], 52])])

# 9 grandma's rules
beat("So my grandma gave us three rules.", R, KIDS, not_shown={"gave": "she tells them the rules"}, do= [F("oda", "neutral"), F("wren", "worried"), F("tam", "worried"), P("oda", "wave", "@three")], look="film_room", props=[DOOR, LIT],
     shots=[CAM(0, [0, [0.5, 14.5, 6.2], [0.7, -3, 4.0], 56], [2.4, [0.6, 12.6, 5.8], [0.7, -3, 4.0], 55])])
beat("Rule one. Never let the flame die.", R, {"oda": [0.7, -4.2, 0]}, [F("oda", "sus"), dict(who="oda", do="nod", at="@one")], look="film_room", props=[DOOR, LIT],
     shots=[CAM(0, [0, [-0.8, 1.6, 4.9], [0.7, -4.2, 4.5], 40], [1.0, [-0.6, 1.0, 4.9], [0.7, -4.2, 4.6], 38]),
            CAM("@never", [0, [1.9, -3.7, 6.9], [0.8, -6.9, 7.0], 34], [1.4, [1.6, -4.4, 6.95], [0.8, -6.9, 6.95], 30])])
beat("Rule two. Never open the door, even if you know the voice.", R, {"oda": [0.7, -4.2, -10]}, [F("oda", "worried"), dict(who="oda", do="look", turn=-28, nod=2, at="@two")], look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", key=1500, key_color="#ffa257", glow=2600, shake=[["@even", "@even+0.25", 2.5], ["@voice", "@voice+0.3", 3.5]]), LIT],
     shots=[CAM(0, [0, [3.0, 1.4, 4.7], [0.6, -4.2, 4.5], 40], [0.9, [2.8, 0.9, 4.7], [0.6, -4.2, 4.55], 38]),
            CAM("@never", [0, [4.6, 5.4, 4.8], [7.4, -8, 3.8], 46], [2.0, [6.4, 0.6, 4.2], [7.7, -8, 3.6], 44])],
     sfx=[["wood_knock", "@even", 0.45], ["wood_knock", "@voice", 0.6]])
beat("Rule three. Never, ever count the lights yourself.", R, {"oda": [0.7, -4.2, 8]}, [F("oda", "worried"), F("oda", "terror", "@never")], look="film_room", props=[DOOR, LIT],
     shots=[CAM(0, [0, [0.0, 0.9, 4.9], [0.7, -4.2, 4.6], 38], ["@ever", [0.3, -0.9, 4.8], [0.7, -4.2, 4.65], 34]),
            CAM("@count", [0, [-0.5, -6.3, 5.6], [5, -40, -7.0], 66], [1.4, [-0.4, -7.6, 5.5], [5, -40, -7.0], 60])])
beat("I asked her why, but she wouldn't tell me.", R, {"oda": [1.8, -3.4, -34], "wren": [-1.9, -2.6, -66]}, [F("oda", "worried"), F("wren", "worried"), dict(who="oda", do="look", turn=-20, nod=18, at="@but"), F("oda", "sad", "@but"), F("wren", "sus", "@tell")],
     look="film_room", props=[DOOR, LIT],
     shots=[CAM(0, [0, [-0.2, 10.4, 5.2], [0.0, -3, 4.1], 54], [2.4, [-0.1, 9.0, 5.0], [0.0, -3, 4.1], 53])])

# 8 last night
beat("Last night, my little brother shook me awake.", R, {"wren": [-7.2, -3.4, 0], "tam": [-3.3, -3.9, 48]},
     [dict(who="wren", do="sleep", x=-7.2, y=-4.7, z=2.2, yaw=0, at=0, now=True), F("tam", "worried"), P("tam", "hold_forward", "@little", "worried"), F("tam", "terror", "@shook"),
      F("wren", "shock", "@awake")], look="film_room", props=[DOOR, OUT],
     shots=[CAM(0, [0, [-4.4, 3.2, 8.8], [-4.7, -4.8, 3.6], 54], ["@awake", [-4.7, 2.4, 8.5], [-4.9, -4.9, 3.6], 52], shake=0.012),
            CAM("@awake-0.12", [0, [-6.0, -2.7, 8.4], [-7.15, -5.9, 3.4], 40], [0.7, [-6.2, -3.1, 7.9], [-7.15, -5.95, 3.4], 38])],
     sfx=[["ui_scratch_0", "@shook", 0.25]])

# the dark lantern
beat("Our lantern was out.", R, {}, look="film_room", props=[DOOR, OUT],
     shots=[CAM(0, [0, [2.4, -1.4, 6.2], [0.8, -7, 6.7], 46], [1.2, [1.9, -2.4, 6.4], [0.8, -7, 6.9], 44])])

# the floor shakes
beat("The floor started to shake.", R, {"wren": [1.0, -2.6, 8], "tam": [-2.6, -1.4, -14]},
     [F("wren", "worried"), F("tam", "worried"), P("tam", "cover", "@started", "terror"), F("wren", "terror", "@shake")], look="film_room", props=[DOOR, OUT],
     shots=[CAM(0, [0, [-0.6, 10.2, 4.4], [-0.8, -3, 3.9], 48], [1.5, [-0.7, 8.8, 4.2], [-0.8, -3, 3.7], 48], shake=0.09)],
     sfx=[["giant_step", 0.02, 1.0], ["giant_step", 0.8, 1.0]])

# it walks between the houses
beat("Through the window, I saw it walking between the houses.", R, {"wren": [-0.4, -5.6, 180], "tam": [-3.9, -5.3, 188]}, [F("wren", "worried"), F("tam", "terror"), F("wren", "terror", "@saw")], look="film_window_dark", not_shown={"walking": "the giant walks between the houses"},
     props=[DOOR, OUT, dict(giant(14, -96, -13, 90, move="walk", pace=0.95, pose=[[0, {"head": [12, 0, 18], "torso": [-6, 0, 0]}]]), path=[[0, 13, -94, 42, -13], [2.4, -5, -84, 42, -13]])],
     shots=[CAM(0, [0, [-1.6, -15.4, 5.7], [-0.6, -6, 5.0], 42], [0.9, [-1.4, -14.2, 5.5], [-0.6, -6, 5.0], 40]),
            CAM("@it", [0, [-0.5, -7.0, 5.0], [1.0, -40, 8.0], 60], [1.4, [-0.5, -7.9, 5.1], [0.0, -40, 8.5], 58])],
     sfx=[["giant_step", 0.3, 0.7], ["giant_step", 1.35, 0.8], ["giant_creak", "@walking", 0.4]])
beat("It was taller than the trees.", V, {}, look="film_night",
     props=[dict(giant(1, -34, 1, move="walk", pace=0.9), path=[[0, 1, -40, 0, 1], [2.0, 1, -25, 0, 0]])],
     shots=[CAM(0, [0, [-3.6, 5.2, 1.6], [0.6, -22, 14], 66], ["@trees", [-3.4, 5.8, 1.5], [0.8, -20, 27], 70])],
     sfx=[["giant_step", 0.15, 1.0], ["giant_breath", 0.4, 0.5], ["giant_step", 1.2, 1.0]])


# it counts: a finger on every lantern
def TAP(word, lx, ly, lz, cam, look, yaw, hx, hz, lampe=260):
    beat(word, V, {}, look="film_night",
         props=[dict(prop("root_hand", lx + hx, ly + 1.2, lz + hz, yaw, "finger", curl=[[0, 0.0], [0.5, 0.5]]), scale=1.5,
                     path=[[0, lx + hx * 2.2, ly + 1.4, yaw, lz + hz + 1.6, 0, 1.5], [0.32, lx + hx, ly + 1.0, yaw, lz + hz, 0, 1.5], [3, lx + hx * 0.96, ly + 1.0, yaw, lz + hz, 0, 1.5]]),
                prop("glow_lamp", lx + hx * 0.6, ly + 5, lz + 5, 0, None, energy=700, color="#ff9238", radius=1.0, keys=[[0, 0.1], [0.35, 1]])],
         shots=[CAM(0, [0, cam, look, 44], [1.1, [cam[0] * 0.8 + look[0] * 0.2, cam[1] * 0.8 + look[1] * 0.2, cam[2] * 0.8 + look[2] * 0.2], look, 42])],
         sfx=[["wood_knock", 0.32, 0.6], ["giant_creak", 0.0, 0.3]])


TAP("Thirty-seven.", -14.95, -11.1, 5.4, [-11.2, -1.6, 5.2], [-14.9, -11.6, 5.3], 180, 7.4, 0.2)
TAP("Thirty-eight.", 24.4, -15.8, 5.8, [19.0, -7.2, 4.6], [24.0, -16.2, 5.6], 0, -7.4, 0.2)
TAP("Thirty-nine.", 5.3, -39.5, 9.0, [8.2, -30.6, 8.0], [5.2, -40, 8.9], 180, 7.4, 0.2)

# it stops
beat("Then it stopped, right outside our house.", R, {}, look="film_room", not_shown={"house": "we are inside it"},
     props=[DOOR, OUT, dict(giant(0.8, -26, -17.5, 0, move="still"), path=[[0, 5, -31, 0, -17.5], ["@stopped", 0.9, -23.5, 0, -17.5], [9, 0.8, -23.2, 0, -17.5]]),
            prop("glow_lamp", 0.8, -9.6, 6.5, 0, None, energy=1500, color="#ff8a30", radius=1.2, keys=[[0, 0], ["@stopped", 1]], flicker=0.15)],
     shots=[CAM(0, [0, [-1.6, 7.6, 5.0], [0.9, -8, 4.9], 48], [2.0, [-1.0, 4.8, 5.0], [0.9, -8, 5.1], 46], shake=0.03)],
     sfx=[["giant_step", 0.0, 1.0], ["giant_step", "@stopped", 1.0], ["giant_creak", "@outside", 0.6]])
beat("We hid behind the bed, and nobody breathed.", R, {"wren": [-5.6, 5.9, 176, 1.4], "tam": [-9.1, 5.9, 184, 0.9]}, [F("wren", "worried"), F("tam", "terror"), F("tam", "sob", "@nobody"), F("wren", "terror", "@nobody")], look="film_window_dark", not_shown={"bed": "the big bed they hide behind"},
     props=[DOOR, OUT, prop("glow_lamp", -0.5, -6.6, 5.6, 0, None, energy=1100, color="#ff8a30", radius=1.0, keys=[[0, 0.3], [0.9, 1], [2.2, 0.35]], flicker=0.2),
            prop("glow_lamp", -7.2, -1.2, 8.6, 0, None, energy=1200, color="#86a6ea", radius=1.0)],
     shots=[CAM(0, [0, [-7.0, -6.6, 6.7], [-7.3, 5, 3.2], 58], [2.6, [-7.2, -5.2, 6.2], [-7.3, 5, 3.2], 57])], sfx=[["giant_breath", 0.3, 0.7]])

# scratching, knocking, a voice
beat("Something scratched on our door.", R, {}, look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", open=[[0, 0], ["@something+0.1", 0], ["@scratched", 13], [2, 15]], shake=[["@scratched", "@door+0.4", 3]], glow=5000, key=9000),
            dict(prop("root_hand", 10.4, -7.1, 3.9, 180, "fingers", curl=[[0, 0.1], ["@scratched", 0.2], ["@door", 0.9]]), path=[[0, 13.6, -8.2, 180, 3.9], ["@something+0.15", 13.6, -8.2, 180, 3.9], ["@scratched+0.15", 10.5, -7.0, 180, 3.9], [3, 10.3, -7.0, 180, 3.9]]), OUT],
     shots=[CAM(0, [0, [4.6, 4.6, 4.6], [7.9, -8, 3.8], 46], [1.4, [5.8, 1.6, 4.4], [8.6, -8, 3.9], 46], shake=0.02)],
     sfx=[["giant_creak", 0.0, 0.4], ["claw_scratch", "@scratched", 0.9], ["claw_scratch", "@door", 0.9]])
beat("And then, it knocked.", R, {}, look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", glow=4200, key=9000, shake=[["@knocked", "@knocked+0.2", 4], ["@knocked+0.32", "@knocked+0.52", 5], ["@knocked+0.64", "@knocked+0.9", 7]]), OUT],
     shots=[CAM(0, [0, [6.2, 2.2, 1.6], [7.5, -8, 4.4], 48], ["@knocked", [6.4, 1.0, 1.7], [7.5, -8, 4.5], 48], [1.9, [6.6, -0.6, 1.9], [7.5, -8, 4.6], 48], shake=0.02)],
     sfx=[["wood_knock", "@knocked", 1.0], ["wood_knock", "@knocked+0.32", 1.0], ["wood_knock", "@knocked+0.64", 1.0]])
beat("Let me in, children. It is so cold out here.", V, {}, look="film_night_dark",
     props=[prop("coat_tree", 22.4, -9.6, 0, 172, "tree", sway=2.0, ember=1.4), prop("glow_lamp", 28, 0, 10, 0, None, energy=4200, color="#8fb0ff", radius=1.5),
            prop("glow_lamp", 19.4, -13.6, 8.4, 0, None, energy=420, color="#8fb0ff", radius=0.8)],
     shots=[CAM(0, [0, [27.4, 5.8, 5.4], [21.8, -13, 5.2], 48], [1.3, [26.6, 3.8, 5.4], [21.8, -13, 5.2], 46]),
            CAM("@it", [0, [21.6, -14.9, 3.6], [22.4, -9.4, 6.6], 66], [1.8, [21.8, -14.2, 4.6], [22.4, -9.4, 6.9], 60], shake=0.01)],
     sfx=[["giant_creak", 0.1, 0.35], ["giant_breath", "@it-0.2", 0.35]])
beat("It was Mister Finch's voice.", R, {"wren": [1.4, -1.6, 12], "tam": [-1.5, -2.9, -6]}, [F("wren", "worried"), F("tam", "worried"), F("wren", "terror", "@finch's"), F("tam", "shock", "@finch's")], look="film_room", props=[DOOR, OUT],
     shots=[CAM(0, [0, [-0.4, 6.4, 5.0], [0.4, -2, 4.4], 42], [1.5, [0.2, 4.6, 4.9], [0.6, -2, 4.5], 40])])
beat("My brother reached for the handle.", R, {"tam": [6.0, -5.9, -80]}, [F("tam", "blank"), P("tam", "hold_forward", "@reached")], look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", glow=5000, key=1800, open=[[0, 5], [2, 9]]), OUT, prop("glow_lamp", 9.0, -7.2, 3.4, 0, None, energy=240, color="#ff8a30", radius=0.4, flicker=0.2)],
     shots=[CAM(0, [0, [8.0, 4.2, 4.6], [7.5, -7, 3.7], 48], [1.4, [7.6, 3.0, 4.5], [7.1, -7, 3.7], 47])], sfx=[["giant_creak", 0.2, 0.4]])
beat("I pulled him back and grabbed our last match.", R, {"wren": [1.9, -2.6, -14], "tam": [6.6, -3.6, 52]}, [F("wren", "terror"), F("tam", "shock"), dict(who="tam", do="slide", dist=1.7, dur=0.4, at="@pulled"), F("tam", "terror", "@pulled+0.3"), P("wren", "hold_forward", 0),
      P("wren", "hold_forward", "@grabbed", "worried")], look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", glow=5000, key=1200, open=[[0, 9], [2, 12]]), OUT],
     shots=[CAM(0, [0, [3.9, 10.8, 5.0], [4.3, -3, 3.8], 53], [0.9, [3.4, 9.6, 4.9], [3.5, -3, 3.8], 52], shake=0.03)], sfx=[["whoosh", "@pulled", 0.5]])

MATCH = lambda **a: dict(prop("match_stick", -0.72, -1.0, 3.35, 0, "match", **a), scale=0.85)
HOLD = {"wren": [0.9, -3.2, 0]}
beat("I struck it once. Nothing.", R, HOLD, [P("wren", "hold_forward", 0, "worried"), F("wren", "shock", "@once"), F("wren", "worried", "@nothing")], look="film_room",
     props=[DOOR, OUT, MATCH(sparks=["@struck+0.1", "@once+0.15"], energy=170)],
     shots=[CAM(0, [0, [-1.4, 4.6, 5.2], [0.6, -3, 4.1], 40], [1.9, [-1.0, 3.4, 4.9], [0.5, -3, 4.2], 38])], sfx=[["match_strike", "@struck", 0.35], ["match_strike", "@once", 0.35]])
beat("I struck it twice. Nothing.", R, HOLD, [P("wren", "hold_forward", 0, "worried"), F("wren", "terror", "@nothing")], look="film_room",
     props=[DOOR, OUT, MATCH(sparks=["@struck+0.1", "@twice+0.15"], energy=170)],
     shots=[CAM(0, [0, [-2.6, 0.9, 4.6], [-0.5, -1.4, 4.0], 40], [1.9, [-2.2, 0.7, 4.6], [-0.2, -1.8, 4.1], 40])], sfx=[["match_strike", "@struck", 0.35], ["match_strike", "@twice", 0.35], ["giant_creak", "@nothing", 0.4]])
beat("The door creaked open.", R, {}, look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", glow=9000, key=5000, open=[[0, 10], ["@creaked", 16], [1.7, 84]]), OUT,
            dict(prop("coat_tree", 7.6, -10.6, -2.6, 0, "tree", sway=2.0, ember=2.4), path=[[0, 7.6, -11.6, 0, -2.6], [2.2, 7.5, -9.9, 0, -2.6]]),
            prop("glow_lamp", 7.2, -5.6, 8.6, 0, None, energy=300, color="#8fb0ff", radius=0.8)],
     shots=[CAM(0, [0, [5.4, 3.4, 4.2], [7.6, -8, 4.3], 48], [1.8, [6.4, 0.2, 4.3], [7.5, -8.6, 4.5], 46], shake=0.015)], sfx=[["door_open", 0.1, 0.8], ["giant_creak", 0.3, 0.9], ["sting_low", "@open+0.2", 0.7]])
beat("I struck it one last time, and the light came back.", R, {"wren": [0.9, -3.2, 0], "tam": [-2.6, -2.6, -20]},
     [P("wren", "hold_forward", 0, "terror"), F("wren", "shock", "@struck+0.35"), F("tam", "terror"), F("tam", "shock", "@light"), F("wren", "happy", "@came"), F("tam", "happy", "@back")], look="film_room",
     props=[DOOR, LAMP(keys=[[0, 0], ["@light", 0], ["@light+0.25", 1.25], ["@came", 1.0]], fill=FILL), MATCH(lit="@struck+0.2", energy=150)],
     shots=[CAM(0, [0, [-1.0, 3.0, 4.9], [0.5, -3, 4.2], 38], ["@and", [-0.8, 2.4, 4.8], [0.5, -3, 4.2], 36]),
            CAM("@the", [0, [-1.2, 8.6, 5.2], [-0.4, -4, 4.4], 50], [1.4, [-1.0, 7.8, 5.0], [-0.4, -4, 4.4], 50])],
     sfx=[["match_strike", "@struck", 0.9], ["whoosh", "@light", 0.35]])

# it lets go
beat("The long fingers let go of the door.", R, {}, look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", open=[[0, 24], ["@let", 22], ["@go+0.4", 0]], glow=2500, key=2600, key_color="#ffa257"),
            dict(prop("root_hand", 10.3, -7.0, 3.9, 180, "fingers", curl=[[0, 0.9], ["@let", 0.9], ["@go", 0.0]]), path=[[0, 10.3, -7.0, 180, 3.9], ["@let", 10.3, -7.0, 180, 3.9], ["@go+0.3", 14.4, -8.4, 180, 3.9]]), LIT],
     shots=[CAM(0, [0, [6.2, 3.4, 4.6], [9.6, -8, 4.6], 50], [1.8, [6.0, 4.0, 4.6], [9.2, -8, 4.4], 50])], sfx=[["claw_scratch", "@let", 0.6], ["door_close", "@go+0.35", 0.8]])
beat("The scratching stopped. The footsteps walked away.", R, {}, look="film_room", not_shown={"walked": "the giant walks away outside"},
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", key=2600, key_color="#ffa257"), LIT, dict(giant(4, -60, -15, 180, move="walk", pace=0.9), path=[[0, 6, -56, 180, -16], [3.4, -2, -98, 180, -11]])],
     shots=[CAM(0, [0, [2.2, 1.2, 4.6], [7.6, -8, 3.9], 46], [1.0, [2.8, 0.2, 4.5], [7.6, -8, 3.9], 46]),
            CAM(1.2, [0, [-0.5, -7.0, 5.0], [-0.4, -40, 7.0], 60], [1.6, [-0.5, -7.9, 5.1], [-0.8, -40, 8.0], 58])],
     sfx=[["giant_step", 1.3, 0.8], ["giant_step", 2.2, 0.5], ["giant_step", 2.9, 0.3]])
beat("We were safe.", R, {"wren": [1.3, -2.4, -8], "tam": [-2.7, -1.6, -6]}, [F("wren", "worried"), F("tam", "worried"), F("wren", "happy", "@were"), F("tam", "joy", "@safe")], look="film_room", props=[DOOR, LIT],
     shots=[CAM(0, [0, [-0.8, 12.2, 5.0], [-0.85, -2.4, 4.1], 51], [1.3, [-0.8, 11.2, 4.9], [-0.85, -2.4, 4.1], 51])])
beat("My brother fell asleep in seconds.", R, {"tam": [-7.2, -3.4, 0]}, [dict(who="tam", do="sleep", x=-7.2, y=-4.8, z=2.2, yaw=0, at=0, now=True)], look="film_room", not_shown={"fell": "fell asleep"},
     props=[DOOR, LIT, prop("glow_lamp", -4.6, -2.6, 8.4, 0, None, energy=420, color="#ffab66", radius=1.0)],
     shots=[CAM(0, [0, [-4.8, -1.4, 8.8], [-7.0, -5.5, 3.2], 48], [1.5, [-5.6, -2.4, 8.5], [-7.15, -5.8, 3.4], 42])])
beat("But I couldn't stop thinking about the other houses.", R, {"wren": [-1.6, -2.4, -24]}, [F("wren", "worried"), dict(who="wren", do="look", turn=26, nod=0, at="@thinking"), F("wren", "sad", "@about")], look="film_room", props=[DOOR, LIT],
     shots=[CAM(0, [0, [-2.4, 6.8, 5.0], [-0.9, -3, 4.5], 42], [1.9, [-2.1, 5.4, 4.9], [-0.9, -3, 4.6], 40])])

# at the window
WIN = {"wren": [-0.4, -5.6, 180]}
beat("So I went to the window, and I counted the lights.", R, WIN, [F("wren", "neutral"), dict(who="wren", do="look", turn=14, nod=4, at="@and"), F("wren", "sus", "@counted")], look="film_window", props=[DOOR, LIT],
     shots=[CAM(0, [0, [-1.6, -16.2, 5.9], [0.0, -6, 5.3], 42], ["@and", [-1.2, -14.4, 5.6], [-0.1, -6, 5.2], 40]),
            CAM("@counted", [0, [-0.4, -6.3, 5.6], [0.4, -40, -7.0], 66], [1.5, [-0.4, -7.6, 5.5], [0.4, -40, -7.0], 60])])
beat("Ten. Twenty. Thirty. Forty.", V, {}, look="film_night_air",
     shots=[CAM(0, [0, [2, 6, 34], [-24, -52, 2], 52], [0.5, [0, 3, 33], [-25, -52, 2], 51]),
            CAM("@twenty", [0, [0, 4, 36], [28, -56, 2], 52], [0.5, [2, 1, 35], [29, -56, 2], 51]),
            CAM("@thirty", [0, [-30, -8, 44], [-62, -80, 2], 54], [0.7, [-32, -12, 43], [-63, -80, 2], 53]),
            CAM("@forty", [0, [4, 34, 84], [0, -62, 0], 66], [1.3, [3, 26, 78], [0, -64, 2], 65])], sfx=[["wood_knock", "@ten", 0.3], ["wood_knock", "@twenty", 0.3], ["wood_knock", "@thirty", 0.3], ["wood_knock", "@forty", 0.4]])

PROFILE = {"torso": [-10, 0, 0], "neck": [-14, 0, 0], "head": [22, 0, -78]}
FRONT = {"torso": [-20, 0, 0], "neck": [-20, 0, 0], "head": [30, 0, 0]}
beat("Forty-one.", V, {}, look="film_night", props=[giant(16, -128, -4, 0, move="still", ribs=False, pose=[[0, PROFILE]])],
     shots=[CAM(0, [0, [0, 22, 30], [6, -90, 14], 44], [1.3, [1.8, 4, 30], [9.4, -101, 18.5], 37], ease="linear")], sfx=[["sting_low", 0.0, 0.6]])
beat("But there are only forty houses.", R, WIN, [F("wren", "worried"), F("wren", "terror", "@forty")], look="film_window", props=[DOOR, LIT],
     shots=[CAM(0, [0, [-0.75, -13.0, 5.2], [-0.4, -6, 4.9], 36], [1.8, [-0.6, -11.2, 5.0], [-0.4, -6, 4.8], 34])])
beat("That's when I finally understood rule three.", R, {"oda": [0.7, -4.2, 4]}, [F("oda", "terror"), dict(who="oda", do="look", turn=0, nod=-4, at="@rule")], look="film_room", props=[DOOR, OUT, prop("glow_lamp", 2.6, -1.4, 2.0, 0, None, energy=260, color="#ff9a45", radius=0.4, flicker=0.25)],
     shots=[CAM(0, [0, [-0.2, 2.6, 4.7], [0.7, -4.2, 4.6], 38], [2.4, [0.4, -0.6, 4.7], [0.7, -4.2, 4.65], 32])], sfx=[["giant_breath", 0.4, 0.3]])
beat("When you count the lights, one of them counts you.", V, {}, look="film_night_air", props=[giant(16, -128, -4, 0, move="still", ribs=False, pose=[[0, PROFILE]])],
     shots=[CAM(0, [0, [2, 0, 31], [10, -104, 20], 40], [2.4, [5, -46, 32], [13, -120, 30.5], 32], ease="linear")], sfx=[["giant_creak", "@counts", 0.4]])
beat("And then, the last one blinked.", V, {}, look="film_night_air", props=[giant(16, -128, -4, 0, move="still", ribs=False, blink=["@blinked"], pose=[[0, PROFILE]])],
     shots=[CAM(0, [0, [6, -56, 32], [13.5, -122, 33], 30], ["@blinked+0.3", [9, -80, 34], [14.5, -124, 36], 26], [3, [9.2, -81, 34], [14.6, -124, 36], 26])], sfx=[["wood_knock", "@blinked", 0.6]])
beat("It turned around.", V, {}, look="film_night_air", props=[giant(16, -128, -4, 0, move="still", ribs=False, pose=[[0, PROFILE], ["@turned", PROFILE], ["@around+0.25", FRONT]])],
     shots=[CAM(0, [0, [9.2, -81, 34], [14.6, -124, 36], 26], ["@around+0.3", [10.5, -82, 34.5], [17.6, -124, 35.5], 28], [3, [10.6, -83, 34.5], [17.6, -124, 35.5], 28])], sfx=[["giant_creak", "@turned", 0.9]])
beat("Forty-two.", V, {}, look="film_night_air",
     props=[dict(giant(16, -128, -4, 0, move="still", ribs=False, pose=[[0, FRONT]]), path=[[0, 16, -128, 0, -4], [0.75, 16, -127, 0, -4], [1.2, 13.6, -114, 0, -4], [2.6, 13.3, -111.6, 0, -4]])],
     shots=[CAM(0, [0, [10.6, -82, 34.5], [17.6, -124, 35.5], 28], [2.4, [11, -83, 34.5], [17.0, -118, 35.0], 30], shake=0.04)],
     sfx=[["sting_low", 0.0, 0.6], ["giant_step", 0.8, 1.0], ["giant_breath", 0.75, 1.0], ["sting_low", 0.95, 1.0]])

json.dump({"title": "The Hollow", "caption_y": 0.70, "caption_y_beats": {"0": 0.80, "12": 0.86, "42": 0.80, "43": 0.80}, "caption_hold": 0.45, "belly": False,
           "cast": {n: n for n in ("wren", "tam", "finch", "oda", "bram", "elsie")}, "beats": beats}, open(CLIP + "/plan.json", "w"), indent=1)
have = " ".join(b["text"] for b in beats).split()
want = open(CLIP + "/script.txt").read().split()
assert have == want, next((i, a, b) for i, (a, b) in enumerate(zip(have, want)) if a != b)
print(len(beats), "beats, words match the script")
