"""Writes plan.json for "the golden ticket" (run from bounce/: python clips/golden_ticket/make_plan.py clips/golden_ticket)."""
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


MP = "metro_plaza"
GOLD, WHITE = "#facc15", "#f8fafc"
CITY = {"name": "city", "pos": [0, 0, 0], "size": [110, 110, 30]}
SIDES = {"me": [0.0, 0.0, 0], "mia": [-7.0, -1.0, -90], "theo": [7.0, -1.0, 90]}
FOLLOW = [{"leader": "mia", "n": 30, "cols": 6, "gap": 4.6, "back": 3.0, "row": 3.6, "avatars": ["ben", "zoe", "nora", "kai", "lily", "milo", "ivy", "dex", "jax", "remy", "tess", "skye", "rosa", "dad", "mom", "gary", "pizza_guy", "doctor", "lunchlady", "fogg"]},
          {"leader": "theo", "n": 30, "cols": 6, "gap": 4.6, "back": 3.0, "row": 3.6, "avatars": ["ben", "zoe", "nora", "kai", "lily", "milo", "ivy", "dex", "jax", "remy", "tess", "skye", "rosa", "dad", "mom", "gary", "pizza_guy", "doctor", "lunchlady", "fogg"]}]
UP = [dict(who=n, do="look", nod=-25, at=0) for n in ("mia", "theo")]


def TICKET(keys, name="ticket"):
    """keys: [t, x, y, z, yaw, scale]"""
    return {"prop": "golden_ticket", "name": name, "pos": keys[0][1:4], "yaw": keys[0][4],
            "path": [[k[0], k[1], k[2], k[4], k[3], 0, k[5]] for k in keys]}


def PORTAL(keys):
    """keys: [t, scale]"""
    return {"prop": "sky_portal", "name": "portal", "pos": [0, -70, 95], "yaw": 0,
            "path": [[k[0], 0, -70, 0, 95, 70, k[1]] for k in keys]}


common = dict(followers=FOLLOW, life=[0, 0])

# 0 hook: a giant golden ticket tumbles down over the city
t = "In this world, once a year, a giant golden ticket falls from the sky."
beat(t, MP, SIDES, UP + [F("me", "shock", 0)], frames=[CITY, {"name": "sky", "pos": [0, -2, 84], "size": [50, 3, 25]}],
     props=[TICKET([[0, 0, -2, 100, 0, 7.0], ["w14", 0, -2, 88, 220, 7.0]])],
     sfx=[["whoosh", 0, 0.8], ["sparkle", "w7", 0.7]], look="aerial",
     not_shown={"falls": "the giant ticket prop falls through the sky (moving prop path)"},
     signs=[SIGN("1 TICKET / YEAR", "once", [0, 8, 60], color=GOLD, size=3.0, hide="w8")],
     shots=[SH("prop:city", "medium", "top", az=20, at=0), SH("prop:sky", "medium", "chest", az=0, at="golden")],
     **common)
t = "Whoever catches it gets one wish."
beat(t, MP, SIDES, [P("mia", "both_arms_up", 0.1, "happy"), P("theo", "both_arms_up", 0.2, "happy"),
                    dict(who="me", do="look", nod=-25, at=0), F("me", "happy", 0)],
     props=[TICKET([[0, 0, -4, 26, 20, 2.0], [2.5, 0, -4, 20, 120, 2.0]])],
     signs=[SIGN("1 WISH", "wish", [0, -4, 13], color=GOLD, size=1.5)],
     shots=[SH("mia", "medium", "chest", az=0, at=0), SH("prop:ticket", "wide", "chest", az=0, at="gets")],
     **common)
t = "The whole city waits in the square."
beat(t, MP, SIDES, UP + [F("me", "happy", 0)], frames=[CITY], look="aerial",
     props=[TICKET([[0, 0, -4, 22, 120, 2.0], [2.5, 0, -4, 17, 220, 2.0]])],
     shots=[SH("prop:city", "medium", "top", az=-30, at=0), SH("theo", "wide", "high", az=0, at="waits")],
     **common)
t = "This year, it fell right toward me."
beat(t, MP, SIDES, UP + [dict(who="me", do="look", nod=-30, at=0), F("me", "shock", "fell")],
     props=[TICKET([[0, 0, -4, 17, 220, 2.0], ["w7", 0, -1.0, 8.5, 360, 1.2]])],
     sfx=[["whoosh", "fell", 0.7]],
     not_shown={"fell": "the ticket prop drops toward Juno (moving prop path)"},
     shots=[SH("prop:ticket", "wide", "chest", az=0, at=0), SH("me", "close", "chest", az=0, at="toward")],
     **common)
t = "I jumped, and I caught it."
beat(t, MP, SIDES, UP + [dict(who="me", do="jump", height=4.0, at="jumped"),
                         dict(who="me", do="hold", item="wish_ticket", at="caught", face="happy"),
                         dict(who="me", do="pose", pose={"rarm.swing": 88, "rarm.raise": -4}, at="w4+0.12",
                              face="happy"),
                         dict(who="me", do="pose", pose={"rarm.swing": 88, "rarm.raise": -4}, at="it")],
     props=[TICKET([[0, 0, -1.0, 8.5, 0, 1.2], ["w4", 0, -0.6, 7.0, 0, 0.6], ["w4+0.05", 0, -0.6, 7.0, 0, 0.01]])],
     sfx=[["boing", "jumped", 0.8], ["sparkle", "caught", 0.9]],
     shots=[SH("me", "medium", "ground", az=0, at=0, push=True)], **common)
t = "The crowd went silent."
beat(t, MP, SIDES, [F("mia", "shock", 0), F("theo", "shock", 0),
                    dict(who="me", do="hold", item="wish_ticket", at=0)],
     shots=[SH("mia", "close", "chest", az=0, at=0), SH("theo", "wide", "high", az=0, at="silent")],
     **common)
t = "I wished for my mom to come home."
beat(t, MP, SIDES, [dict(who="me", do="hold", item="wish_ticket", at=0), F("me", "sad", 0), F("me", "happy", "home")],
     signs=[SIGN("COME HOME, MOM", "mom", [0, -3, 9.0], color=GOLD, size=1.1)],
     not_shown={"mom": "Juno's mom is gone; the wish shows as a gold COME HOME, MOM sign over Juno",
                "home": "the wish, shown by the COME HOME, MOM sign"},
     shots=[SH("me", "close", "chest", az=15, at=0, push=True)], **common)
t = "The ticket glowed, and the sky opened up."
beat(t, MP, SIDES, UP + [dict(who="me", do="hold", item="wish_ticket", at=0), F("me", "shock", "glowed"),
                         dict(who="me", do="look", nod=-30, at="sky")],
     props=[PORTAL([[0, 0.01], ["w4", 0.01], ["w7", 1.0]])],
     sfx=[["sparkle", "glowed", 1.0], ["rise", "sky", 0.9]],
     not_shown={"ticket": "Juno is holding the golden ticket (wish_ticket hand prop)"},
     effects=[{"at": "glowed", "kind": "flash", "color": "#ffd76a", "peak": 0.5}],
     shots=[SH("me", "close", "chest", az=0, at=0), SH("prop:portal", "wide", "ground", az=0, at="sky")],
     **common)
t = "But it wasn't my mom who came down."
beat(t, MP, SIDES, UP + [dict(who="me", do="hold", item="wish_ticket", at=0), dict(who="me", do="look", nod=-30, at=0),
                         F("me", "worried", "wasn't")],
     props=[PORTAL([[0, 1.0]])],
     not_shown={"mom": "the point is that she does NOT come down"},
     shots=[SH("me", "wide", "ground", az=0, at=0)], **common)
t = "It was a second ticket."
beat(t, MP, SIDES, UP + [dict(who="me", do="hold", item="wish_ticket", at=0), F("me", "shock", "second")],
     props=[PORTAL([[0, 1.0]]), TICKET([[0, 0, -6, 22, 0, 1.5], ["w4+0.35", 0, -5, 10.5, 180, 1.5]], "ticket")],
     sfx=[["whoosh", 0, 0.7], ["ding", "ticket", 0.8]],
     signs=[SIGN("#2", "second", [0, -6.5, 18.8], color=GOLD, size=1.4)],
     frames=[{"name": "drop2", "pos": [0, -5, 8], "size": [10, 2, 13]}],
     shots=[SH("prop:drop2", "medium", "chest", az=0, at=0, move="hold")], **common)
t = "And on the back, in gold letters, it said:"
beat(t, MP, SIDES, [dict(who="me", do="hold", item="wish_ticket", at=0), F("me", "worried", 0)],
     props=[TICKET([[0, 0, -5, 8, 180, 1.5], ["w3", 0, -5, 8, 360, 1.5]], "ticket")],
     signs=[SIGN("???", "letters", [1.3, -4.3, 10.2], color=GOLD, size=1.0)],
     shots=[SH("prop:ticket", "wide", "chest", az=0, at=0, push=True, world_az=True)], **common)
t = "Now you have to give one away."
beat(t, MP, SIDES, [dict(who="me", do="hold", item="wish_ticket", at=0), F("me", "terror", "give")],
     props=[TICKET([[0, 0, -5, 8, 0, 1.5]], "ticket")],
     sfx=[["fall", "give", 0.8]],
     not_shown={"give": "the ticket's back says GIVE ONE AWAY (gold sign); nobody gives anything yet"},
     signs=[SIGN("GIVE ONE AWAY", "give", [0, -5.4, 13.5], color=GOLD, size=1.3)],
     shots=[SH("prop:ticket", "medium", "chest", az=0, at=0), SH("me", "xclose", "chest", az=0, at="give")],
     **common)
t = "I looked up."
beat(t, MP, SIDES, [dict(who="me", do="hold", item="wish_ticket", at=0), dict(who="me", do="look", nod=-15, at=0.1),
                    F("me", "worried", 0)],
     shots=[SH("me", "xclose", "chest", az=0, at=0, push=True)], **common)
t = "And every single person in the city was staring at me."
beat(t, MP, SIDES, [F("mia", "evil", 0), F("theo", "evil", 0), F("me", "terror", "staring"),
                    dict(who="me", do="hold", item="wish_ticket", at=0)],
     frames=[CITY], look="aerial", sfx=[["fall", "staring", 0.9]],
     shots=[SH("prop:city", "medium", "top", az=0, at=0, push=True), SH("mia", "wide", "chest", az=0, at="staring"),
            SH("me", "xclose", "chest", az=0, at="me")], **common)

plan = {"caption_style": "phrase", "cast": {"me": "juno", "mia": "mia", "theo": "theo", },
        "extras": ["lily", "jax", "kai", "milo", "ivy", "dex", "nora", "tess", "zoe", "remy", "skye", "rosa", "ben"],
        "beats": beats}
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w"), indent=1)
print(len(beats), "beats")
