"""Writes plan.json for "Ugly Goes BOING" (run in this folder: python make_plan.py $PWD). Film look: free cameras everywhere.
+x is the LEFT of the picture, the camera stands on the +y side."""
import json
import math
import re
import sys

CLIP = sys.argv[1]
GATE, BOG = "mirror_gate", "bog_swamp"
DAY, SW, OPEN = "film_town", "film_swamp", "film_swamp_open"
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


def inward(kind, a):
    """Everything below is written with + = "looks to the left of the picture"; the engine turns the other way."""
    a = dict(a)
    neg = lambda ks: [[t, [v[0], v[1], -v[2]]] for t, v in ks]
    if kind in ("toon", "bather", "mirror") and a.get("pose"):
        j = "rot" if kind == "mirror" else "head"
        a["pose"] = [[t, dict(q, **({j: [q[j][0], q[j][1], -q[j][2]]} if j in q else {}))] for t, q in a["pose"]]
    if kind == "frog" and a.get("head"):
        a["head"] = neg(a["head"])
    return a


def beat(text, set_, place=None, do=(), **kw):
    place = {k: [v[0], v[1], -v[2] if abs(v[2]) < 80 else v[2]] for k, v in (place or {}).items()}
    kw.setdefault("life", [0, 0])
    kw.setdefault("samples", 6)
    kw.setdefault("look", DAY if set_ == GATE else SW)
    beats.append(dict(text=text, set=set_, place=place or {}, do=fix(text, list(do)), **fix(text, kw)))


def CAM(at, *keys, **kw): return dict(at=at, cam=[list(k) for k in keys], **kw)
def F(who, face, at=0): return dict(who=who, do="face", face=face, at=at, **({"now": True} if at == 0 else {}))


def P(who, pose, at=0, face=None, keep=True):
    if isinstance(pose, dict) and "head.turn" in pose:
        pose = dict(pose, **{"head.turn": -pose["head.turn"]})
    d = dict(who=who, do="pose", pose=pose, at=at, keep=keep)
    if at == 0:
        d["now"] = True
    return dict(d, face=face) if face else d


def LOOK(who, turn=0, nod=0, at=0): return dict(who=who, do="look", turn=-turn, nod=nod, at=at, **({"now": True} if at == 0 else {}))
def V(who, do, at=0, **a): return dict(who=who, do=do, at=at, **a)


def prop(kind, x, y, z=0.0, yaw=0, name=None, path=None, show=None, hide=None, scale=None, **args):
    d = dict(prop=kind, pos=[x, y, z], yaw=-yaw if abs(yaw) < 80 else yaw, name=name or kind)
    args = inward(kind, args)
    for k, v in (("path", path), ("show", show), ("hide", hide), ("scale", scale)):
        if v is not None:
            d[k] = v
    if args:
        d["args"] = args
    return d


def toon(who, x, y, z=0.0, yaw=0, name=None, **a):
    show, hide, path = a.pop("show", None), a.pop("hide", None), a.pop("path", None)
    return prop("toon", x, y, z, yaw, name or who, path, show, hide, who=who, **a)


def lamp(x, y, z, energy, color="#fff0d0", radius=1.2): return prop("glow_lamp", x, y, z, 0, None, energy=energy, color=color, radius=radius)


MX, MY, PX, PY = 2.5, -1.2, -2.5, 2.0                             # mirror, launch pad


def at_(w, d):
    """"@word" shifted by d seconds."""
    if isinstance(w, (int, float)):
        return round(w + d, 3)
    m = re.match(r"(@[a-z']+)([+-][\d.]+)?$", w)
    return "%s%+.2f" % (m.group(1), float(m.group(2) or 0) + d)


def squash(t, lead=0.30): return [[0, 0], [at_(t, -lead), 0], [at_(t, -0.05), 1.0], [t, 1.0], [at_(t, 0.03), 0]]
def PAD(t=None, x=PX, y=PY, r=1.75, **a): return prop("boing", x, y, 0, 0, "launch pad", **(dict(load=squash(t), fire=[t], r=r) if t is not None else dict(r=r)), **a)


def FLY(who, t, v=(-1.5, -5, 34), x=PX, y=PY, yaw=0, name=None, g=30, spin=(320, 30, 40), faces=None, **a):
    return prop("flyer", x, y, 0, yaw, (name or who) + " launched", who=who, at=t, load=squash(t), v=list(v), g=g, spin=list(spin), faces=faces or [[0, "worried"], [at_(t, -0.25), "shock"], [at_(t, 0.04), "scream"]], **a)


def FALL(who, t, p, v=(-5, 2, -20), g=18, spin=(-300, 40, 0), faces=None, name=None, **a):
    return prop("flyer", 0, 0, 0, 0, (name or who) + " falls", who=who, at=t, fall=list(p), v=list(v), g=g, spin=list(spin), faces=faces or [[0, "scream"]], **a)


def MIR(face, x=MX, y=MY, yaw=-10, stand=True, **a): return prop("mirror", x, y, 0, yaw, "magic mirror", face=face, stand=stand, **a)


def TILT(c0, t0, c1, t1, fov, up, fov1=None): return [[0, c0, t0, fov], [up, c0, t0, fov], [up + 0.35, c1, t1, fov1 or fov]]


KEY = lamp(0.5, 12.0, 8.0, 700)
SKEY = lamp(0.5, 11.0, 7.0, 520, "#fff2d8")

# ------------------------------------------------------------------ the rule
# 0 hook: BOING
beat("In this town, ugly people get launched", GATE, {"v2": [0.1, -7.2, -10]},
     [F("v2", "shock"), LOOK("v2", -12, -14), P("v2", "hands_on_head", 0.12)], samples=8,
     props=[MIR([[0, "shout"]], red=[[0, 0.75], [0.5, 0.75], [0.9, 0.2]], look=[[0, [-0.9, -0.5]], [0.25, [-0.9, 0.9]]], pose=[[0, {"rot": [-6, 0, -14]}], [0.2, {"rot": [6, 0, -14]}]]),
            prop("boing", PX, PY, 0, 0, "launch pad", load=[[0, 1.0], [0.10, 1.0], [0.13, 0]], fire=[0.12]),
            prop("flyer", PX, PY, 0, 0, "ugly people launched", who="v5", at=0.12, load=[[0, 1.0], [0.10, 1.0], [0.13, 0]], v=[-0.3, -4.5, 35], g=27, spin=[330, 20, 60], faces=[[0, "shock"], [0.15, "scream"]]),
            prop("puffs", PX, PY, 0.6, 0, "dust", at=[0.13], n=14, r=3.2, up=1.6, size=0.7, color="#efe2cc"), KEY],
     shots=[CAM(0, [0, [-0.3, 18.6, 3.0], [-0.1, 0, 6.0], 57], [0.18, [-0.3, 18.6, 3.0], [-0.1, 0, 6.2], 57], [0.62, [-0.5, 18.2, 2.8], [-0.8, 0, 15.5], 60], [1.54, [-0.6, 17.6, 2.6], [-1.6, -6, 24.0], 60], shake=0.02)],
     sfx=[["boing", 0.12, 1.0], ["whoosh", 0.16, 0.9], ["whoosh", 0.9, 0.6]])
# 1 splash
beat("into the swamp. Forever.", BOG, look=OPEN, props=[FALL("v5", 0, [3.6, -15.5, 21], v=(-11.5, 2.4, -26), g=30, spin=(-340, 60, 0), floor=0.4, name="v5"),
            prop("splat", -3.2, -13.2, -0.6, 0, "splash", at=[0.52], n=95, r=0.24, up=19, spread=7.5, color="#7f9a3c", g=38),
            toon("v5", -3.0, -9.4, -3.1, 6, "v5 in the swamp", show="@forever-0.24", faces=[[0, "shock"], ["@forever+0.10", "sad"]], pose=[[0, {"loc": [0, 0, -0.9], "ra": [70, 0, 34], "la": [70, 0, -34]}], ["@forever-0.02", {"loc": [0, 0, 0.1]}], ["@forever+0.14", {"loc": [0, 0, 0], "ra": [14, 0, 24], "la": [14, 0, -24], "head": [0, 0, 0]}], ["@forever+0.35", {"head": [10, 0, 0]}]]),
            prop("lilypad", -3.0, -9.4, 0.0, 0, "lily pad hat", show="@forever-0.24", r=1.0, flower="petal", pose=[[0, {"loc": [0, 0, 1.75], "rot": [6, 8, 30]}], ["@forever-0.02", {"loc": [0, 0, 2.72]}], ["@forever+0.14", {"loc": [0, 0, 2.60]}], ["@forever+0.35", {"loc": [0, 0.10, 2.56], "rot": [-12, 8, 30]}]]),
            prop("splat", -3.0, -9.4, -0.6, 0, "drops", at=["@forever-0.22"], n=34, r=0.15, up=9, spread=4, color="#7f9a3c", ring=True), SKEY],
     shots=[CAM(0, [0, [-1.8, 4.6, 5.6], [0.6, -16, 9.0], 56], [0.45, [-1.8, 4.2, 5.4], [-2.4, -14, 3.6], 54], [1.1, [-1.8, 3.8, 5.0], [-2.8, -13, 2.8], 52], shake=0.02),
            CAM("@forever-0.26", [0, [-2.4, -1.0, 2.7], [-3.0, -9.4, 1.6], 38], [1.1, [-2.5, -1.8, 2.5], [-3.0, -9.4, 1.6], 36])],
     sfx=[["whoosh", 0.0, 0.9], ["splash", 0.52, 1.0], ["splash", "@forever-0.22", 0.45], ["ui_drop", "@forever+0.15", 0.5]])
# 2 the mirror
beat("The magic mirror decides. One look.", GATE, props=[MIR([[0, "smug"], ["@one-0.1", "squint"]], yaw=-4, x=0, look=[[0, [0.2, 0]], ["@decides", [-0.7, 0]], ["@one-0.1", [0, 0]], ["@look", [0, -0.2]], ["@look+0.25", [0, 0.5]]],
                                                          pose=[[0, {"rot": [0, 0, 0], "loc": [0, 0, 0]}], ["@one-0.12", {}], ["@look", {"rot": [-9, 0, 0]}]]), lamp(0.5, 9, 8, 420)],
     shots=[CAM(0, [0, [2.6, 12.6, 2.6], [0, -1, 5.0], 50], ["@one-0.1", [1.6, 10.6, 3.2], [0, -1, 5.0], 48]), CAM("@one-0.1", [0, [0.5, 7.6, 4.6], [0, -1, 4.9], 40], [1.0, [0.1, 5.6, 4.6], [0, -1, 4.8], 40])],
     sfx=[["sparkle", "@magic", 0.5], ["ui_question", "@look", 0.45]])
# 3 big nose
beat("Big nose? Ugly. Boing.", GATE, props=[MIR([[0, "squint"], ["@ugly-0.08", "shout"], ["@boing+0.35", "smug"]], red=[[0, 0], ["@ugly-0.1", 0], ["@ugly", 0.9], ["@boing", 0.4], ["@boing+0.4", 0]], look=[[0, [-0.9, -0.3]], ["@boing+0.05", [-0.8, -0.3]], ["@boing+0.4", [-0.8, 1.0]]], talk=[["@ugly", "@ugly+0.3"]], yaw=-22),
            PAD("@boing+0.05"), FLY("nosey", "@boing+0.05", v=(-0.4, -4, 36), start=[0, 0, -34], spin=(300, 10, 90), faces=[[0, "happy"], ["@nose", "smug"], ["@ugly+0.05", "shock"], ["@boing+0.08", "scream"]]), prop("puffs", PX, PY, 0.6, 0, "dust", at=["@boing+0.06"], n=14, r=3.2, up=1.6, size=0.7, color="#efe2cc"), KEY],
     shots=[CAM(0, [0, [-0.4, 9.6, 5.6], [-2.4, 2.0, 5.4], 38], [0.7, [-0.7, 8.4, 5.6], [-2.4, 2.0, 5.5], 36]), CAM("@ugly-0.06", [0, [0.9, 6.6, 4.4], [2.4, -1.2, 5.0], 44], [0.4, [1.0, 5.8, 4.3], [2.4, -1.2, 5.0], 44], shake=0.03),
            CAM("@boing-0.03", *TILT([-0.2, 19.0, 2.6], [-0.1, 0, 5.4], [-0.4, 18.6, 2.4], [-1.0, -2, 15.5], 56, 0.13), shake=0.02)],
     sfx=[["ui_question", "@nose", 0.4], ["ui_error", "@ugly", 0.8], ["boing", "@boing+0.05", 1.0], ["whoosh", "@boing+0.1", 0.9]])
# 4 bad haircut: she flies at the camera
beat("Bad haircut? Ugly. Boing.", GATE, props=[MIR([[0, "squint"], ["@ugly-0.08", "shout"], ["@boing+0.3", "laugh"]], red=[[0, 0], ["@ugly-0.1", 0], ["@ugly", 0.9], ["@boing", 0.4], ["@boing+0.4", 0]], look=[[0, [-0.9, -0.3]], ["@boing+0.05", [-0.8, -0.3]], ["@boing+0.4", [-0.8, 1.0]]], talk=[["@ugly", "@ugly+0.3"]], yaw=-22),
            PAD("@boing+0.05"), FLY("frizz", "@boing+0.05", v=(0.5, 5.0, 33), g=26, start=[0, 0, 16], spin=(105, 0, 24), faces=[[0, "joy"], ["@haircut", "grin"], ["@ugly+0.05", "shock"], ["@boing+0.08", "scream"]],
                                    stand=dict(ra=[[0, [150, 0, 20]], [0.5, [160, 0, 30]], ["@ugly", [150, 0, 20]], ["@ugly+0.2", [20, 0, 14]]], la=[[0, [10, 0, -14]]], head=[[0, [0, 14, 10]], [0.5, [0, -14, -10]], ["@ugly", [0, 0, 0]]])),
            prop("puffs", PX, PY, 0.6, 0, "dust", at=["@boing+0.06"], n=14, r=3.2, up=1.6, size=0.7, color="#efe2cc"), KEY],
     shots=[CAM(0, [0, [-2.0, 9.4, 5.2], [-2.5, 2.0, 5.2], 40], [0.7, [-2.4, 8.0, 5.4], [-2.5, 2.0, 5.5], 38]), CAM("@ugly-0.06", [0, [0.6, 9.4, 3.0], [1.6, -1.2, 5.0], 50], [0.4, [0.8, 8.6, 2.9], [1.8, -1.2, 5.0], 48], shake=0.03),
            CAM("@boing-0.03", [0, [-2.2, 7.4, 27.0], [-2.3, 1.6, 0], 52], [0.9, [-2.2, 8.4, 27.6], [-2.2, 3.0, 2], 52], shake=0.02)],
     sfx=[["ui_error", "@ugly", 0.8], ["boing", "@boing+0.05", 1.0], ["whoosh", "@boing+0.3", 1.0]])

# ------------------------------------------------------------------ Bogg
beat("I'm Bogg. I'm a troll.", BOG, {"bogg": [0.8, 0.4, -6]}, [F("bogg", "happy"), V("bogg", "wave", "@bogg-0.1", side="r"), P("bogg", "hips", "@i'm+0.62", "smug")], props=[prop("frog", -3.1, 2.4, 0.02, 16, "pickles", hop=[[0.15, 0.75, 1]], talk=[]), SKEY],
     shots=[CAM(0, [0, [0.2, 11.6, 5.4], [0.6, 0.4, 5.0], 46], [0.5, [0.2, 9.8, 5.5], [0.7, 0.4, 5.4], 42]), CAM("@troll-0.1", [0, [-1.4, 14.2, 2.2], [-0.3, 0.4, 3.9], 46], [1, [-1.3, 13.2, 2.4], [-0.3, 0.4, 3.9], 46])],
     not_shown={"troll": "Bogg"}, sfx=[["giant_step", 0.05, 0.35], ["ui_pop", "@troll", 0.5]])
beat("It launched me twice.", GATE, props=[MIR([[0, "shout"], ["@launched+0.35", "smug"], ["@twice-0.12", "shout"], ["@twice+0.5", "ew"]], red=[[0, 0.8], [0.4, 0.1], ["@twice-0.12", 0.8], ["@twice+0.5", 0]], look=[[0, [-0.9, 0]], ["@launched+0.3", [-0.8, 1]], ["@twice-0.1", [-0.9, 0.2]], ["@twice+0.5", [-0.8, 1]]], yaw=-22),
            prop("boing", PX, PY, 0, 0, "launch pad", load=[[0, 0.9], ["@launched+0.02", 1], ["@launched+0.05", 0], ["@twice+0.10", 0], ["@twice+0.36", 1], ["@twice+0.40", 0]], fire=["@launched+0.03", "@twice+0.38"], r=2.0),
            prop("flyer", PX, PY, 0, 0, "bogg launched", who="bogg", at="@launched+0.03", load=[[0, 1]], v=[-0.5, -4, 33], g=30, spin=[250, 30, 40], faces=[[0, "scream"]], hide="@twice-0.12"),
            prop("flyer", PX, PY, 0, 4, "bogg launched twice", who="bogg", at="@twice+0.38", load=[[0, 0], ["@twice+0.10", 0], ["@twice+0.36", 1]], v=[-0.4, -3, 30], g=28, spin=[0, 0, 60], calm=True, faces=[[0, "sus"]], show="@twice-0.12", arms=dict(ra=[62, 0, 30], la=[62, 0, -30])),
            prop("puffs", PX, PY, 0.6, 0, "dust", at=["@launched+0.05", "@twice+0.40"], n=16, r=3.8, up=1.9, size=0.8, color="#efe2cc"), KEY],
     shots=[CAM(0, [0, [-0.2, 19.6, 2.6], [-0.1, 0, 5.8], 57], [0.18, [-0.2, 19.6, 2.6], [-0.1, 0, 6.2], 57], [0.45, [-0.4, 19.2, 2.4], [-1.0, -2, 14.0], 57], shake=0.03),
            CAM("@twice-0.12", [0, [-2.2, 12.6, 5.0], [-2.5, 2.0, 5.2], 46], [0.46, [-2.2, 12.2, 5.0], [-2.5, 2.0, 5.0], 46], [0.75, [-2.2, 12.0, 4.0], [-2.7, 0.0, 14.0], 52], [1.6, [-2.2, 12.0, 3.6], [-2.9, -2, 21.0], 54], shake=0.02)],
     sfx=[["boing", "@launched+0.03", 1.0], ["whoosh", "@launched+0.1", 0.8], ["ui_error", "@twice-0.1", 0.6], ["boing", "@twice+0.38", 1.0], ["whoosh", "@twice+0.45", 0.8]])
beat("But here's a secret.", BOG, {"bogg": [0.6, 1.2, -4]}, [F("bogg", "sus"), LOOK("bogg", 30, 0), LOOK("bogg", -30, 0, "@here's"), LOOK("bogg", 0, 4, "@secret+0.12"), F("bogg", "smug", "@secret+0.12"), P("bogg", {"rarm.swing": 138, "rarm.twist": 10, "torso.pitch": 14}, "@secret-0.15")], props=[SKEY],
     shots=[CAM(0, [0, [0.2, 9.6, 5.8], [0.6, 1.2, 5.6], 42], ["@secret-0.1", [0.3, 8.6, 5.7], [0.6, 1.4, 5.5], 40], [1.2, [0.4, 7.9, 5.6], [0.6, 1.6, 5.4], 40])], not_shown={"secret": "he whispers"}, sfx=[["ui_question", "@secret", 0.35]])
beat("The swamp is awesome.", BOG, {"bogg": [3.9, -1.6, -12]}, [F("bogg", "joy"), P("bogg", "both_arms_up", 0.1, "joy")],
     props=[prop("frog", 0.6, 0.6, 0.0, 8, "pickles", hop=[[0.1, 1.5, 3]], mouth=[[0, "open"]]), prop("confetti", 2.6, -1.0, 1.0, 0, "petals", at=["@awesome"], n=60, r=6, up=9), SKEY],
     shots=[CAM(0, [0, [1.6, 13.6, 3.4], [2.3, -8, 5.4], 55], [1.5, [-0.8, 19.5, 6.8], [2.3, -14, 7.2], 57], ease="linear")], sfx=[["sparkle", "@awesome", 0.7], ["bird", 0.1, 0.5]])
TUB = dict(scale=1.35)
beat("Mud baths.", BOG, props=[prop("tub", 0, 0, 0, 0, "mud bath", slosh=[[0, 0.3]], long=1.14, **TUB), toon("bogg", 1.5, -0.1, -0.85, -10, "bogg baths", nolegs=True, faces=[[0, "sleep"], ["@baths+0.15", "love"]], pose=[[0, {"ra": [58, 0, 60], "la": [58, 0, -60], "head": [-10, 8, 0]}], [0.5, {"head": [-10, -6, 0]}], [1.0, {"head": [-6, 4, 0]}]]),
            prop("frog", -2.7, 0.2, 2.55, 14, "pickles", pose=[[0, {"loc": [0, 0, 0]}], [0.5, {"loc": [0, 0, 0.14]}], [1.0, {"loc": [0, 0, 0]}]], arms=[[0, [40, 40]]]), SKEY],
     shots=[CAM(0, [0, [-0.3, 17.0, 6.4], [-0.2, 0, 3.5], 47], [1, [-0.2, 15.2, 6.0], [-0.2, 0, 3.6], 47])], sfx=[["squelch", 0.05, 0.7], ["ui_pop", 0.45, 0.4]])
beat("Free mushrooms.", BOG, {"bogg": [1.3, 0.2, -6]}, [F("bogg", "joy"), P("bogg", {"arms.swing": [84, 84], "arms.twist": [26, 26]}, 0), F("bogg", "love", "@mushrooms+0.2")],
     props=[prop("shroom", 1.25, 2.95, 3.35, 0, "mushrooms", h=1.0, r=0.85, bite=["@mushrooms-0.02", "@mushrooms+0.35"], pose=[[0, {"rot": [-10, 6, 0]}]]), prop("shroom", 4.6, -1.2, 0, 0, "mushrooms", h=4.2, r=2.4, cap="cap_o", seed=6), prop("shroom", 3.4, 2.7, 0, 0, "mushrooms", h=1.4, r=0.95, seed=8), prop("shroom", -4.4, -1.6, 0, 0, "mushrooms", h=5.4, r=2.7, seed=9),
            prop("frog", -1.9, 2.8, 0.0, 12, "pickles", mouth=[[0, "open"], ["@mushrooms+0.1", "smile"]], arms=[[0, [84, 84]]]), prop("shroom", -1.85, 4.0, 1.0, 0, "mushrooms", h=0.9, r=0.62, cap="cap_p", bite=["@mushrooms+0.1"]), SKEY],
     shots=[CAM(0, [0, [0.2, 15.4, 3.4], [0.5, 0, 4.1], 47], [1, [0.3, 14.4, 3.4], [0.5, 0, 4.1], 47])], sfx=[["ui_pop", 0.02, 0.5], ["wood_knock", "@mushrooms", 0.5], ["wood_knock", "@mushrooms+0.35", 0.5]])
beat("No neighbors.", BOG, {"bogg": [1.6, -5.2, -8]}, [F("bogg", "smug"), P("bogg", {"larm.swing": 14, "larm.raise": 66, "rarm.raise": 26, "rarm.swing": -5, "rarm.twist": 22, "head.turn": -14}, 0, "smug")], props=[prop("frog", -5.4, -2.6, 0.0, 14, "pickles", head=[[0, [0, 0, 0]], ["@neighbors", [0, 14, 0]], ["@neighbors+0.3", [0, -14, 0]]]), lamp(-1, 7, 7, 520, "#fff2d8")],
     shots=[CAM(0, [0, [-0.6, 12.6, 4.2], [-0.4, -6.2, 4.4], 50], [0.9, [-0.8, 11.0, 4.2], [-0.6, -6.2, 4.3], 50])], sfx=[["wood_knock", "@neighbors", 0.5], ["bird", 0.2, 0.5]])
beat("And swamp mud makes anything shiny.", BOG, {"bogg": [0.7, 0.4, -4]}, [F("bogg", "happy"), P("bogg", {"larm.swing": 66, "larm.twist": 24, "rarm.swing": 88, "rarm.twist": 34}, 0), P("bogg", {"larm.swing": 66, "larm.twist": 24, "rarm.swing": 70, "rarm.twist": 46}, 0.22), P("bogg", {"larm.swing": 66, "larm.twist": 24, "rarm.swing": 92, "rarm.twist": 30}, 0.44), P("bogg", {"larm.swing": 66, "larm.twist": 24, "rarm.swing": 70, "rarm.twist": 46}, 0.66),
                                                                       P("bogg", {"larm.swing": 74, "larm.twist": 20, "rarm.swing": 14, "rarm.raise": 16}, "@anything+0.1"), F("bogg", "love", "@shiny")],
     props=[prop("pan", -0.4, 2.95, 3.55, 0, "shiny frying pan", iron=True, dirty=[[0, 1.0], ["@mud", 0.95], ["@anything+0.25", 0.0]], gleam=["@shiny-0.05", "@shiny+0.5"], pose=[[0, {"rot": [8, -34, 8]}], ["@anything", {}], ["@shiny-0.05", {"loc": [0, 0.3, 0.55], "rot": [4, -28, 4]}]]),
            prop("mudpool", -2.3, 3.4, 0.10, 0, "swamp mud", rx=1.7, ry=1.2), prop("splat", -0.4, 3.4, 3.4, 0, "mud", at=["@mud", "@makes+0.1"], n=12, r=0.09, up=5, spread=3, ring=False), lamp(0.5, 11, 7, 420, "#fff2d8")],
     shots=[CAM(0, [0, [-0.9, 13.6, 4.4], [-0.5, 1.6, 2.9], 50], ["@mud", [-0.8, 12.6, 4.6], [-0.4, 1.2, 3.2], 49], ["@anything", [-0.2, 9.8, 4.8], [0.2, 0.6, 4.4], 42], [1.4, [-0.2, 8.6, 4.9], [0.1, 0.8, 4.7], 41]), CAM("@shiny+0.35", [0, [0.0, 7.4, 4.8], [-0.2, 2.6, 4.3], 38], [0.7, [-0.1, 6.9, 4.7], [-0.2, 2.6, 4.3], 37])],
     sfx=[["squelch", "@mud", 0.7], ["cloth", "@makes", 0.6], ["cloth", "@anything", 0.6], ["sparkle", "@shiny", 0.9]])

# ------------------------------------------------------------------ Pickles
beat("It's just me and my best friend, Pickles.", BOG, {"bogg": [1.7, 0.2, -8]}, [F("bogg", "happy"), P("bogg", {"rarm.swing": 100, "rarm.twist": 62}, "@me-0.05"), P("bogg", {"larm.swing": 50, "larm.raise": 46, "rarm.swing": 0, "head.turn": -16, "head.tilt": 6}, "@best", "joy")],
     props=[prop("frog", -1.9, 1.9, 0.0, 10, "pickles frog friend", pose=[[0, {"loc": [-5.2, -1.5, 0]}], ["@my", {"loc": [-5.2, -1.5, 0]}], ["@friend", {"loc": [0, 0, 0]}]], hop=[["@my", "@friend", 2]], talk=[["@pickles", "@pickles+0.35"]], arms=[[0, [0, 0]], ["@pickles-0.1", [0, 0]], ["@pickles+0.1", [140, 0]], ["@pickles+0.35", [110, 0]], ["@pickles+0.55", [140, 0]]]), SKEY],
     shots=[CAM(0, [0, [1.2, 11.0, 5.4], [1.5, 0.2, 4.9], 44], ["@my", [1.0, 11.2, 5.2], [1.0, 0.2, 4.5], 46], ["@friend", [0.0, 13.6, 4.4], [0.1, 0.4, 3.5], 47]), CAM("@pickles-0.06", [0, [-1.2, 7.0, 2.0], [-1.9, 1.9, 1.45], 40], [0.8, [-1.4, 6.4, 1.9], [-1.9, 1.9, 1.45], 39])],
     sfx=[["ui_pop", "@my+0.15", 0.5], ["ui_pop", "@friend-0.1", 0.5], ["ui_confirm", "@pickles", 0.4]])
beat("He's a frog. He says he's a prince. He is not.", BOG, {"bogg": [1.9, -0.6, -10]}, [F("bogg", "sus"), LOOK("bogg", -14, 14), V("bogg", "shock", 90), P("bogg", {"arms.swing": [62, 66], "arms.twist": [58, 54]}, 0, "sus"), LOOK("bogg", 22, 4, "@is"), LOOK("bogg", -22, 4, "@is+0.18"), LOOK("bogg", 18, 4, "@is+0.36"), LOOK("bogg", 0, 0, "@is+0.54")][0:2] +
     [P("bogg", {"arms.swing": [62, 66], "arms.twist": [58, 54]}, 0, "sus"), LOOK("bogg", 24, 4, "@is-0.05"), LOOK("bogg", -24, 4, "@is+0.13"), LOOK("bogg", 20, 4, "@is+0.31"), LOOK("bogg", -4, 0, "@is+0.49")],
     props=[prop("frog", -1.7, 1.9, 0.0, 8, "pickles frog prince", mouth=[[0, "smile"], ["@is", "frown"]], talk=[["@says", "@prince+0.3"]], arms=[[0, [0, 0]], ["@says", [0, 0]], ["@he's+1.05", [0, 0]], ["@prince-0.12", [150, 20]], ["@prince+0.3", [150, 20]], ["@is", [0, 0]]], head=[[0, [0, 0, 0]], ["@frog", [0, 12, 0]], ["@says", [-6, 0, 0]], ["@prince", [-14, -8, 0]], ["@is", [0, 0, 0]], ["@not", [0, 0, 26]]], look=[[0, [0, 0]], ["@is+0.2", [0, 0]], ["@not+0.1", [0.9, 0.9]]]),
            prop("hearts", -1.7, 1.9, 2.3, 0, "sparkles", at=["@prince"], n=5, color="#ffd24a", s=0.16, up=1.8), lamp(-0.5, 9, 5, 420, "#fff2d8")],
     shots=[CAM(0, [0, [-1.6, 7.0, 1.7], [-1.7, 1.9, 1.5], 40], ["@says", [-1.3, 6.6, 1.6], [-1.7, 1.9, 1.5], 40], ["@prince+0.3", [-1.0, 5.9, 1.2], [-1.7, 1.9, 1.7], 40]), CAM("@is-0.3", [0, [-0.4, 14.4, 4.2], [0.2, 0, 3.7], 46], [1.3, [-0.3, 13.2, 4.2], [0.2, 0, 3.8], 45])],
     sfx=[["ui_pop", "@frog", 0.5], ["sparkle", "@prince", 0.6], ["ui_error", "@not", 0.6]])

# ------------------------------------------------------------------ the mirror gets picky
beat("Then one morning, the mirror got picky.", GATE, {"v1": [-1.0, 1.4, 8], "v4": [-4.4, 0.6, 12], "v3": [-2.9, -3.8, 12]}, [F("v1", "worried"), F("v4", "worried"), F("v3", "worried"), LOOK("v1", 26, 0), LOOK("v4", 26, 0), LOOK("v3", 30, 0), F("v1", "shock", "@picky-0.1"), F("v4", "shock", "@picky"), F("v3", "shock", "@picky+0.1"), P("v1", "hands_on_face", "@picky"), P("v4", "cover", "@picky+0.1")],
     props=[MIR([[0, "smug"], ["@the", "squint"]], x=3.2, y=-0.4, yaw=-24, look=[[0, [-0.4, 0]], ["@the", [-0.9, -0.6]], ["@mirror+0.2", [-0.9, 0.5]], ["@picky", [-0.5, -0.3]], ["@picky+0.3", [-0.9, 0.1]]], pose=[[0, {"rot": [0, 0, 0]}], ["@the", {}], ["@got", {"rot": [-12, 0, -10], "loc": [-0.2, 0.3, 0]}]], red=[[0, 0], ["@picky", 0.15]]), KEY],
     shots=[CAM(0, [0, [0.6, 18.0, 6.2], [-0.6, -3, 5.6], 57], ["@the", [0.5, 16.8, 5.4], [-0.6, -2, 5.1], 56]), CAM("@the", [0, [0.6, 11.4, 4.0], [2.6, -0.4, 5.0], 48], [1.4, [1.2, 9.4, 4.2], [2.9, -0.4, 5.0], 46])],
     sfx=[["bird", 0.1, 0.6], ["sting_low", "@picky", 0.35], ["ui_question", "@picky", 0.4]])
beat("It launched the baker for having flour on his nose.", GATE, props=[MIR([[0, "squint"], ["@for", "ew"], ["@his+0.05", "shout"], ["@nose+0.5", "smug"]], red=[[0, 0], ["@his", 0], ["@nose", 0.9], ["@nose+0.6", 0]], look=[[0, [-0.9, -0.3]], ["@nose+0.12", [-0.9, -0.2]], ["@nose+0.5", [-0.8, 1.0]]], yaw=-22),
            PAD("@nose+0.14"), FLY("fbaker", "@nose+0.14", v=(-0.4, -4, 35), faces=[[0, "happy"], ["@flour", "blank"], ["@his", "shock"], ["@nose+0.18", "scream"]], stand=dict(ra=[[0, [150, 0, 20]], [0.35, [160, 0, 36]], [0.7, [150, 0, 18]], ["@for", [10, 0, 14]]], la=[[0, [10, 0, -14]]], head=[[0, [0, 8, 0]], ["@flour", [0, 0, 0]], ["@flour+0.2", [14, 0, 0]], ["@his", [0, 0, 0]]])),
            prop("puffs", PX, PY + 0.9, 5.7, 0, "flour", at=["@flour+0.1"], n=5, r=1.3, up=0.6, size=0.14, color="#ffffff"), prop("puffs", PX, PY, 0.6, 0, "dust", at=["@nose+0.16"], n=14, r=3.2, up=1.6, size=0.7, color="#efe2cc"), KEY],
     shots=[CAM(0, [0, [-0.3, 18.8, 4.0], [-0.1, 0, 5.2], 56], ["@for", [-0.6, 16.8, 4.4], [-0.4, 0, 5.2], 54]), CAM("@for", [0, [-2.0, 10.0, 5.8], [-2.5, 2.0, 5.9], 40], ["@his", [-2.2, 8.4, 5.8], [-2.5, 2.0, 5.9], 38]),
            CAM("@nose-0.02", *TILT([-0.9, 12.6, 1.4], [-2.0, 1, 5.2], [-0.9, 12.4, 1.2], [-2.4, 0, 16.0], 60, 0.20), shake=0.03)],
     sfx=[["hit_soft_light", "@flour", 0.4], ["ui_error", "@his+0.05", 0.7], ["boing", "@nose+0.14", 1.0], ["whoosh", "@nose+0.2", 0.9]])
WED = lambda who, x, dx, vx, vz, face, spin: prop("flyer", x, 1.6 + dx, 0, 0, who + " wedding", who=who, at="@launched+0.38", load=squash("@launched+0.38"), v=[vx, -3.0 + dx, vz], g=26, spin=list(spin), faces=[[0, face], ["@launched+0.15", "shock"], ["@launched+0.42", "scream"]])
beat("It launched a whole wedding.", GATE, props=[prop("boing", 0, 1.6, 0, 0, "big launch pad", load=squash("@launched+0.38"), fire=["@launched+0.38"], r=4.6), WED("groom", 1.35, 0.4, 0.9, 33, "joy", (210, 30, 40)), WED("bride", -1.35, 0.4, -0.7, 36, "love", (-160, 30, -60)), WED("mimi", 3.7, -1.2, 2.0, 38, "grin", (190, 0, 90)), WED("v3", -3.7, -1.2, -1.9, 31, "happy", (260, 60, 0)),
            prop("wcake", 0.0, 3.3, 1.22, 0, "wedding cake", scale=0.8, pose=[[0, {"loc": [0, 0, 0]}], ["@launched+0.08", {}], ["@launched+0.33", {"loc": [0, 0, -0.75]}], ["@launched+0.40", {"loc": [0, 0, 0.2]}], ["@launched+0.75", {"loc": [0.4, 1.0, 12.0], "rot": [-6, 24, 0]}], ["@launched+1.15", {"loc": [0.8, 2.0, 19.0], "rot": [-10, -20, 0]}], ["@launched+1.6", {"loc": [1.0, 3.0, 21.0], "rot": [-14, 30, 0]}]]),
            prop("confetti", 0, 1.6, 2.0, 0, "confetti", at=["@launched+0.40"], n=80, r=8, up=15), prop("puffs", 0, 2.4, 0.6, 0, "dust", at=["@launched+0.40"], n=18, r=5.5, up=1.8, size=0.9, color="#efe2cc"), KEY],
     shots=[CAM(0, [0, [0.3, 19.0, 3.6], [0, 0, 5.4], 55], ["@launched+0.36", [0.2, 18.0, 3.2], [0, 0, 5.4], 55], ["@launched+0.75", [0.2, 17.6, 2.4], [0, 0, 14.5], 60], [2.3, [0.2, 17.4, 2.2], [0, 0, 21.5], 62], shake=0.03)],
     sfx=[["ui_confirm", 0.0, 0.5], ["boing", "@launched+0.38", 1.0], ["boing", "@launched+0.42", 0.7], ["whoosh", "@launched+0.45", 1.0], ["whoosh", "@wedding+0.2", 0.7]])
beat("It even launched the king.", GATE, props=[MIR([[0, "squint"], ["@launched-0.05", "shout"], ["@king+0.4", "laugh"]], red=[[0, 0.1], ["@launched", 0.9], ["@king+0.3", 0]], look=[[0, [-0.9, -0.2]], ["@king+0.1", [-0.9, 0]], ["@king+0.4", [-0.8, 1.0]]], yaw=-22),
            PAD("@king+0.02"), FLY("king", "@king+0.02", v=(-0.4, -4, 34), start=[0, 0, 6], faces=[[0, "smug"], ["@launched", "sus"], ["@the", "shock"], ["@king+0.06", "scream"]], stand=dict(ra=[[0, [-6, 0, 40]], ["@the", [-6, 0, 40]], ["@king-0.05", [100, 0, 30]]], la=[[0, [-6, 0, -40]], ["@the", [-6, 0, -40]], ["@king-0.05", [100, 0, -30]]])),
            prop("puffs", PX, PY, 0.6, 0, "dust", at=["@king+0.04"], n=14, r=3.2, up=1.6, size=0.7, color="#efe2cc"), KEY],
     shots=[CAM(0, [0, [-2.4, 9.4, 3.8], [-2.5, 2.0, 5.0], 46], ["@launched", [-2.2, 8.4, 4.0], [-2.5, 2.0, 5.1], 44]), CAM("@launched+0.02", *TILT([-0.2, 19.0, 2.4], [-0.1, 0, 5.4], [-0.3, 18.6, 2.2], [-1.0, -2, 16.0], 56, 0.42), shake=0.02)],
     sfx=[["ui_confirm", 0.0, 0.4], ["ui_error", "@launched", 0.7], ["boing", "@king+0.02", 1.0], ["whoosh", "@king+0.08", 0.9]])
beat("He landed in my bathtub.", BOG, props=[prop("tub", 0, 0, 0, 0, "bathtub", slosh=[[0, 0.2], ["@bathtub", 0.2], ["@bathtub+0.1", 0.95], ["@bathtub+1.2", 0.5]], long=1.14, **TUB),
            toon("bogg", 1.75, -0.1, -0.85, -8, "bogg bathtub", nolegs=True, faces=[[0, "sleep"], ["@my", "blank"], ["@bathtub+0.12", "shock"], ["@bathtub+0.62", "sus"]], pose=[[0, {"ra": [58, 0, 60], "la": [58, 0, -60], "head": [-10, 6, 0]}], ["@my", {"head": [-24, 0, -20]}], ["@bathtub+0.02", {"loc": [0, 0, 0]}], ["@bathtub+0.2", {"loc": [0, 0, 0.55], "head": [0, 0, 0]}], ["@bathtub+0.45", {"loc": [0, 0, 0]}], ["@bathtub+0.62", {"head": [0, 0, 0]}], ["@bathtub+0.85", {"head": [4, 0, -34]}]]),
            FALL("king", "@landed-0.05", [-0.2, -3.6, 24.5], v=(-3.4, 5.4, -14), g=54, spin=(-420, 30, 0), floor=3.2),
            toon("king", -2.0, -0.5, -0.50, 4, "king bathtub", nolegs=True, show="@bathtub+0.10", faces=[[0, "dizzy"], ["@bathtub+0.75", "happy"]], pose=[[0, {"loc": [0, 0, 0.15], "ra": [150, 0, 30], "la": [150, 0, -30]}], ["@bathtub+0.12", {}], ["@bathtub+0.30", {"loc": [0, 0, 0.7]}], ["@bathtub+0.5", {"loc": [0, 0, 0], "ra": [58, 0, 50], "la": [58, 0, -50]}], ["@bathtub+0.75", {"head": [0, 0, 0]}], ["@bathtub+1.0", {"head": [0, 0, 24], "la": [160, 0, -30]}]]),
            prop("splat", -1.9, 0, 2.7, 0, "mud splash", at=["@bathtub+0.02"], n=120, r=0.24, up=17, spread=8, ring=False), SKEY],
     shots=[CAM(0, [0, [-0.4, 16.8, 6.4], [-0.3, 0, 5.4], 52], ["@bathtub", [-0.4, 16.0, 6.0], [-0.3, 0, 4.6], 50], ["@bathtub+1.3", [-0.4, 13.0, 5.6], [-0.3, 0, 3.8], 48], shake=0.02)],
     sfx=[["whoosh", "@landed", 0.9], ["splash", "@bathtub+0.02", 1.0], ["squelch", "@bathtub+0.12", 0.8]])

# ------------------------------------------------------------------ two hundred neighbours
rnd = __import__("random").Random(12)
GO = dict(look=SW)


def ring_spots(n, area, keep=(), dmin=2.3, seed=3, yaw=35):
    r, out, k = __import__("random").Random(seed), [], 0
    while len(out) < n and k < 60000:
        k += 1
        x, y = r.uniform(area[0], area[2]), r.uniform(area[1], area[3])
        if any(math.hypot(x - a, y - b) < dmin for a, b, *_ in out) or any(math.hypot(x - a, y - b) < c for a, b, c in keep):
            continue
        out.append([round(x, 2), round(y, 2), round(r.uniform(-yaw, yaw), 1)])
    return out


BANK = [s + [0.0] for s in ring_spots(64, (-12.5, -5.8, 13.0, 8.5), [(2.4, 1.5, 0)], 2.25, 3)]
WADE = [s + [-2.7] for s in ring_spots(46, (-13, -24, 17, -9.6), [(4, -26, 9.5)], 2.3, 5)]
PORCH = [[-1.2, -19.4, 4, 2.35], [1.4, -19.0, -4, 2.35], [6.4, -19.0, 0, 2.35], [9.0, -19.6, -10, 2.35]]
ROOF = [[-3.0, -25.0, 10, 13.6], [0.2, -24.6, -8, 14.6], [3.2, -24.6, 6, 14.8], [6.6, -24.6, -12, 14.6], [9.8, -25.2, -16, 13.8]]
LOTS = BANK + WADE + PORCH + ROOF
beat("By lunch, two hundred people were living in my swamp.", BOG, props=[prop("crowd", 0, 0, 0, 0, "two hundred people", spots=LOTS, seed=4, bob=0.45, speed=6.0), prop("garland", 0, 0, 0, 0, "washing", a=[-13, -7, 10], b=[2.5, -17, 11.5], sag=1.6, n=14), lamp(0, 16, 14, 1500, "#fff2d8", 2.5)],
     shots=[CAM(0, [0, [-2.0, 16.6, 9.2], [0.6, -6, 4.2], 54], ["@hundred", [-1.4, 17.4, 11.6], [1.4, -9, 4.6], 55], [2.6, [-0.6, 21.0, 16.0], [1.8, -12, 5.0], 56], ease="linear")], not_shown={"lunch": "bright midday"},
     sfx=[["ui_pop", "@two", 0.6], ["ui_pop", "@hundred", 0.6], ["splash", "@living", 0.4], ["splash", "@swamp", 0.4]])
SOME = [s for s in BANK if s[1] < -3.2] + WADE[:20]
beat("They used my towels.", BOG, props=[prop("towels", 0.4, -3.4, 0.0, 0, "towels", n=4, L=9.4, H=6.4, names=["BOGG", "MINE", "BOGG", "MINE"]), prop("bather", 2.4, 1.2, 0, -8, "towels", who="v1", color="#e8574a", faces=[[0, "joy"]], pose=[[0, {"ra": [150, 0, 20], "la": [20, 0, -20], "torso": [0, 6, 0]}], [0.18, {"ra": [120, 0, 30], "la": [50, 0, -30], "torso": [0, -6, 0]}], [0.36, {"ra": [150, 0, 20], "la": [20, 0, -20], "torso": [0, 6, 0]}], [0.54, {"ra": [120, 0, 30], "la": [50, 0, -30], "torso": [0, -6, 0]}], [0.72, {"ra": [150, 0, 20], "la": [20, 0, -20], "torso": [0, 6, 0]}], [0.90, {"ra": [120, 0, 30], "la": [50, 0, -30], "torso": [0, -6, 0]}], [1.2, {"ra": [150, 0, 20], "la": [20, 0, -20], "torso": [0, 6, 0]}]]),
            prop("bather", -2.0, 1.6, 0, 8, "towels", who="v5", color="#4aa8c8", faces=[[0, "happy"], ["@towels", "love"]], pose=[[0, {"ra": [60, 0, 10], "la": [60, 0, -10], "head": [0, 10, 0]}], [0.6, {"head": [0, -10, 0]}], [1.2, {"head": [0, 10, 0]}]]), prop("crowd", 0, 0, 0, 0, "people", spots=WADE[:18], seed=6, bob=0.3), SKEY],
     shots=[CAM(0, [0, [0.4, 14.4, 4.6], [0.2, 0, 4.2], 47], [1.3, [0.2, 12.8, 4.6], [0.2, 0, 4.2], 47])], sfx=[["cloth", 0.05, 0.8], ["cloth", "@towels", 0.8]])
beat("They ate my mushrooms.", BOG, {"v2": [1.9, 1.4, -6], "v6": [-1.9, 1.6, 8]}, [F("v2", "joy"), F("v6", "joy"), P("v2", {"arms.swing": [104, 104], "arms.twist": [24, 24]}, 0), P("v6", {"arms.swing": [104, 104], "arms.twist": [24, 24]}, 0), F("v2", "love", "@mushrooms+0.3"), F("v6", "love", "@mushrooms+0.3"), LOOK("v2", 0, 10, "@ate"), LOOK("v2", 0, -4, "@ate+0.18"), LOOK("v6", 0, 10, "@mushrooms"), LOOK("v6", 0, -4, "@mushrooms+0.18")],
     props=[prop("shroom", 1.75, 3.45, 2.65, 0, "mushrooms", h=1.0, r=0.85, bite=["@ate+0.05", "@mushrooms", "@mushrooms+0.4"]), prop("shroom", -1.8, 3.65, 2.65, 0, "mushrooms", h=1.0, r=0.85, cap="cap_o", bite=["@ate+0.2", "@mushrooms+0.2"]),
            toon("bogg", 0.1, -3.6, 0, 0, "bogg", faces=[[0, "shock"], ["@mushrooms", "scream"]], pose=[[0, {"ra": [168, 0, 0], "la": [168, 0, 0], "torso": [0, 4, 0]}], [0.5, {"torso": [0, -4, 0]}], [1.0, {"torso": [0, 4, 0]}], [1.5, {"torso": [0, -4, 0]}]]), prop("crowd", 0, 0, 0, 0, "people", spots=WADE[:22], seed=6, bob=0.3), SKEY],
     shots=[CAM(0, [0, [0.0, 15.6, 5.2], [0.0, 0, 4.2], 48], [1.5, [0.0, 14.0, 5.2], [0.0, 0, 4.2], 48])], sfx=[["wood_knock", "@ate+0.05", 0.6], ["wood_knock", "@mushrooms", 0.6], ["wood_knock", "@mushrooms+0.4", 0.6]])
beat("And my house started to sink.", BOG, {"bogg": [-1.9, -1.6, 14]}, [F("bogg", "worried"), LOOK("bogg", 40, 0), LOOK("bogg", 0, 0, "@started-0.05"), F("bogg", "terror", "@started"), P("bogg", "hands_on_head", "@sink-0.1", "scream")],
     props=[prop("sink", 0, 0, 0, 0, "swamp hut", keys=[[0, [0, 0, 0]], ["@house", [0, 0, 0]], ["@started", [-0.8, 0, 3]], ["@to", [-1.4, 0, -4]], ["@sink", [-3.4, 0, 5]], [2.6, [-5.2, 0, 8]]]),
            prop("splat", 4, -18, -0.6, 0, "splash", at=["@started", "@sink", "@sink+0.5"], n=50, r=0.28, up=12, spread=9, color="#7f9a3c"), prop("crowd", 0, 0, 0, 0, "people", spots=[s for s in WADE if s[0] > -2][:14] + [s for s in WADE if s[0] < -4][:8], seed=6, bob=0.3), lamp(-1, 9, 7, 520, "#fff2d8")],
     shots=[CAM(0, [0, [-1.9, 14.0, 4.6], [1.2, -14, 6.4], 55], [2.6, [-1.7, 11.6, 4.4], [1.0, -14, 5.6], 55], shake=0.02)], sfx=[["giant_creak", "@started", 1.0], ["giant_creak", "@sink", 1.0], ["splash", "@sink", 0.8], ["giant_step", "@sink+0.4", 0.6]])
beat("I just wanted my swamp back.", BOG, {"bogg": [0.4, 2.0, -3]}, [F("bogg", "sad"), LOOK("bogg", 0, 12), F("bogg", "teary", "@swamp"), LOOK("bogg", 0, 0, "@swamp")], props=[prop("crowd", 0, 0, 0, 0, "people", spots=[s for s in BANK if s[1] < -1.4][:22] + WADE[:16], seed=8, bob=0.7, speed=7.0), prop("confetti", 0.4, -4, 4, 0, "confetti", at=[0.1, 0.9], n=40, r=8, up=8), lamp(0.5, 10, 6.5, 460, "#fff2d8")],
     shots=[CAM(0, [0, [0.2, 10.4, 5.6], [0.4, 2.0, 5.2], 45], [1.9, [0.3, 8.4, 5.6], [0.4, 2.0, 5.4], 42])], sfx=[["ui_confirm", 0.1, 0.3], ["ui_drop", "@back", 0.5]])

# ------------------------------------------------------------------ back to the mirror
beat("So we marched right up to that mirror.", GATE, {"bogg": [-0.6, -13.5, 0]}, [F("bogg", "angry"), V("bogg", "walk", 0.0, to=[-0.6, 0.6])], props=[prop("frog", -4.0, 0, 0, 0, "pickles", [[0, -4.0, -12.0, 0, 0], [1.5, -3.6, 1.8, 0, 0]], hop=[[0, 1.5, 4]], mouth=[[0, "frown"]]), KEY,
            prop("puffs", 0, 0, 0.3, 0, "dust", at=["@marched", "@right", "@up", "@that"], n=6, r=4.5, up=0.5, size=0.26, color="#efe2cc")],
     shots=[CAM(0, [0, [-0.4, 6.0, 1.6], [-1.6, -13, 4.6], 52], ["@up", [-0.6, 12.4, 1.8], [-1.7, -4, 4.4], 53], [1.6, [-0.7, 15.0, 2.2], [-1.6, 0, 4.2], 50], shake=0.02)],
     sfx=[["giant_step", 0.05, 0.6], ["giant_step", "@marched+0.1", 0.6], ["giant_step", "@right", 0.6], ["giant_step", "@to", 0.6], ["giant_step", "@mirror", 0.6]], not_shown={"mirror": "next shot"})
beat("Pickles went first.", GATE, {"bogg": [-2.9, -7.4, 14]}, [F("bogg", "worried"), LOOK("bogg", 14, 8)], props=[MIR([[0, "smug"], ["@first", "squint"]], look=[[0, [-0.9, 0.2]], ["@first", [-0.9, -1.0]]], yaw=-22, pose=[[0, {"rot": [0, 0, 0]}], ["@went", {}], ["@first+0.2", {"rot": [-12, 0, -8]}]]), PAD(),
            prop("frog", PX, PY, 1.22, 10, "pickles", pose=[[0, {"loc": [-4.2, 2.0, -1.2]}], [0.1, {"loc": [-4.2, 2.0, -1.2]}], ["@first", {"loc": [0, 0, 0]}]], hop=[[0.1, "@first", 2]], head=[[0, [0, 0, 0]], ["@first+0.1", [-14, 0, 20]]]), KEY],
     shots=[CAM(0, [0, [-0.4, 17.6, 4.4], [-0.6, 0, 4.4], 55], [1.4, [-0.2, 15.6, 4.2], [-0.4, 0, 4.3], 54])], sfx=[["ui_pop", 0.2, 0.5], ["boing", "@first", 0.4]])
beat("\"Hello. I'm a prince.\"", GATE, props=[MIR([[0, "squint"]], look=[[0, [-0.9, -1.0]]], yaw=-22, pose=[[0, {"rot": [-12, 0, -8]}]]), PAD(), prop("frog", PX, PY, 1.22, 14, "pickles frog prince", talk=[[0, 0.32], ["@i'm", "@prince+0.35"]], arms=[[0, [150, 0]], [0.2, [110, 0]], [0.4, [150, 0]], ["@i'm", [20, 20]], ["@prince-0.1", [60, 60]], ["@prince+0.4", [20, 20]]], head=[[0, [-6, 0, 10]], ["@i'm", [0, 0, 0]], ["@prince", [-12, 10, 0]], ["@prince+0.55", [20, 0, 0]]]),
            prop("hearts", PX, PY, 3.4, 0, "sparkles", at=["@prince"], n=5, color="#ffd24a", s=0.15, up=1.7), lamp(-2, 9, 5, 260)],
     shots=[CAM(0, [0, [-1.9, 7.6, 2.7], [-2.5, 2.0, 2.65], 40], [1.5, [-2.1, 6.8, 2.6], [-2.5, 2.0, 2.75], 39])], sfx=[["ui_pop", 0.0, 0.4], ["sparkle", "@prince", 0.6]])
beat("\"Ugly!\" Boing.", GATE, {"bogg": [-2.9, -7.4, 10]}, [F("bogg", "worried"), F("bogg", "shock", "@boing+0.05"), P("bogg", "hands_on_head", "@boing+0.12", "scream")], props=[MIR([[0, "shout"], ["@boing+0.4", "smug"]], red=[[0, 0.95], ["@boing", 0.6], ["@boing+0.4", 0]], talk=[[0, 0.3]], look=[[0, [-0.9, -0.9]], ["@boing+0.05", [-0.9, -0.6]], ["@boing+0.4", [-0.8, 1]]], yaw=-22, pose=[[0, {"rot": [-14, 0, -8]}], ["@boing", {}], ["@boing+0.3", {"rot": [0, 0, 0]}]]), PAD("@boing+0.03"),
            prop("frog", PX, PY, 1.22, 6, "pickles launched", mouth=[[0, "frown"], ["@boing+0.03", "open"]], fly=[["@boing+0.03", 9]], lin=True, pose=[[0, {"loc": [0, 0, 0]}], ["@boing-0.24", {}], ["@boing", {"loc": [0, 0, -0.55]}], ["@boing+0.05", {"loc": [0, 0, 0.3], "rot": [0, 0, 0]}]] + [["@boing+%.2f" % (0.05 + 0.08 * i), {"loc": [-0.15 * i, -0.3 * i, 0.3 + 35 * 0.08 * i - 13.5 * (0.08 * i) ** 2], "rot": [26 * i, 0, 14 * i]}] for i in range(1, 17)]),
            prop("puffs", PX, PY, 0.6, 0, "dust", at=["@boing+0.05"], n=14, r=3.2, up=1.6, size=0.7, color="#efe2cc"), KEY],
     shots=[CAM(0, [0, [0.4, 7.4, 3.6], [2.3, -1.0, 4.7], 46], [0.4, [0.5, 6.6, 3.5], [2.3, -1.0, 4.7], 46], shake=0.03), CAM("@boing-0.04", *TILT([-0.9, 18.6, 2.6], [-0.9, 0, 5.2], [-1.0, 18.2, 2.4], [-1.6, -2, 14.5], 56, 0.16), shake=0.02)],
     sfx=[["ui_error", 0.0, 0.9], ["boing", "@boing+0.03", 1.0], ["whoosh", "@boing+0.1", 0.9]])
beat("Nobody launches my frog.", GATE, {"bogg": [0, 0.6, -2]}, [F("bogg", "angry"), LOOK("bogg", 0, 14), LOOK("bogg", 0, 0, 0.2), F("bogg", "furious", "@my-0.05"), P("bogg", {"arms.swing": [30, 30], "arms.raise": [22, 22], "torso.pitch": 10}, "@launches")],
     props=[prop("puffs", 1.15, 0.9, 6.3, 0, "steam", at=["@my", "@frog+0.2"], n=9, r=1.7, up=1.6, size=0.45, color="#ffffff"), prop("puffs", -1.15, 0.9, 6.3, 0, "steam", at=["@my", "@frog+0.2"], n=9, r=1.7, up=1.6, size=0.45, color="#ffffff"), lamp(0.6, 9, 5.5, 320)], look=DAY,
     shots=[CAM(0, [0, [0.4, 9.2, 4.2], [0, 0.6, 5.5], 44], ["@my", [0.2, 7.2, 4.4], [0, 0.6, 5.7], 41], [1.7, [0.1, 6.0, 4.6], [0, 0.6, 5.8], 40], shake=0.02)], not_shown={"frog": "just flew off"}, sfx=[["giant_step", 0.05, 0.6], ["giant_breath", "@my", 0.7], ["whoosh", "@my", 0.4]])
HAHA = [[0.1 * i, {"rot": [8 if i % 2 else -4, 5 if i % 4 < 2 else -5, 0], "loc": [0, 0, 0.35 if i % 2 else 0]}] for i in range(14)]
beat("The mirror laughed.", GATE, {"v2": [-3.6, -4.6, 12], "v4": [5.9, -5.6, -14]}, [F("v2", "worried"), F("v4", "worried")], props=[MIR([[0, "laugh"]], x=0.6, y=0, yaw=-6, talk=[[0, 9]], pose=HAHA, look=[[0, [0, 0.2]]]), KEY],
     shots=[CAM(0, [0, [-1.2, 12.0, 3.0], [0.4, 0, 5.2], 50], [1.2, [-0.6, 9.8, 3.0], [0.5, 0, 5.2], 50], shake=0.015)], sfx=[["metal", 0.0, 0.5], ["metal", 0.2, 0.5], ["metal", 0.4, 0.5], ["metal", 0.6, 0.5], ["metal", 0.8, 0.4]])
beat("\"You again? You're the ugliest thing I've ever seen!\"", GATE, {"bogg": [-3.3, 0.6, 20]}, [F("bogg", "sus"), LOOK("bogg", 22, -4), F("bogg", "neutral", "@ugliest"), LOOK("bogg", 0, 0, "@seen-0.05"), F("bogg", "blank", "@seen-0.05")],
     props=[MIR([[0, "talk"], ["@you're", "ew"], ["@ugliest-0.05", "shout"]], yaw=-26, talk=[[0, 0.5], ["@you're", "@seen+0.35"]], look=[[0, [-0.8, 0.3]], ["@you're", [-0.8, -0.8]], ["@ugliest", [-0.8, 0.3]]], red=[[0, 0.1], ["@ugliest", 0.5], ["@seen+0.3", 0.5]], pose=[[0, {"rot": [0, 0, 0]}], ["@you're", {"rot": [-8, 0, -6]}], ["@ugliest", {"rot": [-14, 0, -8]}], ["@seen", {"rot": [-6, 4, -8]}]]), KEY],
     shots=[CAM(0, [0, [-0.2, 18.4, 5.0], [-0.2, 0, 5.0], 55], ["@you're+0.2", [-0.2, 16.6, 4.8], [-0.1, 0, 5.0], 54]), CAM("@ugliest-0.08", [0, [-0.2, 7.2, 5.0], [2.2, -1.2, 4.8], 46], [1.0, [0.1, 6.0, 4.9], [2.2, -1.2, 4.8], 46], shake=0.02)], sfx=[["ui_question", 0.1, 0.4], ["ui_error", "@ugliest", 0.6]])
beat("And that's when I realized.", GATE, {"bogg": [0, 0.6, 4]}, [F("bogg", "blank"), LOOK("bogg", 16, 0), F("bogg", "shock", "@realized-0.05"), LOOK("bogg", 0, 0, "@realized-0.05"), F("bogg", "evil", "@realized+0.45")], props=[lamp(0.6, 9, 5.5, 320), prop("hearts", 0, 0.6, 8.0, 0, "idea sparkles", at=["@realized"], n=6, color="#ffd24a", s=0.2, up=1.4)],
     shots=[CAM(0, [0, [0.6, 10.0, 5.6], [0, 0.6, 5.6], 43], ["@realized-0.05", [0.5, 8.8, 5.6], [0, 0.6, 5.7], 42], ["@realized+0.15", [0.2, 6.6, 5.7], [0, 0.6, 5.8], 40], [1.5, [0.1, 6.2, 5.7], [0, 0.6, 5.8], 40])], sfx=[["ui_confirm", "@realized", 0.7]])
beat("The mirror had never seen itself.", GATE, {"v1": [-3.4, -3.8, 14], "v6": [4.9, -4.8, -12]}, [F("v1", "worried"), F("v6", "worried")], props=[MIR([[0, "smug"]], x=0, y=0, yaw=0, look=[[0, [0.7, 0.4]], ["@had", [0.7, 0.4]], ["@never+0.1", [-0.7, 0.4]]], pose=[[0, {"rot": [0, 0, 16]}], [1.7, {"rot": [0, 0, -16]}]]), KEY],
     shots=[CAM(0, [0, [4.6, 11.6, 3.4], [0, 0, 4.9], 50], [1.75, [-3.4, 11.0, 4.6], [0, 0, 4.9], 48], ease="linear")], sfx=[["sparkle", "@mirror", 0.4], ["ui_question", "@itself", 0.4]])
beat("So I held up my shiny frying pan.", GATE, {"bogg": [0.5, 0.2, -2]}, [F("bogg", "evil"), P("bogg", {"larm.swing": 34, "larm.raise": 6}, 0), P("bogg", {"larm.swing": 84, "larm.raise": 6, "rarm.raise": 26, "rarm.swing": -5, "rarm.twist": 22}, "@up-0.1"), F("bogg", "grin", "@pan")],
     props=[prop("pan", -1.95, 2.75, 7.15, 0, "shiny frying pan", iron=True, sheen=True, gleam=["@shiny", "@pan+0.05"], pose=[[0, {"loc": [0.1, -0.95, -1.75], "rot": [10, 0, 0]}], ["@up-0.1", {}], ["@up+0.16", {"loc": [0, 0.2, 0.4], "rot": [2, -6, 0]}], ["@up+0.3", {"loc": [0, 0, 0], "rot": [4, 0, 0]}], [1.9, {"rot": [6, 5, 0]}]]), lamp(0.6, 10, 7, 420)],
     shots=[CAM(0, [0, [0.0, 15.4, 4.2], [0.0, 0.2, 5.2], 47], ["@shiny", [-0.3, 14.4, 4.4], [-0.3, 0.4, 5.9], 47], [1.8, [-0.8, 12.0, 5.2], [-0.8, 0.8, 6.3], 46])], sfx=[["whoosh", "@up-0.08", 0.8], ["sparkle", "@shiny", 0.8], ["metal", "@pan+0.05", 0.6]])
HOPS = [[0, {"loc": [0, 0, 0], "rot": [0, 0, 0]}], [0.10, {}], ["@hopped+0.25", {"loc": [-2.2, 1.2, -0.92], "rot": [0, 0, -14]}], ["@for", {"loc": [-3.6, 2.3, -0.92], "rot": [0, 0, -26]}], ["@closer", {"loc": [-5.0, 3.2, 0.30], "rot": [0, 0, -40]}], ["@look", {}], ["@look+0.3", {"rot": [-13, 0, -40]}]]
beat("It hopped down for a closer look.", GATE, {"bogg": [-7.7, 2.6, 58]}, [F("bogg", "evil"), P("bogg", {"larm.swing": 44, "larm.raise": 4, "rarm.raise": 12}, 0)],
     props=[MIR([[0, "smug"], ["@for", "squint"]], pose=HOPS, hop=[[0.10, "@hopped+0.25", 1], ["@hopped+0.27", "@for", 1], ["@for+0.02", "@closer", 1]], look=[[0, [-0.8, 0]], ["@closer", [-0.7, 0]]]), prop("boing", PX, PY, 0, 0, "launch pad", load=[[0, 0], ["@closer-0.02", 0], ["@closer+0.05", 0.4], ["@closer+0.25", 0.1]]),
            prop("pan", -7.5, 5.4, 5.95, -126, "shiny frying pan", iron=True, gleam=["@down"], pose=[[0, {"rot": [0, 0, 0]}]]), KEY],
     shots=[CAM(0, [0, [-1.4, 20.6, 5.4], [-0.9, 0, 4.8], 57], ["@for", [-2.6, 20.0, 5.2], [-3.0, 0, 4.8], 57], [1.9, [-4.2, 19.8, 5.0], [-4.9, 1, 4.8], 56])], sfx=[["metal", 0.12, 0.5], ["metal", "@hopped+0.25", 0.7], ["metal", "@for", 0.7], ["boing", "@closer", 0.5]])
# the reflection: camera beside the mirror, looking into the pan
beat("\"Ew! Who is that? Ugly!\"", GATE, {}, props=[MIR([[0, "ew"], ["@who-0.05", "shock"], ["@ugly-0.06", "shout"]], x=PX, y=PY, yaw=0, stand=False, talk=[["@ugly", "@ugly+0.4"]], pose=[[0, {"loc": [0, 0, 1.2], "rot": [-6, 0, 0]}], ["@who-0.05", {}], ["@who+0.05", {"rot": [8, 0, 0]}], ["@ugly-0.1", {"rot": [4, 0, 0]}], ["@ugly", {"rot": [-12, 0, 0]}]],
                                                          red=[[0, 0], ["@ugly-0.08", 0], ["@ugly", 0.95]], look=[[0, [0, 0]], ["@is", [0.3, 0.2]], ["@that", [-0.3, -0.2]], ["@ugly", [0, 0]]]), PAD(), prop("pan", PX, PY + 5.2, 5.4, 184, "frying pan", iron=True, R=2.0, warp=0.022, hide="@who-0.05"), lamp(-2.4, 5.2, 9.5, 260), lamp(0.5, 12, 8, 520)],
     shots=[CAM(0, [0, [PX + 0.9, PY + 1.5, 5.9], [PX, PY + 5.2, 5.4], 60], [0.5, [PX + 0.9, PY + 1.8, 5.8], [PX, PY + 5.2, 5.4], 58]), CAM("@who-0.05", [0, [PX - 0.6, 11.4, 5.0], [PX, PY, 5.9], 46], [0.6, [PX - 0.4, 10.2, 5.0], [PX, PY, 5.9], 45]),
            CAM("@ugly-0.06", [0, [PX + 0.5, 9.4, 4.2], [PX, PY, 5.7], 46], [0.8, [PX + 0.4, 8.2, 4.0], [PX, PY, 5.7], 46], shake=0.035)], sfx=[["ui_glitch", 0.0, 0.5], ["ui_question", "@that", 0.5], ["ui_error", "@ugly", 1.0]])
MF = lambda t0, n, v, g, sp: [["%s%+.2f" % (t0, 0.05 + 0.07 * i), {"loc": [v[0] * 0.07 * i, v[1] * 0.07 * i, 1.5 + v[2] * 0.07 * i - g / 2 * (0.07 * i) ** 2], "rot": [sp[0] * 0.07 * i, sp[1] * 0.07 * i, 0]}] for i in range(n)]
beat("Boing.", GATE, {"bogg": [-7.6, 0.4, 40], "v2": [5.0, -4.0, -14], "v3": [1.4, -7.0, -4]}, [F("bogg", "evil"), LOOK("bogg", 0, 0), F("bogg", "joy", 0.3), P("bogg", "both_arms_up", 0.4, "joy"), F("v2", "shock"), F("v3", "shock"), P("v2", "both_arms_up", 0.45, "joy"), P("v3", "both_arms_up", 0.5, "joy")],
     props=[prop("mirror", PX, PY, 0, 0, "magic mirror launched", still=True, face=[[0, "shock"]], pose=[[0, dict(loc=[0, 0, 1.2], rot=[0, 0, 0], lin=True)], [0.06, {}], [0.20, {"loc": [0, 0, 0.55]}]] + [[0.24 + 0.07 * i, {"loc": [0.0, -0.21 * i, 1.4 + 38 * 0.07 * i - 14 * (0.07 * i) ** 2], "rot": [22 * i, 6 * i, 0]}] for i in range(16)]),
            prop("boing", PX, PY, 0, 0, "launch pad", load=[[0, 0.1], [0.06, 0.1], [0.20, 1.0], [0.23, 0]], fire=[0.22]), prop("puffs", PX, PY, 0.6, 0, "dust", at=[0.24], n=18, r=4.2, up=2.2, size=0.9, color="#efe2cc"), prop("confetti", PX, PY, 2, 0, "confetti", at=[0.26], n=50, r=7, up=14), KEY],
     shots=[CAM(0, *TILT([-1.6, 20.0, 2.6], [-1.6, 0, 6.0], [-1.6, 19.6, 2.4], [-2.0, -2, 17.0], 58, 0.30), shake=0.035)], sfx=[["boing", 0.22, 1.0], ["boing", 0.26, 0.7], ["whoosh", 0.3, 1.0]])
beat("It flew over the whole town,", GATE, props=[prop("mirror", 0, 0, 0, 0, "looking glass", still=True, face=[[0, "shock"]], pose=[[0, dict(loc=[24, -34, 39], rot=[-14, -40, 0], lin=True)]] + [[0.1 * i, {"loc": [24 - 4.3 * i, -34, 39 + 1.1 * i - 0.10 * i * i], "rot": [-14 + 10 * math.sin(i), -40 - 31 * i, 0]}] for i in range(1, 14)]), lamp(0, -12, 54, 1500, "#fff0d0", 3)],
     shots=[CAM(0, [0, [17.0, -14, 50.5], [17.5, -44, 37.5], 58], [0.55, [-3.0, -14, 51.5], [-2.0, -44, 38.5], 58], [1.1, [-20.0, -14, 50.5], [-19.0, -44, 37.5], 58], ease="linear")], sfx=[["whoosh", 0.0, 1.0], ["whoosh", 0.5, 0.8], ["bird", 0.3, 0.6]])
ML = "@face+0.02"
beat("and landed face first in the mud.", BOG, place={"bogg": [2.9, -4.4, -10]}, do=[F("bogg", "shock"), LOOK("bogg", -10, -20), LOOK("bogg", -14, 16, "@face+0.1"), F("bogg", "smug", "@mud"), P("bogg", "arms_crossed", "@mud", "smug")],
     props=[prop("mudpool", -1.0, 3.0, 0.10, 0, "mud", rx=3.5, ry=2.8, bubbles=6),
            prop("mirror", -1.0, 0.4, 0, 0, "magic mirror", still=True, face=[[0, "shock"]], pose=[[0, dict(loc=[3.6, -10, 25], rot=[10, -150, 0], lin=True)], ["@landed", {"loc": [2.4, -6.5, 17], "rot": [-10, -70, 0]}], ["@face-0.10", {"loc": [0.4, -1.4, 5.4], "rot": [-52, -8, 0]}], [ML, {"loc": [0, 0, 0.55], "rot": [-88, 0, 0]}], ["@face+0.10", {"loc": [0, 0, 0.85], "rot": [-84, 0, 0]}], ["@face+0.2", {"loc": [0, 0, 0.50], "rot": [-88, 0, 0]}], ["@mud+0.3", {"loc": [0, 0, 0.45], "rot": [-88, 0, 0]}], ["@mud+0.55", {"rot": [-85, 0, 4]}], ["@mud+0.75", {"rot": [-88, 0, -3]}], ["@mud+1.0", {"rot": [-86, 0, 3]}], ["@mud+1.2", {"rot": [-88, 0, 0]}]]),
            prop("splat", -1.0, 3.8, 0.2, 0, "mud splash", at=[ML], n=130, r=0.26, up=17, spread=10), prop("frog", -4.2, -1.8, 0.0, 16, "pickles", mouth=[[0, "open"], ["@mud", "smile"]], hop=[["@mud+0.35", "@mud+1.35", 3]], look=[[0, [0.6, 0.9]], ["@face+0.1", [0.8, -0.6]]]), SKEY],
     shots=[CAM(0, [0, [-0.4, 18.0, 5.4], [0.6, -4, 9.4], 55], ["@face", [-0.4, 17.4, 6.4], [-0.2, 0, 4.4], 53], [2.6, [-0.4, 15.6, 8.2], [-0.3, 0.6, 3.0], 52], shake=0.025)],
     sfx=[["whoosh", 0.0, 1.0], ["splash", ML, 1.0], ["squelch", ML, 1.0], ["thud", ML, 1.0], ["ui_pop", "@mud+0.55", 0.4], ["ui_pop", "@mud+0.95", 0.4]])

# ------------------------------------------------------------------ happy ending
beat("Now nobody gets launched anymore.", GATE, {"v1": [4.1, -0.6, -10], "v6": [-4.6, -0.2, 14], "nosey": [1.4, -2.6, -4], "frizz": [-2.0, -5.2, 4]}, [F("v1", "joy"), F("v6", "joy"), F("nosey", "happy"), F("frizz", "joy"), V("v1", "wave", "@nobody", side="r"), V("v6", "wave", "@gets", side="l"), P("nosey", "both_arms_up", "@launched", "joy"), P("frizz", "both_arms_up", "@launched+0.1", "joy")], look=DAY,
     props=[prop("boing", -0.4, 2.4, 0, 0, "launch pad"), prop("rope_post", -0.4, 2.2, 0.9, 0, "closed sign", lines=["CLOSED"], w=3.4, h=1.1, size=0.66, post=2.2), prop("confetti", 0, 0, 2, 0, "confetti", at=["@launched"], n=50, r=7, up=12), KEY],
     shots=[CAM(0, [0, [0.2, 18.4, 4.4], [-0.3, 0, 4.4], 54], [1.6, [-0.4, 16.4, 4.2], [-0.4, 0, 4.1], 54])], sfx=[["wood_knock", 0.05, 0.6], ["ui_confirm", "@launched", 0.5]])
FEST = [prop("garland", 0, 0, 0, 0, "bunting", a=[-14, -4, 11], b=[1.0, -18, 12.6], sag=1.8, n=16), prop("garland", 0, 0, 0, 0, "lights", a=[14, -4, 11], b=[6.5, -18, 12.6], sag=1.6, n=12, lights=True), prop("garland", 0, 0, 0, 0, "lights", a=[-13, 2, 9.6], b=[13, 1, 9.8], sag=2.4, n=18, lights=True)]
beat("But everybody still comes to the swamp.", BOG, look=OPEN, place={"v1": [-6.4, -4.4, -60], "v2": [-10.4, 0.6, -60], "groom": [-13.2, -5.0, -60], "bride": [-16.4, -1.2, -60], "v3": [-20.4, -5.0, -60], "bogg": [4.0, -4.8, -10]},
     do=[F(w, "joy") for w in ("v1", "v2", "groom", "bride", "v3")] + [V(w, "walk", 0.0, to=[x, y]) for w, x, y in (("v1", 1.0, 0.6), ("v2", -2.1, 3.0), ("groom", -4.9, -0.8), ("bride", -8.4, 2.6), ("v3", -12.2, -0.8))] + [V(w, "turn", "@the", yaw=0) for w in ("v1", "v2", "groom")] + [P("v1", "both_arms_up", "@swamp", "joy")] + [F("bogg", "sus"), P("bogg", "arms_crossed", 0, "sus"), LOOK("bogg", -20, 0)],
     props=FEST + [prop("crowd", 0, 0, 0, 0, "everybody", spots=WADE[:22], seed=6, bob=0.4), SKEY],
     shots=[CAM(0, [0, [-2.6, 17.2, 5.2], [-1.0, -4, 5.4], 55], [2.0, [-0.6, 16.0, 5.0], [0.4, -4, 5.2], 55])], sfx=[["step_grass", 0.1, 0.5], ["step_grass", 0.35, 0.5], ["step_grass", 0.6, 0.5], ["step_grass", 0.85, 0.5], ["ui_confirm", "@swamp", 0.4]])
beat("On purpose.", BOG, {"bogg": [0.6, 1.4, -2]}, [F("bogg", "sus"), F("bogg", "blank", "@purpose+0.3")], props=FEST + [prop("crowd", 0, 0, 0, 0, "everybody", spots=[s for s in BANK if s[1] < -2.4][:14] + WADE[:16], seed=8, bob=0.6, speed=7), lamp(0.5, 10, 6.5, 460, "#fff2d8")],
     shots=[CAM(0, [0, [0.4, 8.8, 5.6], [0.6, 1.4, 5.5], 42], [1.2, [0.4, 7.8, 5.6], [0.6, 1.4, 5.6], 41])], sfx=[["ui_drop", "@purpose", 0.5]])
CB = "@cannonballs+0.18"
beat("The king does cannonballs.", BOG, look=OPEN, props=[prop("flyer", 1.6, -7.0, 0.1, 118, "king cannonballs", who="king", at=0.10, z0=1.1, hide="@cannonballs+0.55", v=[0, 9.6, 15.5], g=42, spin=[-330, 0, 0], start=[0, 0, -78], calm=True, arms=dict(ra=[70, 0, -10], la=[70, 0, 10], rl=[100, 0, 0], ll=[100, 0, 0]), faces=[[0, "joy"]], floor=-0.9),
            prop("splat", -5.4, -11.4, -0.6, 0, "splash", at=["@cannonballs+0.44"], n=150, r=0.30, up=22, spread=9, color="#7f9a3c", g=38), toon("king", -5.4, -11.0, -3.0, 4, "king", show="@cannonballs+0.62", faces=[[0, "joy"]], pose=[[0, {"loc": [0, 0, -2.6], "ra": [165, 0, 24], "la": [165, 0, -24]}], ["@cannonballs+0.62", {}], ["@cannonballs+0.84", {"loc": [0, 0, 0.5]}], ["@cannonballs+1.0", {"loc": [0, 0, 0]}]]),
            prop("crowd", 0, 0, 0, 0, "everybody", spots=[[7.6, -6.4, 14], [10.2, -6.0, 20]], seed=9, bob=0.5, speed=7)] + FEST[:2] + [lamp(-2, 6, 7, 620, "#fff2d8")],
     shots=[CAM(0, [0, [0.0, 7.6, 5.0], [0.4, -9, 5.0], 56], ["@cannonballs", [-1.4, 7.4, 5.4], [-2.6, -10, 4.8], 56], [1.7, [-2.6, 5.4, 5.6], [-4.6, -11, 2.6], 53], shake=0.015)], sfx=[["boing", 0.10, 0.6], ["whoosh", 0.15, 0.7], ["splash", "@cannonballs+0.44", 1.0], ["splash", "@cannonballs+0.64", 0.4]])
beat("The baker makes mud pies.", BOG, place={"fbaker": [0.4, -0.8, -2]}, do=[F("fbaker", "happy"), P("fbaker", {"arms.swing": [66, 50], "arms.twist": [20, 20]}, 0), P("fbaker", {"arms.swing": [50, 66], "arms.twist": [20, 20]}, 0.22), P("fbaker", {"arms.swing": [66, 50], "arms.twist": [20, 20]}, 0.44), P("fbaker", {"arms.swing": [128, 128], "arms.raise": [-10, -10]}, "@mud-0.05", "joy")],
     props=[prop("ptable", 0.4, 1.9, 0, 0, "table"), prop("mudpie", 0.4, 2.2, 2.42, 0, "mud pies", n=3, dx=2.05), prop("frog", -3.6, 2.6, 0.0, 16, "pickles", hop=[["@pies", "@pies+0.5", 1]], mouth=[[0, "smile"], ["@pies", "open"]]), prop("puffs", 0.4, 2.2, 3.2, 0, "steam", at=["@mud"], n=7, r=2.6, up=1.6, size=0.2, color="#ffffff")] + FEST[:2] + [SKEY],
     shots=[CAM(0, [0, [0.2, 13.0, 5.8], [0.2, 0, 4.2], 47], [1.5, [0.0, 11.2, 5.8], [0.1, 0.4, 4.0], 46])], sfx=[["squelch", 0.05, 0.6], ["squelch", 0.35, 0.6], ["plate", "@pies", 0.7]])
STUMP = prop("ptable", -1.5, 0.6, 0, 0, "bench", w=3.0, d=2.2, h=2.0)
beat("And Pickles finally got his kiss.", BOG, {"mimi": [1.5, 0.7, -52]}, [F("mimi", "love"), P("mimi", {"arms.swing": [28, 28], "torso.pitch": 0}, 0), V("mimi", "walk", "@finally-0.1", to=[0.75, 0.68]), V("mimi", "turn", "@finally+0.25", yaw=54), P("mimi", {"torso.pitch": 24, "head.nod": -10, "arms.swing": [40, 40]}, "@his"), F("mimi", "blushing", "@kiss-0.1")],
     props=[STUMP, prop("frog", -1.6, 0.6, 2.12, 34, "pickles frog", scale=None, mouth=[[0, "smile"]], kiss="@kiss+0.05", look=[[0, [0.9, 0.5]], ["@kiss+0.1", [0, 0.9]]], head=[[0, [-6, 0, 10]], ["@kiss", [-8, -10, 14]], ["@kiss+0.2", [0, 10, 0]]], arms=[[0, [10, 10]], ["@kiss", [10, 10]], ["@kiss+0.25", [130, 130]]]),
            prop("hearts", -1.0, 1.2, 3.6, 0, "kiss hearts", at=["@kiss", "@kiss+0.4"], n=8, up=3.4), prop("puffs", -1.6, 1.3, 3.4, 0, "magic", at=["@kiss+0.34"], n=14, r=2.4, up=1.5, size=0.5, color="#ffc8e4")] + FEST[1:] + [SKEY],
     shots=[CAM(0, [0, [-0.4, 11.6, 4.8], [-0.2, 0.6, 4.0], 45], ["@his", [-0.5, 9.4, 4.7], [-0.4, 0.6, 4.0], 43], [2.4, [-0.6, 8.2, 4.4], [-0.8, 0.6, 3.8], 42])], sfx=[["ui_pop", "@kiss+0.02", 0.8], ["sparkle", "@kiss+0.1", 0.9], ["sparkle", "@kiss+0.4", 0.6]])
beat("Still a frog.", BOG, props=[STUMP, prop("frog", -1.6, 0.6, 2.12, 4, "pickles frog", kiss=0, mouth=[[0, "smile"], ["@frog-0.05", "frown"]], look=[[0, [0, 0]], [0.35, [0.6, -0.9]], ["@frog", [0, 0]]], head=[[0, [0, 0, 0]], [0.12, [14, 0, 14]], [0.32, [14, 0, -14]], ["@frog", [0, 0, 0]], ["@frog+0.3", [0, 10, 0]]]), prop("puffs", -1.6, 0.4, 3.0, 0, "magic", at=[-0.35], n=12, r=2.4, up=1.5, size=0.45, color="#ffc8e4")] + FEST[1:] + [lamp(-1, 8, 6, 380, "#fff2d8")],
     shots=[CAM(0, [0, [-1.5, 6.6, 3.7], [-1.6, 0.6, 3.6], 41], [1.2, [-1.6, 5.8, 3.6], [-1.6, 0.6, 3.6], 40])], sfx=[["ui_drop", "@frog", 0.6]])
SPA = prop("mirror", 2.1, -0.8, 0.0, -20, "magic mirror", stand=False, mud=16, flowers=True, face=[[0, "happy"], ["@says", "sing"], ["@beautiful-0.05", "love"]], talk=[["@says", "@beautiful+0.4"]], look=[[0, [-0.8, -0.1]]], pose=[[0, {"rot": [-4, 0, -6]}], [0.8, {"rot": [2, 3, -6]}], [1.6, {"rot": [-4, -3, -6]}], [2.4, {"rot": [2, 3, -6]}], [3.2, {"rot": [-4, 0, -6]}]])
beat("Even the mirror works here now. It says everybody looks beautiful.", BOG, props=[SPA, prop("bather", -2.2, 1.2, 0, 14, "everybody", who="nosey", color="#8a6ad0", faces=[[0, "blushing"], ["@beautiful", "love"]], pose=[[0, {"ra": [20, 0, 14], "la": [20, 0, -14], "head": [0, 8, 22]}], ["@looks", {"head": [0, -8, 22]}], ["@beautiful", {"ra": [74, 0, -16], "la": [74, 0, 16], "head": [0, 0, 0]}]]),
            prop("rope_post", -6.6, -3.0, 0, 8, "beauty spa sign", lines=["BEAUTY", "SPA"], w=3.8, h=2.0, size=0.72, post=4.4, color="#8a2a6a"), prop("mudpool", 1.6, 3.4, 0.10, 0, "mud", rx=2.2, ry=1.3), prop("hearts", -2.0, 1.6, 6.0, 0, "hearts", at=["@beautiful"], n=7, up=2.6)] + FEST[:2] + [prop("crowd", 0, 0, 0, 0, "everybody", spots=WADE[:18], seed=6, bob=0.4), SKEY],
     shots=[CAM(0, [0, [0.2, 15.6, 4.6], [-0.2, 0, 4.4], 52], ["@now", [0.2, 13.6, 4.4], [0.0, 0, 4.3], 51]), CAM("@it-0.05", [0, [-0.8, 8.4, 4.0], [1.9, -0.8, 4.0], 46], ["@looks", [-0.6, 7.4, 4.0], [1.9, -0.8, 4.0], 46]), CAM("@looks+0.1", [0, [-1.2, 8.8, 4.9], [-2.2, 1.2, 4.7], 42], [1.1, [-1.6, 7.6, 4.9], [-2.2, 1.2, 4.7], 41])],
     sfx=[["sparkle", "@works", 0.4], ["sparkle", "@beautiful", 0.8], ["ui_confirm", "@says", 0.4]])
beat("It's the happiest place in the whole kingdom.", BOG, props=FEST + [prop("crowd", 0, 0, 0, 0, "everybody", spots=[s for s in LOTS if math.hypot(s[0] - 0.5, s[1] - 0.6) > 3.0 and not (abs(s[0] - 0.4) < 2.6 and s[1] > -0.5) and s[1] < 5.5], seed=4, bob=0.9, speed=8.0, faces=["joy", "love", "grin", "happy"]), prop("confetti", 0.5, 0, 3, 0, "confetti", at=[0.1, 0.9], n=70, r=12, up=14), prop("mirror", 0.5, 0.6, 0, 0, "magic mirror", flowers=True, face=[[0, "sing"]], talk=[[0, 9]], hop=[[0, 2.4, 5]]), lamp(0, 16, 14, 1500, "#fff2d8", 2.5)],
     shots=[CAM(0, [0, [-0.2, 16.8, 6.6], [0.6, -4, 4.8], 54], [2.4, [-0.8, 21.0, 14.0], [1.6, -11, 5.4], 56], ease="linear")], sfx=[["ui_confirm", 0.1, 0.5], ["splash", "@place", 0.4], ["sparkle", "@kingdom", 0.6]])
beat("I still want my swamp back.", BOG, props=[prop("tub", 0, 0, 0, 0, "bathtub", slosh=[[0, 0.4]], long=1.22, **TUB), toon("bogg", 0.35, -0.35, -0.85, 0, "bogg", nolegs=True, faces=[[0, "sus"], ["@back+0.62", "happy"]], pose=[[0, {"ra": [18, 0, 8], "la": [18, 0, -8], "head": [0, 0, 0]}], ["@back+0.35", {}], ["@back+0.60", {"head": [4, 0, -20]}]]),
            toon("king", 2.85, 0.25, -0.55, -14, "king", nolegs=True, faces=[[0, "joy"]], pose=[[0, {"ra": [160, 0, 20], "la": [30, 0, -10], "torso": [0, 5, 0]}], [0.4, {"torso": [0, -5, 0]}], [0.8, {"torso": [0, 5, 0]}], [1.2, {"torso": [0, -5, 0]}], [1.6, {"torso": [0, 5, 0]}], [2.0, {"torso": [0, -5, 0]}], [2.4, {"torso": [0, 5, 0]}], [2.8, {"torso": [0, -5, 0]}]]),
            toon("nosey", -2.9, 0.35, -0.45, 14, "nosey", nolegs=True, faces=[[0, "joy"]], pose=[[0, {"ra": [30, 0, 10], "la": [160, 0, -20], "torso": [0, -5, 0]}], [0.4, {"torso": [0, 5, 0]}], [0.8, {"torso": [0, -5, 0]}], [1.2, {"torso": [0, 5, 0]}], [1.6, {"torso": [0, -5, 0]}], [2.0, {"torso": [0, 5, 0]}], [2.4, {"torso": [0, -5, 0]}], [2.8, {"torso": [0, 5, 0]}]]),
            prop("frog", -1.35, 1.15, 2.66, 4, "pickles", kiss=0, pose=[[0, {"loc": [0, 0, 0]}], ["@back+0.30", {}], ["@back+0.55", {"loc": [0.1, -0.1, 0.1], "rot": [0, -6, 0]}]], head=[[0, [0, 0, 0]], ["@back+0.3", [0, 0, 0]], ["@back+0.6", [-10, 10, 24]]], mouth=[[0, "smile"]]),
            prop("crowd", 0, 0, 0, 0, "everybody", spots=[s for s in BANK if s[1] < -4.0] + WADE[:18], seed=8, bob=0.6, speed=7), prop("hearts", 0, 1.6, 6.8, 0, "heart", at=["@back+0.70"], n=3, up=1.6)] + FEST[:2] + [SKEY],
     shots=[CAM(0, [0, [0.0, 17.0, 6.0], [0.0, 0, 3.9], 53], ["@back", [0.0, 14.0, 5.8], [0.0, 0, 4.3], 51], [2.9, [0.1, 10.6, 5.6], [0.0, 0, 4.7], 47])], sfx=[["ui_drop", "@back+0.05", 0.5], ["squelch", 0.1, 0.4], ["sparkle", "@back+0.70", 0.6]])

cast = {n: n for n in "bogg nosey frizz fbaker king bride groom mimi".split()}
cast.update({"v%d" % i: "fairy_v%d" % i for i in range(1, 7)})
json.dump({"title": "Ugly Goes BOING", "caption_y": 0.74, "caption_y_beats": {}, "caption_hold": 0.45, "belly": False, "cast": cast, "beats": beats}, open(CLIP + "/plan.json", "w"), indent=1)
have = " ".join(b["text"] for b in beats).split()
want = open(CLIP + "/script.txt").read().split()
assert have == want, next((i, a, b) for i, (a, b) in enumerate(zip(have, want)) if a != b)
print(len(beats), "beats, words match the script")
