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
     [F("wren", "worried"), F("wren", "terror", "@never")], look="film_night",
     props=[dict(prop("film_lantern", 2.1, 6.4, 7.0, 0, "lantern", energy=420), path=[[0, 2.1, 6.4, 0, 7.0], [3, 2.1, 6.4, 0, 7.0]]),
            dict(giant(1, -66, 6, move="walk", pace=1.0), path=[[0, 1, -70, 0, 6], [2.6, 1, -55, 0, 5]])],
     shots=[CAM(0, [0, [1.0, 10.6, 5.2], [1.9, 5.0, 5.7], 44], ["@can", [0.4, 14.6, 3.4], [0.6, -8, 9.6], 58], ["@night+0.4", [0.1, 15.6, 3.0], [0.6, -10, 12.0], 58])],
     sfx=[["giant_step", 0.1, 0.8], ["giant_creak", 0.4, 0.4], ["giant_step", 1.05, 0.8], ["giant_step", 1.95, 0.8]])

# 1 out of the forest, then its face
beat("Because when the fog comes, the Hollow walks out of the forest and counts our lights.", V, {},
     look="film_night_air",
     props=[dict(giant(6, -128, 14, move="walk", pace=0.9, pose=[[0, {}], ["@forest", {}], ["@and", {"torso": [-20, 0, 0], "head": [26, 0, 0]}]]),
                 path=[[0, 6, -134, 0, 14], ["@forest+0.42", 4, -114, 0, 12], ["@and", 0, -60, 0, 5], [6, 0, -57, 0, 5]])],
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
            giant(0.1, -22, -35.6, 0, move="idle", ribs=False, pose=[[0, {"torso": [-30, 0, 0]}], ["@died", {"torso": [-30, 0, 0]}], ["@died+0.5", {"torso": [-16, 0, 0]}]])],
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

# 8 last night
beat("Last night, my little brother shook me awake.", R, {"wren": [-7.2, -3.4, 0], "tam": [-3.3, -3.9, 48]},
     [dict(who="wren", do="sleep", x=-7.2, y=-4.7, z=2.32, yaw=0, at=0, now=True), F("tam", "worried"), P("tam", "hold_forward", "@little", "worried"), F("tam", "terror", "@shook"),
      F("wren", "shock", "@awake")], look="film_room", props=[DOOR, OUT],
     shots=[CAM(0, [0, [-4.4, 3.2, 8.8], [-4.7, -4.8, 3.6], 54], ["@awake", [-4.7, 2.4, 8.5], [-4.9, -4.9, 3.6], 52], shake=0.012),
            CAM("@awake-0.12", [0, [-6.0, -2.7, 8.4], [-7.15, -5.9, 3.4], 40], [0.7, [-6.2, -3.1, 7.9], [-7.15, -5.95, 3.4], 38])],
     sfx=[["ui_scratch_0", "@shook", 0.25]])

# 9 the dark lantern
beat("Our lantern was out.", R, {}, look="film_room", props=[DOOR, OUT],
     shots=[CAM(0, [0, [2.4, -1.4, 6.2], [0.8, -7, 6.7], 46], [1.0, [1.9, -2.4, 6.4], [0.8, -7, 6.9], 44])])

# 10 the floor shakes
beat("The floor started to shake.", R, {"wren": [1.0, -2.6, 8], "tam": [-2.6, -1.4, -14]},
     [F("wren", "worried"), F("tam", "terror"), P("tam", "cover", "@started", "terror"), F("wren", "terror", "@shake")], look="film_room", props=[DOOR, OUT],
     shots=[CAM(0, [0, [-0.6, 10.2, 4.4], [-0.8, -3, 3.9], 48], [1.5, [-0.7, 8.8, 4.2], [-0.8, -3, 3.7], 48], shake=0.09)],
     sfx=[["giant_step", 0.02, 1.0], ["giant_step", 0.75, 1.0]])

# 11 fingers round the door
beat("Something scratched on our door.", R, {}, look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", open=[[0, 0], ["@something+0.1", 0], ["@scratched", 20], [2, 24]], shake=[["@scratched", "@door+0.4", 3]], glow=5000, key=3200),
            dict(prop("root_hand", 10.4, -7.1, 3.9, 180, "fingers", curl=[[0, 0.1], ["@scratched", 0.2], ["@door", 0.9]]), path=[[0, 13.6, -8.2, 180, 3.9], ["@something+0.15", 13.6, -8.2, 180, 3.9], ["@scratched+0.15", 10.5, -7.0, 180, 3.9], [3, 10.3, -7.0, 180, 3.9]]), OUT],
     shots=[CAM(0, [0, [4.6, 4.6, 4.6], [7.9, -8, 3.8], 46], [1.3, [5.8, 1.6, 4.4], [8.6, -8, 3.9], 46], shake=0.02)],
     sfx=[["giant_creak", 0.0, 0.4], ["claw_scratch", "@scratched", 0.9], ["claw_scratch", "@door", 0.9]])

# 12-13 the last match
beat("I had one match left.", R, {"wren": [0.9, -3.2, 0]}, [P("wren", "hold_forward", 0, "worried"), F("wren", "terror", "@match")], look="film_room",
     props=[DOOR, OUT, dict(prop("match_stick", -0.72, -1.0, 3.35, 0, "match"), scale=0.85)],
     shots=[CAM(0, [0, [-1.4, 4.6, 5.2], [0.6, -3, 4.1], 40], [1.2, [-1.0, 3.2, 4.9], [0.5, -3, 4.2], 38])])
beat("I struck it, and the light came back.", R, {"wren": [0.9, -3.2, 0], "tam": [-2.6, -2.6, -20]},
     [P("wren", "hold_forward", 0, "worried"), F("wren", "shock", "@struck+0.15"), F("tam", "terror"), F("tam", "shock", "@light"), F("wren", "happy", "@came"), F("tam", "happy", "@back")], look="film_room",
     props=[DOOR, LAMP(keys=[[0, 0], ["@light", 0], ["@light+0.25", 1.25], ["@came", 1.0]], fill=FILL), dict(prop("match_stick", -0.72, -1.0, 3.35, 0, "match", lit="@struck+0.1", energy=150), scale=0.85)],
     shots=[CAM(0, [0, [-1.0, 3.0, 4.9], [0.5, -3, 4.2], 38], ["@and", [-0.8, 2.4, 4.8], [0.5, -3, 4.2], 36]),
            CAM("@the", [0, [-1.2, 8.6, 5.2], [-0.4, -4, 4.4], 50], [1.2, [-1.0, 7.8, 5.0], [-0.4, -4, 4.4], 50])],
     sfx=[["match_strike", "@struck", 0.9], ["whoosh", "@light", 0.35]])

# 14 safe
beat("The scratching stopped. We were safe.", R, {"wren": [1.3, -2.4, -8], "tam": [-2.7, -1.6, -6]},
     [F("wren", "worried"), F("tam", "worried"), F("wren", "happy", "@were"), F("tam", "joy", "@safe")], look="film_room",
     props=[prop("room_door", 5.4, -7.9, 0, 0, "door", key=2600, key_color="#ffa257"), LIT],
     shots=[CAM(0, [0, [2.2, 1.2, 4.6], [7.6, -8, 3.9], 46], [1.0, [2.8, 0.2, 4.5], [7.6, -8, 3.9], 46]),
            CAM("@we", [0, [-0.8, 11.6, 5.0], [-0.7, -2.4, 4.3], 46], [1.0, [-0.8, 10.6, 4.9], [-0.7, -2.4, 4.3], 46])], sfx=[["door_close", 0.15, 0.6]])

# 15 at the window
beat("So I looked out the window and counted the lights.", R, {"wren": [-0.4, -5.6, 180]}, [F("wren", "neutral"), dict(who="wren", do="look", turn=14, nod=4, at="@window"), dict(who="wren", do="look", turn=-14, nod=4, at="@counted")],
     look="film_window", props=[DOOR, LIT],
     shots=[CAM(0, [0, [-1.6, -16.2, 5.9], [0.0, -6, 5.3], 42], ["@and", [-1.2, -14.4, 5.6], [-0.1, -6, 5.2], 40]),
            CAM("@counted", [0, [-0.4, -6.3, 5.6], [0.4, -40, -7.0], 66], [1.5, [-0.4, -7.6, 5.5], [0.4, -40, -7.0], 60])])

PROFILE = {"torso": [-10, 0, 0], "neck": [-14, 0, 0], "head": [22, 0, -78]}
# 16 one too many
beat("Forty-one.", V, {}, look="film_night", props=[giant(16, -128, -4, 0, move="still", ribs=False, pose=[[0, PROFILE]])],
     shots=[CAM(0, [0, [0, 22, 30], [6, -90, 14], 44], [1.0, [1.5, 6, 30], [9, -100, 18], 38], ease="linear")], sfx=[["sting_low", 0.0, 0.6]])

# 17
beat("But there are only forty houses.", R, {"wren": [-0.4, -5.6, 180]}, [F("wren", "worried"), F("wren", "terror", "@forty")], look="film_window", props=[DOOR, LIT],
     shots=[CAM(0, [0, [-0.75, -13.0, 5.2], [-0.4, -6, 4.9], 36], [1.7, [-0.6, -11.2, 5.0], [-0.4, -6, 4.8], 34])])

# 18 it blinks, turns, and it is at the glass
beat("And then, the last one blinked.", V, {}, look="film_night_air",
     props=[dict(giant(16, -128, -4, 0, move="still", ribs=False, blink=["@blinked"], pose=[[0, PROFILE], ["@blinked+0.45", PROFILE], ["@blinked+0.85", {"torso": [-20, 0, 0], "neck": [-20, 0, 0], "head": [30, 0, 0]}]]),
                 path=[[0, 16, -128, 0, -4], ["@blinked+1.15", 16, -128, 0, -4], ["@blinked+1.6", 13.6, -114, 0, -4], ["@blinked+2.3", 13.4, -112, 0, -4]])],
     shots=[CAM(0, [0, [6, -56, 32], [13.5, -122, 33], 30], ["@blinked+0.3", [9, -80, 34], [14.5, -124, 36], 26], ["@blinked+0.8", [10.5, -82, 34.5], [17.6, -124, 35.5], 28], ["@blinked+2.2", [11, -83, 34.5], [17.0, -118, 35.0], 30])],
     sfx=[["giant_creak", "@blinked+0.35", 0.8], ["sting_low", "@blinked+0.75", 0.9], ["giant_step", "@blinked+1.2", 1.0], ["giant_breath", "@blinked+1.25", 0.8]])

json.dump({"title": "The Hollow", "cast": {"wren": "wren", "tam": "tam", "finch": "finch"}, "beats": beats}, open(CLIP + "/plan.json", "w"), indent=1)
print(len(beats), "beats")
