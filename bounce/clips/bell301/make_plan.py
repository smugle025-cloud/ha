"""Writes plan.json for "the 301st bell" (run from bounce/: python clips/bell301/make_plan.py clips/bell301)."""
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


# ---- 0-5: the town square, the rule ----------------------------------------------------------------------------
t = "In this town, the clock tower rings once for every person alive."
beat(t, SQ, dict(CROWD, me=[0.0, 1.5, 0]),
     [dict(who="me", do="shock", at=0.0), *LOOKUP(CROWD, 0.3), dict(who="mia", do="point", xy=[0, -30], at=0.1),
      dict(who="theo", do="point", xy=[0, -30], at=0.25)],
     props=[TOWER, BELL(4.5)], life=[2, 2], sfx=[["bell", 0, 0.9], ["bell", "w8", 0.7]],
     signs=[SIGN("1 RING = 1 PERSON", "every", [0, -2, 9.5], color="#facc15")],
     shots=[SH(["me", "mia", "theo"], "medium", "chest", az=15, at=0),
            SH(["me", "mia", "mom"], "wide", "ground", az=0, at="rings"),
            SH(["me", "mia"], "medium", "chest", az=20, at="every")])
t = "Every night at midnight, three hundred rings."
beat(t, SQ, dict(CROWD, me=[0.0, 1.5, 0]),
     [*LOOKUP(CROWD), F("me", "worried")],
     props=[TOWER, BELL(3.0)], life=[2, 2], sfx=[["bell", 0, 0.7], ["bell", "w5", 0.7]],
     signs=[SIGN("300", "three", [0, -6, 10], color=WHITE, size=1.5)],
     shots=[SH("prop:tower", "medium", "chest", az=0, at=0, pitch=12), SH(["mia", "theo", "me"], "wide", "chest", az=0, at="three")])
t = "Never more."
beat(t, SQ, {"me": [0.0, 0.0, 0]}, [P("me", "arms_crossed", 0, "sus", True)], props=[TOWER], life=[2, 2],
     shots=[SH("me", "close", "chest", az=20, at=0)])
t = "Never less."
beat(t, SQ, {"me": [0.0, 0.0, 0]}, [P("me", "arms_crossed", 0, "sus", True)], props=[TOWER], life=[2, 2],
     shots=[SH("me", "close", "chest", az=-25, at=0)])
t = "When someone dies, it rings one less."
beat(t, SQ, {"gary": [0.0, -1.0, 0], "me": [5.0, 1.0, -30]},
     [P("gary", "rest", 0, "sad"), dict(who="gary", do="vanish", at="dies"), dict(who="me", do="shock", at="dies")],
     props=[TOWER, BELL(2.6)], life=[1, 2], sfx=[["bell", "w4", 0.6]],
     signs=[SIGN("299", "less", [0, -6, 10], color=RED, size=1.4)],
     shots=[SH(["gary", "me"], "medium", "chest", az=0, at=0), SH("prop:tower", "medium", "chest", az=0, at="rings")])
t = "That's how we know."
beat(t, SQ, {"mia": [-3.0, 0.0, 10], "me": [0.0, 1.0, 0], "mom": [3.0, 0.0, -10]},
     [dict(who="mia", do="nod", at=0.1), dict(who="mom", do="nod", at=0.2), P("me", "rest", 0, "worried")],
     props=[TOWER], life=[1, 1], shots=[SH(["mia", "me", "mom"], "medium", "chest", az=0, at=0)])

# ---- 6-14: the porch, the first count ------------------------------------------------------------------------
PORCH = {"me": [-0.5, -3.0, 0], "grandpa": [-5.5, -3.5, 10]}
t = "Last night, I counted with my grandpa on the porch."
beat(t, PO, PORCH, [dict(who="grandpa", do="hold", item="mug", at=0), F("grandpa", "talk", "counted"),
                    F("me", "neutral", 0)],
     props=[FAR_TOWER], life=[0, 0], sfx=[["bell", "w3", 0.35]],
     shots=[SH(["me", "grandpa"], "wide", "chest", az=0, at=0), SH(["me", "grandpa"], "medium", "chest", az=20,
                                                                    at="grandpa")])
for (t, num, az) in (("Two ninety-eight.", "298", -15), ("Two ninety-nine.", "299", 20), ("Three hundred.", "300", 0)):
    beat(t, PO, PORCH, [dict(who="grandpa", do="hold", item="mug", at=0), F("grandpa", "talk", 0),
                        F("me", "worried" if num != "298" else "neutral", 0)],
         props=[FAR_TOWER], life=[0, 0], sfx=[["bell", 0, 0.8]],
         signs=[SIGN(num, 0, [-3.0, -6.0, 8.5], color=WHITE, size=1.4)],
         shots=[SH(["me", "grandpa"], "medium", "chest", az=az, at=0)])
t = "Then it rang again."
beat(t, PO, PORCH, [dict(who="grandpa", do="hold", item="mug", at=0), dict(who="me", do="shock", at="rang"),
                    dict(who="grandpa", do="look", turn=-20, at="rang")],
     props=[FAR_TOWER], life=[0, 0], sfx=[["bell", "w2", 1.0]],
     shots=[SH(["me", "grandpa"], "wide", "chest", az=0, at=0), SH("me", "close", "chest", az=10, at="again")])
t = "Three hundred and one."
beat(t, PO, PORCH, [dict(who="grandpa", do="hold", item="mug", at=0), F("grandpa", "terror", 0),
                    F("me", "terror", 0)],
     props=[FAR_TOWER], life=[0, 0], sfx=[["bell", 0, 1.0]],
     signs=[SIGN("301", 0, [-3.0, -6.0, 8.5], color=RED, size=1.7)],
     shots=[SH(["me", "grandpa"], "medium", "chest", az=-10, at=0, push=True)])
t = "Grandpa dropped his cup."
MUG_X, MUG_Y = -4.6, -2.3
beat(t, PO, PORCH, [dict(who="grandpa", do="hold", item="mug", at=0, until="dropped"), F("grandpa", "terror", 0),
                    dict(who="grandpa", do="shock", at="dropped")],
     props=[{"prop": "mug", "name": "cup", "pos": [MUG_X, MUG_Y, 0], "yaw": 0,
             "path": [[0, MUG_X, MUG_Y, 0, -20, 0, 0.01], ["w1", MUG_X, MUG_Y, 0, 3.4, 0, 1.0],
                      ["w1+0.35", MUG_X, MUG_Y + 0.4, 40, 0.0, 85, 1.0]]}],
     life=[0, 0], sfx=[["thud", "w1+0.35", 0.8]],
     shots=[SH("grandpa", "close", "chest", az=15, at=0), SH(["grandpa", "prop:cup"], "medium", "chest", az=-30, at="w2")])
t = "\"Something came into town tonight,\" he whispered."
beat(t, PO, PORCH, [F("grandpa", "worried", 0), dict(who="grandpa", do="look", turn=-15, at="came")],
     props=[FAR_TOWER], life=[0, 0],
     shots=[SH("grandpa", "close", "chest", az=10, at=0), SH(["me", "grandpa"], "medium", "chest", az=-20,
                                                              at="tonight", push=True)])
t = "\"And it's not a person.\""
beat(t, PO, PORCH, [F("grandpa", "terror", 0), F("me", "terror", "person")], life=[0, 0],
     shots=[SH("grandpa", "xclose", "chest", az=0, at=0, push=True)])

# ---- 15-22: school ------------------------------------------------------------------------------------------
t = "The next morning, there was a new kid at school."
beat(t, "school_front", {"me": [-7.0, 1.0, -90], "kid": [3.0, -0.5, 0]},
     [dict(who="me", do="walk", to=[-1.0, 1.0], at=0), dict(who="me", do="turn", yaw=-40, at="new"),
      F("me", "sus", "new"), F("kid", "blank", 0)], life=[2, 0],
     shots=[SH("me", "medium", "chest", az=20, at=0, follow=True), SH(["kid", "me"], "medium", "chest", az=-10,
                                                                        at="new")])
t = "Pale."
beat(t, "school_front", {"kid": [3.0, -0.5, 0]}, [F("kid", "blank", 0)], life=[1, 1],
     shots=[SH("kid", "xclose", "chest", az=0, at=0, push=True)])
t = "Smiling."
beat(t, "school_front", {"kid": [3.0, -0.5, 0]}, [F("kid", "evil", 0)], life=[1, 1],
     sfx=[["fall", 0.1, 0.4]], shots=[SH("kid", "xclose", "chest", az=12, at=0, push=True)])
CLASS = {"me": "seat2", "kid": "seat5", "mia": "seat1", "theo": "seat3", "lily": "seat4", "jax": "seat6"}


def SIT(at=0, faces=None):
    out = [dict(who=w, do="sit", on=s, at=at) for w, s in CLASS.items()]
    for w, f in (faces or {}).items():
        out.append(F(w, f, 0))
    return out


SEATXY = {"seat%d" % (r * 3 + c + 1): (x, y) for r, y in enumerate((1.0, -4.5, -10.0))
          for c, x in enumerate((-7.0, 0.0, 7.0))}
CPLACE = {w: [SEATXY[s][0], SEATXY[s][1], 0] for w, s in CLASS.items()}
t = "He sat right behind me."
beat(t, CR, CPLACE, SIT(0, {"kid": "evil", "me": "worried"}), life=[0, 0],
     shots=[SH(["me", "kid"], "medium", "high", az=30, at=0, push=True)])
t = "Nobody saw him come in."
beat(t, CR, CPLACE, SIT(0, {"kid": "grin", "mia": "sus", "theo": "sus"}) +
     [P("mia", "shrug", "saw"), P("theo", "shrug", "come"), dict(who="lily", do="look", turn=30, at="him")],
     life=[0, 0], shots=[SH(["mia", "me", "theo"], "medium", "chest", az=0, at=0)])
t = "The teacher didn't know his name."
beat(t, CR, dict(CPLACE, teacher=[12.0, -2.0, -70]),
     SIT(0, {"kid": "grin"}) + [P("teacher", "think", 0, "sus"), P("teacher", "shrug", "know")], life=[0, 0],
     signs=[SIGN("???", "his", over="kid", color="#facc15")],
     shots=[SH("teacher", "medium", "chest", az=-20, at=0), SH("kid", "medium", "high", az=-25, at="his")])
t = "But he knew mine."
beat(t, CR, CPLACE, SIT(0, {"kid": "evil", "me": "terror"}), life=[0, 0],
     shots=[SH("kid", "medium", "high", az=25, at=0), SH("me", "xclose", "chest", az=10, at="mine")])
t = "At lunch, he leaned close and whispered, \"Your grandpa counts too loud.\""
beat(t, "cafeteria", {"me": [-1.0, 1.0, 0], "kid": [4.5, 1.5, -90]},
     [dict(who="me", do="hold", item="tray", at=0), dict(who="kid", do="walk", to=[2.2, 0.0], at="he"),
      dict(who="kid", do="turn", yaw=-25, at="close"), F("kid", "evil", "whispered"), F("me", "terror", "grandpa")],
     shots=[SH("me", "medium", "chest", az=0, at=0), SH(["me", "kid"], "close", "chest", az=15,
                                                                  at="your", push=True)])

# ---- 23-30: the porch again, the second count ----------------------------------------------------------------
FLICK = []
for i, s in enumerate((1, 0.01, 1, 0.01, 0.01, 1, 0.01, 1, 1, 0.01, 1)):
    FLICK.append(["w0+%.2f" % (i * 0.09), -11.7, 4.2, 0, 6.0, 0, s])
GLOW_ON = {"prop": "porch_glow", "name": "light", "pos": [-11.7, 4.2, 6.0], "yaw": 0}
GLOW_FL = dict(GLOW_ON, path=[[0, -11.7, 4.2, 0, 6.0, 0, 1]] + FLICK)
t = "That night, Grandpa and I counted again."
beat(t, PO, PORCH, [F("grandpa", "worried", 0), F("me", "worried", 0), dict(who="grandpa", do="nod", at="counted")],
     props=[FAR_TOWER, GLOW_ON], life=[0, 0], sfx=[["bell", "w4", 0.4]],
     shots=[SH(["me", "grandpa"], "wide", "chest", az=0, at=0)])
t = "The porch light flickered."
beat(t, PO, PORCH, [F("grandpa", "worried", 0), F("me", "terror", "flickered")],
     props=[FAR_TOWER, GLOW_FL], life=[0, 0], sfx=[["tick", "w3", 0.6], ["tick", "w3+0.3", 0.6]],
     shots=[SH("prop:light", "wide", "chest", az=-90, at=0), SH(["me", "grandpa"], "medium", "chest", az=15,
                                                                   at="flickered")])
for (t, num, az, col, f) in (("Two ninety-nine.", "299", -15, WHITE, "worried"), ("Three hundred.", "300", 15, WHITE,
                             "worried"), ("Three hundred and one.", "301", 0, RED, "terror"),
                             ("Three hundred and two.", "302", 0, PURPLE, "terror")):
    beat(t, PO, PORCH, [F("grandpa", f, 0), F("me", f, 0)] +
         ([dict(who="me", do="shock", at=0.05)] if num == "302" else []),
         props=[FAR_TOWER, GLOW_ON], life=[0, 0], sfx=[["bell", 0, 1.0 if num in ("301", "302") else 0.8]],
         signs=[SIGN(num, 0, [-3.0, -6.0, 8.5], color=col, size=1.4 if col == WHITE else 1.8)],
         shots=[SH(["me", "grandpa"], "close" if num == "302" else "medium", "chest", az=az, at=0,
                   push=num in ("301", "302"))])
t = "Then, from inside our dark house, I heard Grandpa's voice, counting along."
EYES = {"prop": "dark_eyes", "name": "eyes", "pos": [-12.1, 6.5, 4.6], "yaw": 90}
beat(t, PO, {"me": [-0.5, -3.0, 0], "grandpa": [-5.5, -3.5, 10]},
     [dict(who="me", do="look", turn=-35, at="heard"), dict(who="grandpa", do="look", turn=-35, at="voice"),
      F("me", "terror", "heard"), F("grandpa", "terror", "voice")],
     props=[GLOW_ON, EYES], life=[0, 0],
     frames=[{"name": "house", "pos": [-12.4, 5.2, 5.2], "size": [1.0, 8.0, 7.0]}],
     shots=[SH("prop:house", "medium", "chest", az=-90, at=0, world_az=True),
            SH(["me", "grandpa"], "medium", "chest", az=0, at="heard", push=True),
            SH("prop:house", "medium", "chest", az=-90, at="counting", push=True, world_az=True)])
t = "But Grandpa was standing right next to me."
beat(t, PO, {"me": [-0.5, -3.0, -10], "grandpa": [-5.0, -3.5, 10]},
     [F("me", "terror", 0), F("grandpa", "terror", 0), dict(who="me", do="look", turn=-30, at="grandpa"),
      dict(who="grandpa", do="shock", at="standing")],
     props=[FAR_TOWER, GLOW_ON], life=[0, 0], sfx=[["fall", "w4", 0.5]],
     signs=[SIGN("TO BE CONTINUED...", "next", [-3.0, -6.0, 9.0], color=RED, size=0.9)],
     shots=[SH(["me", "grandpa"], "medium", "chest", az=0, at=0, push=True)])

plan = {"cast": {"me": "red", "grandpa": "grandpa", "kid": "pale_kid", "teacher": "teacher", "mia": "mia",
                 "theo": "theo", "lily": "lily", "mom": "mom", "gary": "gary", "jax": "jax"},
        "extras": ["mia", "theo", "lily", "mom", "dad", "jax", "nora", "tess", "milo", "ivy"],
        "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print(len(beats), "beats")
