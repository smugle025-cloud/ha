"""Writes plan.json for "the 301st bell" PART 2 (run from bounce/: python clips/bell301_p2/make_plan.py clips/bell301_p2)."""
import json
import os
import re
import sys

CLIP = sys.argv[1]


def W(text, word, n=0, off=""):
    ws = [re.sub(r"[^a-z0-9']", "", x.lower()) for x in text.split()]
    idx = [i for i, x in enumerate(ws) if x == word.lower()]
    return "w%d%s" % (idx[n], off)


beats = []


def beat(text, set_, place, do=(), **kw):
    b = dict(text=text, set=set_, place=place, do=[])
    for d in do:
        d = dict(d)
        if isinstance(d.get("at"), str) and not d["at"].startswith("w"):
            word, *rest = d["at"].split("|")
            d["at"] = W(text, word, int(rest[0]) if rest else 0)
        b["do"].append(d)
    for s in kw.get("shots", []):
        if isinstance(s.get("at"), str) and not s["at"].startswith("w"):
            s["at"] = W(text, s["at"])
    for s in kw.get("signs", []):
        if isinstance(s.get("show"), str) and not s["show"].startswith("w"):
            s["show"] = W(text, s["show"])
    b.update(kw)
    beats.append(b)


def F(who, face, at=0): return dict(who=who, do="face", face=face, at=at)
def P(who, pose, at=0, face=None, keep=False):
    d = dict(who=who, do="pose", pose=pose, at=at)
    if face: d["face"] = face
    if keep: d["keep"] = True
    return d
def SH(on, size="medium", height="chest", az=0, at=0, **kw):
    d = dict(on=on, size=size, height=height, az=az, at=at); d.update(kw); return d
def SIGN(text, show=0, pos=None, over=None, color="#f8fafc", size=1.0, sfx=None, hide=None):
    d = {"text": text, "show": show, "color": color, "size": size}
    if pos: d["pos"] = pos
    if over: d["over"] = over
    if sfx: d["sfx"] = sfx
    if hide is not None: d["hide"] = hide
    return d


RED, PURPLE, WHITE = "#ef4444", "#a855f7", "#f8fafc"
SQ, PO, CR = "bell_square", "porch", "classroom"
TOWER = {"prop": "clock_tower", "name": "tower", "pos": [0, -30, 0], "yaw": 0}
FAR_TOWER = {"prop": "clock_tower", "name": "tower", "pos": [26, -150, -14], "yaw": 0, "scale": 1.3}


def BELL(dur, period=0.55, amp=28):
    keys, t, k = [], 0.0, 0
    while t < dur + period:
        keys.append([round(t, 2), 0, -30, 0, 41.4, amp if k % 2 == 0 else -amp])
        t += period
        k += 1
    return {"prop": "tower_bell", "name": "bell", "pos": [0, -30, 41.4], "yaw": 0, "path": keys}


CROWD = {"mia": [-6.5, -2.0, 15], "theo": [-2.5, -4.0, 5], "lily": [2.5, -3.5, -5], "mom": [6.5, -1.5, -15],
         "gary": [9.5, -4.5, -25]}


def LOOKUP(names, at=0):
    return [dict(who=n, do="look", nod=-25, at=at) for n in names]


PORCH = {"me": [-0.5, -3.0, 0], "grandpa": [-5.5, -3.5, 10]}
GLOW_ON = {"prop": "porch_glow", "name": "light", "pos": [-11.7, 4.2, 6.0], "yaw": 0}
EYES = {"prop": "dark_eyes", "name": "eyes", "pos": [-12.1, 6.5, 4.6], "yaw": 90}
HOUSE = [{"name": "house", "pos": [-12.4, 5.0, 4.2], "size": [1.0, 7.0, 6.0]}]
DOOR_SHUT = {"prop": "door_leaf", "name": "door", "pos": [-12.15, 0.0, 0.0], "yaw": 90}
THREE = {"a": [-4.5, -3.5, 15], "me": [0.0, -2.8, 0], "b": [4.5, -3.5, -15]}
SIDE = {"a": [-8.0, -2.5, 15], "b": [-4.0, -3.2, 10], "me": [0.0, -2.0, 0], "kid": [4.0, -6.0, -10]}
P1 = lambda w: dict(who=w, do="hold", item="mug", at=0)

# 0 hook: back at the tower, the bell swinging, the crowd looking up
t = "In this town, the clock tower rings once for every person alive."
beat(t, SQ, dict(CROWD, me=[0.0, 1.5, 0]),
     [dict(who="me", do="shock", at=0.0), *LOOKUP(CROWD, 0.3), dict(who="mia", do="point", xy=[0, -30], at=0.1),
      dict(who="theo", do="point", xy=[0, -30], at=0.25)],
     props=[TOWER, BELL(4.0)], life=[2, 2], sfx=[["bell", 0, 0.9], ["bell", "w8", 0.7]],
     signs=[SIGN("PART 2", 0, [0, -2, 10.5], color="#ef4444", size=1.3, hide="w5"),
            SIGN("1 RING = 1 PERSON", "every", [0, -2, 9.5], color="#facc15")],
     shots=[SH(["me", "mia", "theo"], "medium", "chest", az=15, at=0),
            SH(["me", "mia", "mom"], "wide", "ground", az=0, at="rings"),
            SH(["me", "mia"], "medium", "chest", az=20, at="every")])
t = "Last night, it rang three hundred and two times."
beat(t, PO, PORCH, [F("me", "terror", 0), F("grandpa", "terror", 0)], props=[FAR_TOWER, GLOW_ON], life=[0, 0],
     sfx=[["bell", "w4", 1.0]], signs=[SIGN("302", "three", [-3.0, -6.0, 8.5], color=PURPLE, size=1.8)],
     shots=[SH(["me", "grandpa"], "medium", "chest", az=0, at=0, push=True)])
t = "And someone inside our dark house was counting along."
beat(t, PO, PORCH, [F("me", "terror", 0), F("grandpa", "terror", 0)], props=[GLOW_ON, EYES, DOOR_SHUT],
     frames=HOUSE, life=[0, 0],
     shots=[SH("prop:house", "medium", "chest", az=-90, at=0, world_az=True, push=True)])
t = "Grandpa grabbed my arm."
beat(t, PO, {"me": [-1.5, -3.0, 0], "grandpa": [-4.5, -3.3, 20]},
     [P("grandpa", "hold_forward", "grabbed", "terror", True), dict(who="me", do="shock", at="arm")],
     props=[FAR_TOWER, GLOW_ON], life=[0, 0], contacts=[["grandpa", "me", 0, "end"]],
     shots=[SH(["me", "grandpa"], "medium", "chest", az=0, at=0)])
t = "\"Don't open that door.\""
beat(t, PO, PORCH, [dict(who="grandpa", do="point", xy=[-12.4, 1.5], at="open", face="angry")],
     props=[GLOW_ON, DOOR_SHUT], life=[0, 0],
     shots=[SH("grandpa", "close", "chest", az=10, at=0), SH(["grandpa", "prop:door"], "wide", "chest", az=-60,
                                                             at="door")])
t = "Then the counting stopped."
EY_OFF = dict(EYES, path=[[0, -12.1, 6.5, 90, 4.6, 0, 1], ["w3", -12.1, 6.5, 90, 4.6, 0, 1],
                          ["w3+0.05", -12.1, 6.5, 90, 4.6, 0, 0.01]])
beat(t, PO, PORCH, [F("me", "terror", 0)], props=[GLOW_ON, EY_OFF, DOOR_SHUT], frames=HOUSE, life=[0, 0],
     shots=[SH("prop:house", "medium", "chest", az=-90, at=0, world_az=True)])
t = "Footsteps."
beat(t, PO, PORCH, [F("me", "terror", 0), F("grandpa", "terror", 0), dict(who="me", do="look", turn=-30, at=0.1)],
     props=[FAR_TOWER, GLOW_ON], life=[0, 0], sfx=[["thud", 0.05, 0.7], ["thud", 0.35, 0.7], ["thud", 0.62, 0.7]],
     shots=[SH(["me", "grandpa"], "close", "chest", az=0, at=0, push=True)])
t = "The door creaked open, and Grandpa walked out."
DOOR_OPEN = dict(DOOR_SHUT, path=[[0, -12.15, 0.0, 90], ["w1", -12.15, 0.0, 90], ["w2+0.3", -12.15, 0.0, 165]])
beat(t, PO, {"me": [-0.5, -3.0, 0], "grandpa": [-5.5, -3.5, 10], "b": [-11.2, 1.5, -90]},
     [dict(who="b", do="show", at="grandpa"), dict(who="b", do="walk", to=[-8.5, 0.5], at="walked"),
      F("b", "neutral", 0)],
     props=[GLOW_ON, DOOR_OPEN], frames=HOUSE, life=[0, 0], sfx=[["fall", "w2", 0.5]],
     shots=[SH("prop:house", "medium", "chest", az=-90, at=0, world_az=True),
            SH("b", "medium", "chest", az=0, at="walked")])
t = "Another Grandpa."
beat(t, PO, {"a": [-4.5, -3.5, 15], "b": [-8.5, -2.0, 20], "me": [0.0, -2.8, 0]},
     [dict(who="me", do="shock", at=0.05), F("a", "terror", 0), F("b", "neutral", 0)],
     props=[FAR_TOWER, GLOW_ON], life=[0, 0], shots=[SH(["b", "a", "me"], "wide", "chest", az=0, at=0, push=True)])
for (t, w, f, sz) in (("Same sweater.", "a", "neutral", "medium"), ("Same mustache.", "b", "neutral", "xclose"),
                      ("Same smile.", "a", "grin", "xclose")):
    beat(t, PO, THREE, [F("a", f, 0), F("b", f, 0)], props=[GLOW_ON], life=[0, 0],
         shots=[SH(w, sz, "chest", az=10 if w == "a" else -10, at=0)])
t = "\"Get away from him,\" they both said."
beat(t, PO, THREE, [dict(who="a", do="point", xy=[4.5, -3.5], at="get", face="angry"),
                    dict(who="b", do="point", xy=[-4.5, -3.5], at="get", face="angry"), F("me", "worried", 0)],
     props=[GLOW_ON], life=[0, 0], shots=[SH(["a", "me", "b"], "wide", "chest", az=0, at=0)])
t = "\"He's not real.\""
beat(t, PO, THREE, [dict(who="a", do="point", xy=[4.5, -3.5], at=0, face="furious"),
                    dict(who="b", do="point", xy=[-4.5, -3.5], at=0, face="furious")],
     props=[GLOW_ON], life=[0, 0], shots=[SH(["a", "b"], "medium", "chest", az=0, at=0, push=True)])
t = "I looked at one."
beat(t, PO, THREE, [dict(who="me", do="look", turn=40, at=0.05), F("me", "sus", 0)], props=[GLOW_ON], life=[0, 0],
     shots=[SH(["a", "me"], "medium", "chest", az=0, at=0)])
t = "Then the other."
beat(t, PO, THREE, [dict(who="me", do="look", turn=-40, at=0.05), F("me", "sus", 0)], props=[GLOW_ON], life=[0, 0],
     shots=[SH(["me", "b"], "medium", "chest", az=-20, at=0)])
t = "They were exactly the same."
beat(t, PO, THREE, [F("me", "worried", 0), F("a", "neutral", 0), F("b", "neutral", 0)], props=[GLOW_ON, FAR_TOWER],
     life=[0, 0], signs=[SIGN("?", "exactly", [0, -5.5, 8.5], color="#facc15", size=1.6)],
     shots=[SH(["a", "me", "b"], "wide", "chest", az=0, at=0)])
t = "Then I saw the new kid."
beat(t, PO, SIDE, [F("kid", "blank", 0), dict(who="me", do="shock", at="saw")], props=[GLOW_ON], life=[0, 0],
     shots=[SH("me", "medium", "chest", az=0, at=0), SH("kid", "medium", "chest", az=0, at="new")])
beat("Pale.", PO, SIDE, [F("kid", "blank", 0)], props=[GLOW_ON], life=[0, 0],
     shots=[SH("kid", "xclose", "chest", az=0, at=0, push=True)])
beat("Smiling.", PO, SIDE, [F("kid", "evil", 0)], props=[GLOW_ON], life=[0, 0], sfx=[["fall", 0.05, 0.4]],
     shots=[SH("kid", "xclose", "chest", az=12, at=0, push=True)])
beat("Standing on our porch steps.", PO, SIDE, [F("kid", "evil", 0)], props=[GLOW_ON], life=[0, 0],
     not_shown={"steps": "the porch steps are built into the porch set, right behind him"},
     shots=[SH("kid", "medium", "ground", az=0, at=0)])
t = "He pointed at himself."
beat(t, PO, SIDE, [dict(who="kid", do="point", xy=[4.0, 4.0], at="pointed", face="evil")], props=[GLOW_ON],
     life=[0, 0], shots=[SH("kid", "medium", "chest", az=0, at=0)])
t = "\"Number three hundred and one.\""
beat(t, PO, SIDE, [F("kid", "evil", 0)], props=[GLOW_ON], life=[0, 0],
     signs=[SIGN("301", "three", over="kid", color=RED, size=1.4)],
     shots=[SH("kid", "close", "chest", az=0, at=0, push=True)])
t = "Then he pointed at the two Grandpas."
beat(t, PO, SIDE, [dict(who="kid", do="point", xy=[-6.0, -3.0], at="pointed", face="evil"), F("a", "terror", 0),
                   F("b", "neutral", 0)], props=[GLOW_ON], life=[0, 0],
     shots=[SH(["kid", "me"], "medium", "chest", az=0, at=0), SH(["b", "a"], "medium", "chest", az=10, at="two")])
t = "\"And number three hundred and two."
beat(t, PO, SIDE, [F("a", "terror", 0), F("b", "neutral", 0), F("me", "terror", 0)], props=[GLOW_ON], life=[0, 0],
     signs=[SIGN("302", "three", [-6.0, -4.0, 8.0], color=PURPLE, size=1.4)],
     shots=[SH(["a", "b"], "medium", "chest", az=0, at=0, push=True)])
t = "Pick the real one before the last bell.\""
beat(t, PO, SIDE, [F("kid", "evil", 0), F("me", "terror", "bell")], props=[GLOW_ON, FAR_TOWER], life=[0, 0],
     signs=[SIGN("PICK ONE", "real", over="kid", color="#facc15", size=1.0)],
     not_shown={"bell": "a warning about the bell to come; the bell rings on screen two lines later"},
     shots=[SH("kid", "close", "chest", az=0, at=0), SH(["me", "kid"], "medium", "chest", az=-10, at="last")])
t = "Far away, the clock tower started to ring."
beat(t, SQ, {"mia": [-4.0, -1.0, 10], "mom": [4.0, -1.0, -10]}, [*LOOKUP(["mia", "mom"], 0.1)],
     props=[TOWER, BELL(2.4)], life=[1, 1], sfx=[["bell", "w5", 1.0]],
     shots=[SH(["mia", "mom"], "wide", "ground", az=0, at=0)])
for (t, num) in (("One.", "1"), ("Two.", "2"), ("Three.", "3")):
    beat(t, PO, THREE, [F("me", "terror", 0), F("a", "worried", 0), F("b", "worried", 0)], props=[GLOW_ON],
         life=[0, 0], sfx=[["bell", 0, 0.9]],
         signs=[SIGN(num, 0, [0, -5.5, 8.5], color=WHITE, size=1.6)],
         shots=[SH(["a", "me", "b"], "medium" if num != "3" else "close", "chest", az=0, at=0)])
t = "Both Grandpas reached for my hand at the same time."
beat(t, PO, {"a": [-3.2, -3.4, 30], "me": [0.0, -2.8, 0], "b": [3.2, -3.4, -30]},
     [P("a", "hold_forward", "reached", "worried", True), P("b", "hold_forward", "reached", "worried", True),
      F("me", "terror", 0)],
     props=[GLOW_ON], life=[0, 0],
     shots=[SH(["a", "me", "b"], "medium", "chest", az=0, at=0), SH(["a", "me", "b"], "medium", "high", az=0,
                                                                     at="same", push=True)])
t = "And I picked..."
beat(t, PO, {"a": [-3.2, -3.4, 30], "me": [0.0, -2.8, 0], "b": [3.2, -3.4, -30]},
     [P("me", "point", "picked", "terror", True)], props=[GLOW_ON], life=[0, 0],
     shots=[SH("me", "xclose", "chest", az=0, at=0, push=True)])

plan = {"cast": {"me": "red", "grandpa": "grandpa", "a": "grandpa", "b": "grandpa", "kid": "pale_kid",
                 "mia": "mia", "theo": "theo", "lily": "lily", "mom": "mom", "gary": "gary"},
        "extras": ["mia", "theo", "lily", "mom", "dad", "jax", "nora", "tess", "milo", "ivy"],
        "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print(len(beats), "beats")
