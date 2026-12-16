"""Writes plan.json for "the 301st bell" FINAL PART (run from bounce/: python clips/bell301_p3/make_plan.py clips/bell301_p3)."""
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
THREE = {"a": [-4.5, -3.5, 15], "me": [0.0, -2.8, 0], "b": [4.5, -3.5, -15]}
NEAR_TOWER = {"prop": "clock_tower", "name": "tower", "pos": [0, -18, 0], "yaw": 0}
ROPE = {"prop": "bell_rope", "name": "rope", "pos": [3.4, -11.0, 0.0], "yaw": 0}


def BELLAT(y, dur, period=0.55, amp=28, still_from=None):
    keys, t, k = [], 0.0, 0
    while t < dur + period:
        a = 0 if (still_from is not None and t >= still_from) else (amp if k % 2 == 0 else -amp)
        keys.append([round(t, 2), 0, y, 0, 41.4, a])
        t += period
        k += 1
    return {"prop": "tower_bell", "name": "bell", "pos": [0, y, 41.4], "yaw": 0, "path": keys}


SQUARE = {"me": [-3.0, -6.5, 10], "grandpa": [2.0, -8.8, -10], "b": [-7.5, -7.0, 20], "kid": [7.0, -7.0, -20]}

# 0 hook: the bell, the crowd, FINAL PART
t = "In this town, the clock tower rings once for every person alive."
beat(t, SQ, dict(CROWD, me=[0.0, 1.5, 0]),
     [dict(who="me", do="shock", at=0.0), *LOOKUP(CROWD, 0.3), dict(who="mia", do="point", xy=[0, -30], at=0.1),
      dict(who="theo", do="point", xy=[0, -30], at=0.25)],
     props=[TOWER, BELL(4.0)], life=[2, 2], sfx=[["bell", 0, 0.9], ["bell", "w8", 0.7]],
     signs=[SIGN("FINAL PART", 0, [0, -2, 10.5], color="#ef4444", size=1.1, hide="w5"),
            SIGN("1 RING = 1 PERSON", "every", [0, -2, 9.5], color="#facc15")],
     shots=[SH(["me", "mia", "theo"], "medium", "chest", az=15, at=0),
            SH(["me", "mia", "mom"], "wide", "ground", az=0, at="rings"),
            SH(["me", "mia"], "medium", "chest", az=20, at="every")])
t = "Last night, there were two Grandpas."
beat(t, PO, THREE, [F("me", "worried", 0), F("a", "worried", 0), F("b", "worried", 0)], props=[GLOW_ON, FAR_TOWER],
     life=[0, 0], shots=[SH("a", "close", "chest", az=0, at=0), SH("b", "close", "chest", az=0, at="two")])
t = "And I had to pick the real one."
beat(t, PO, THREE, [dict(who="me", do="look", turn=40, at=0.05), dict(who="me", do="look", turn=-40, at="pick"),
                    F("me", "worried", 0)], props=[GLOW_ON], life=[0, 0],
     signs=[SIGN("?", "real", [0, -5.5, 8.5], color="#facc15", size=1.6)],
     shots=[SH("me", "close", "chest", az=0, at=0), SH(["a", "b"], "medium", "chest", az=0, at="real")])
FLICK = [["w3+%.2f" % (i * 0.09), -11.7, 4.2, 0, 6.0, 0, s] for i, s in
         enumerate((1, 0.01, 1, 0.01, 0.01, 1, 0.01, 1, 0.01, 0.01, 0.01))]
t = "Then the porch light flickered."
beat(t, PO, THREE, [F("me", "terror", "flickered")],
     props=[dict(GLOW_ON, path=[[0, -11.7, 4.2, 0, 6.0, 0, 1]] + FLICK)], life=[0, 0],
     sfx=[["tick", "w3", 0.6], ["tick", "w3+0.3", 0.6]],
     shots=[SH("prop:light", "wide", "chest", az=-90, at=0), SH("me", "close", "chest", az=0, at="flickered")])
BX, BY, BYAW = 4.5, -3.5, -15
EYES_B = {"prop": "dark_eyes", "name": "eyes", "pos": [BX + 0.17, BY + 0.66, 4.95], "yaw": BYAW}
GLOW_OFF = dict(GLOW_ON, path=[[0, -11.7, 4.2, 0, 6.0, 0, 0.01]])
t = "In the dark, one Grandpa's eyes glowed white."
beat(t, PO, THREE, [F("b", "evil", 0), F("a", "worried", 0), F("me", "terror", "glowed")],
     props=[GLOW_OFF, dict(EYES_B, path=[[0, EYES_B["pos"][0], EYES_B["pos"][1], BYAW, 4.95, 0, 0.01],
                                         ["w5", EYES_B["pos"][0], EYES_B["pos"][1], BYAW, 4.95, 0, 0.01],
                                         ["w5+0.06", EYES_B["pos"][0], EYES_B["pos"][1], BYAW, 4.95, 0, 1]])],
     life=[0, 0], sfx=[["fall", "w5", 0.5]], look="night_out",
     not_shown={"eyes": "the glowing eyes sit on the fake Grandpa's face in the extreme close-up"},
     shots=[SH("me", "close", "chest", az=0, at=0), SH("b", "xclose", "chest", az=0, at="eyes",
                                                                    push=True)])
t = "Real Grandpa's eyes don't glow."
beat(t, PO, THREE, [F("a", "worried", 0), F("b", "evil", 0)], props=[GLOW_ON, EYES_B], life=[0, 0],
     shots=[SH("a", "xclose", "chest", az=0, at=0), SH("prop:eyes", "close", "chest", az=0, at="glow")])
t = "I grabbed the other hand."
beat(t, PO, {"a": [-2.6, -3.3, 20], "me": [0.0, -2.8, -15], "b": [4.5, -3.5, -15]},
     [P("me", "hold_forward", "grabbed", "angry", True), F("a", "happy", "hand"), F("b", "angry", "hand")],
     props=[GLOW_ON, EYES_B], life=[0, 0], contacts=[["a", "me", 0, "end"]],
     shots=[SH(["a", "me"], "medium", "chest", az=0, at=0)])
t = "The fake Grandpa screamed."
beat(t, PO, THREE, [dict(who="b", do="power", color=PURPLE, face="scream", at="screamed"), F("me", "terror", 0)],
     props=[GLOW_ON], life=[0, 0], sfx=[["fall", "w3", 0.7]],
     shots=[SH("b", "close", "chest", az=0, at=0, push=True)])
t = "The pale kid ran."
beat(t, PO, {"me": [-2.0, -2.0, 0], "a": [-6.0, -3.0, 15], "kid": [3.0, -5.0, 0]},
     [dict(who="kid", do="run", to=[9.0, -4.0], at="ran"), F("kid", "terror", 0), dict(who="me", do="point",
                                                                                         xy=[9, -4], at="ran")],
     props=[GLOW_ON], life=[0, 0], shots=[SH(["kid", "me"], "medium", "chest", az=0, at=0, follow=True)])
t = "We chased him all the way to the clock tower."
beat(t, SQ, {"kid": [-12.0, 3.0, 180], "me": [-4.0, 8.0, 180], "grandpa": [2.5, 9.0, 180]},
     [dict(who="kid", do="run", to=[-11.0, -7.0], at=0), dict(who="me", do="run", to=[-4.0, -4.0], at=0.15),
      dict(who="grandpa", do="run", to=[2.5, -4.0], at=0.3), F("me", "angry", 0)],
     props=[NEAR_TOWER], life=[0, 0], frames=[{"name": "clockface", "pos": [0, -11.4, 26], "size": [9, 1, 14]}],
     shots=[SH(["me", "grandpa"], "wide", "chest", az=150, at=0, follow=True, world_az=True),
            SH("prop:clockface", "wide", "chest", az=0, at="clock")])
t = "Grandpa grabbed the bell rope and pulled it backwards."
ROPE_PULL = dict(ROPE, path=[[0, 3.4, -11.0, 0, 0.0], ["w2", 3.4, -11.0, 0, 0.0], ["w5", 3.4, -11.0, 0, -1.8],
                             ["w6+0.2", 3.4, -11.0, 0, 0.2], ["w8", 3.4, -11.0, 0, -1.8]])
beat(t, SQ, {"grandpa": [2.0, -10.0, 0], "me": [-2.5, -7.0, 15]},
     [P("grandpa", "both_arms_up", "grabbed", "angry", True), dict(who="grandpa", do="nod", at="pulled"),
      F("me", "worried", 0)],
     props=[NEAR_TOWER, BELLAT(-18, 2.5), ROPE_PULL], life=[0, 0], sfx=[["bell", "pulled", 0.9]],
     frames=[{"name": "grip", "pos": [3.4, -11.0, 3.2], "size": [1, 1, 3]}],
     shots=[SH(["grandpa", "prop:grip"], "medium", "chest", az=0, at=0),
            SH("prop:rope", "medium", "chest", az=0, at="pulled"),
            SH("prop:bell", "wide", "chest", az=0, at="backwards")])
t = "The bell rang in reverse."
beat(t, SQ, {"grandpa": [2.0, -10.0, 0], "me": [-2.5, -7.0, 15]}, [P("grandpa", "both_arms_up", 0, "angry", True)],
     props=[NEAR_TOWER, BELLAT(-18, 1.6, amp=-28), ROPE], life=[0, 0], sfx=[["bell", "w2", 1.0]],
     signs=[SIGN("<< REVERSE <<", "reverse", [0, -12, 12], color=PURPLE, size=0.9)],
     shots=[SH("prop:bell", "wide", "chest", az=0, at=0)])
for (t, num, col) in (("Three hundred and two.", "302", PURPLE), ("Three hundred and one.", "301", RED)):
    beat(t, SQ, SQUARE, [F("b", "scream", 0), F("kid", "terror", 0), F("me", "worried", 0)],
         props=[NEAR_TOWER, BELLAT(-18, 1.4, amp=-28)], life=[0, 0], sfx=[["bell", 0, 0.9]],
         signs=[SIGN(num, 0, [0, -10, 9.5], color=col, size=1.6)],
         shots=[SH(["me", "grandpa"], "medium", "chest", az=0, at=0)])
t = "The fake Grandpa vanished."
beat(t, SQ, SQUARE, [dict(who="b", do="vanish", at="vanished"), F("b", "scream", 0)], props=[NEAR_TOWER],
     life=[0, 0], shots=[SH("b", "medium", "chest", az=0, at=0)])
t = "The pale kid vanished."
beat(t, SQ, dict(SQUARE, b=[-30, -60, 0]), [dict(who="kid", do="vanish", at="vanished"), F("kid", "scream", 0),
                                             dict(who="b", do="hide", at=0)],
     props=[NEAR_TOWER], life=[0, 0], shots=[SH("kid", "medium", "chest", az=0, at=0)])
t = "And the bell stopped."
beat(t, SQ, {"me": [-3.0, -6.5, 10], "grandpa": [2.0, -8.8, -10]}, [F("me", "worried", 0)],
     props=[NEAR_TOWER, BELLAT(-18, 1.0, still_from=0.3)], life=[0, 0],
     shots=[SH("prop:bell", "wide", "chest", az=0, at=0)])
t = "Three hundred."
beat(t, SQ, {"me": [-3.0, -6.5, 10], "grandpa": [2.0, -8.8, -10]}, [F("me", "shock", 0)], props=[NEAR_TOWER],
     life=[0, 0], signs=[SIGN("300", 0, [0, -10, 9.5], color=WHITE, size=1.6)],
     shots=[SH(["me", "grandpa"], "medium", "chest", az=0, at=0)])
t = "Exactly three hundred."
beat(t, SQ, {"me": [-1.6, -7.0, 0], "grandpa": [1.6, -7.2, 0]},
     [dict(who="me", do="hug", to="grandpa", at="exactly", face="happy")], props=[NEAR_TOWER], life=[0, 0],
     signs=[SIGN("300", 0, [0, -10, 9.5], color="#4ade80", size=1.6)],
     shots=[SH(["me", "grandpa"], "medium", "chest", az=65, at=0, push=True)])
CLASS = {"me": "seat2", "mia": "seat1", "theo": "seat3", "lily": "seat4", "jax": "seat6"}
SEATXY = {"seat%d" % (r * 3 + c + 1): (x, y) for r, y in enumerate((1.0, -4.5, -10.0))
          for c, x in enumerate((-7.0, 0.0, 7.0))}
CPLACE = {w: [SEATXY[s][0], SEATXY[s][1], 0] for w, s in CLASS.items()}
SITS = [dict(who=w, do="sit", on=s, at=0) for w, s in CLASS.items()]
t = "The next morning, the new kid's seat was empty."
beat(t, CR, CPLACE, SITS + [dict(who="me", do="look", turn=60, at="seat"), F("me", "sus", 0)], life=[0, 0],
     shots=[SH(["me", "lily"], "medium", "high", az=30, at=0)])
t = "Nobody remembered his name."
beat(t, CR, dict(CPLACE, teacher=[12.0, -2.0, -70]), SITS + [P("mia", "shrug", "nobody"), P("theo", "shrug", "his"),
                                                            P("teacher", "shrug", "remembered", "sus")],
     life=[0, 0], shots=[SH("mia", "close", "chest", az=0, at=0), SH("teacher", "medium", "chest", az=0, at="remembered")])
t = "That night, Grandpa and I counted again."
beat(t, PO, PORCH, [F("grandpa", "neutral", 0), F("me", "neutral", 0), dict(who="grandpa", do="nod", at="counted")],
     props=[FAR_TOWER, GLOW_ON], life=[0, 0], sfx=[["bell", "w4", 0.4]],
     shots=[SH(["me", "grandpa"], "medium", "chest", az=0, at=0)])
for (t, num, az) in (("Two ninety-eight.", "298", -15), ("Two ninety-nine.", "299", 15), ("Three hundred.", "300", 0)):
    beat(t, PO, PORCH, [F("grandpa", "talk", 0), F("me", "worried" if num == "300" else "neutral", 0)],
         props=[FAR_TOWER, GLOW_ON], life=[0, 0], sfx=[["bell", 0, 0.8]],
         signs=[SIGN(num, 0, [-3.0, -6.0, 8.5], color=WHITE, size=1.4)],
         shots=[SH(["me", "grandpa"], "medium", "chest", az=az, at=0)])
t = "Silence."
beat(t, PO, PORCH, [F("me", "worried", 0), F("grandpa", "neutral", 0)], props=[FAR_TOWER, GLOW_ON], life=[0, 0],
     shots=[SH("me", "close", "chest", az=0, at=0, push=True)])
t = "Grandpa smiled."
beat(t, PO, PORCH, [F("grandpa", "happy", "smiled")], props=[FAR_TOWER, GLOW_ON], life=[0, 0],
     shots=[SH("grandpa", "close", "chest", az=0, at=0)])
t = "\"Never more."
beat(t, PO, PORCH, [F("grandpa", "grin", 0), dict(who="grandpa", do="nod", at=0.1)], props=[FAR_TOWER, GLOW_ON],
     life=[0, 0], shots=[SH("grandpa", "xclose", "chest", az=10, at=0)])
t = "Never less.\""
beat(t, PO, PORCH, [F("grandpa", "happy", 0), F("me", "happy", 0)], props=[FAR_TOWER, GLOW_ON], life=[0, 0],
     shots=[SH(["me", "grandpa"], "medium", "chest", az=0, at=0)])
t = "Then, far away, in the next town over, a bell rang three hundred and one."
OTHER = {"prop": "clock_tower", "name": "town", "pos": [-40, -170, -14], "yaw": 0, "scale": 1.3}
beat(t, PO, PORCH, [F("me", "happy", 0), F("grandpa", "happy", 0), dict(who="me", do="shock", at="rang"),
                    F("me", "terror", "rang"), F("grandpa", "terror", "three")],
     props=[FAR_TOWER, GLOW_ON, OTHER], life=[0, 0], sfx=[["bell", "rang", 0.6], ["fall", "three", 0.5]],
     signs=[SIGN("301", "three", [-3.0, -6.0, 8.5], color=RED, size=1.7)],
     not_shown={"bell": "the bell is far away in the next town; you see that town's clock tower behind them"},
     shots=[SH(["me", "grandpa"], "wide", "chest", az=0, at=0), SH(["me", "grandpa"], "medium", "chest", az=0,
                                                                   at="rang", push=True)])

plan = {"cast": {"me": "red", "grandpa": "grandpa", "a": "grandpa", "b": "grandpa", "kid": "pale_kid",
                 "teacher": "teacher", "mia": "mia", "theo": "theo", "lily": "lily", "mom": "mom", "gary": "gary",
                 "jax": "jax"},
        "extras": ["mia", "theo", "lily", "mom", "dad", "jax", "nora", "tess", "milo", "ivy"],
        "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print(len(beats), "beats")
