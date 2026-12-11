import json, re, sys
CLIP = sys.argv[1]
def toks(t): return t.split()
def W(text, word, n=0, off=""):
    ws = [re.sub(r"[^a-z']", "", x.lower()) for x in toks(text)]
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
    b.update(kw)
    beats.append(b)

def F(who, face, at=0): return dict(who=who, do="face", face=face, at=at)
def FLY(who, h, at, dur=0.8): return dict(who=who, do="fly", h=h, at=at, dur=dur)
def P(who, pose, at=0, face=None, keep=False):
    d = dict(who=who, do="pose", pose=pose, at=at)
    if face: d["face"] = face
    if keep: d["keep"] = True
    return d

def HOLD(who, item, at=0, until=None, face=None):
    d = dict(who=who, do="hold", item=item, at=at)
    if until: d["until"] = until
    if face: d["face"] = face
    return d
def PW(who, at, color="#ffffff", face="scream", keep=False, pose=True):
    return dict(who=who, do="power", at=at, color=color, face=face, keep=keep, pose=pose)
def RUN(who, to, at): return dict(who=who, do="run", to=to, at=at)
def WALK(who, to, at): return dict(who=who, do="walk", to=to, at=at)
def SIGN(text, over, show=0, color="#facc15"): return {"text": text, "over": over, "show": show, "color": color}
def SH(on, size="medium", height="chest", az=0, at=0, **kw):
    d = dict(on=on, size=size, height=height, az=az, at=at); d.update(kw); return d
def SINK(who, to, at=0, dur=0.01): return dict(who=who, do="sink", to=to, at=at, dur=dur)
def FLYH(who, h, at=0, dur=0.01): return dict(who=who, do="fly", h=h, at=at, dur=dur)
OR, BL, PU = "#f97316", "#7dd3fc", "#a855f7"
S = "saltcrest"
TABLE = {"prop": "fruit_table", "name": "table", "pos": [0, -4.5, 0], "yaw": 0}
SEA_Z = -1.4
R = 3.2          # bubble radius around a person

def FISH(t0, cx, cy, n=8, spread=6.0, z0=18.0, seed=1, name="fish"):
    import random
    rr = random.Random(seed)
    out = []
    for i in range(n):
        x, y = cx + rr.uniform(-spread, spread), cy + rr.uniform(-spread * 0.6, spread * 0.4)
        yaw = rr.uniform(0, 360)
        if isinstance(t0, str):
            a, b = "%s+%.2f" % (t0, i * 0.09), "%s+%.2f" % (t0, i * 0.09 + 0.75)
        else:
            a, b = t0 + i * 0.09, t0 + i * 0.09 + 0.75
        out.append({"prop": "fish", "name": "%s%d" % (name, i), "pos": [x, y, z0], "yaw": yaw, "scale": 1.4,
                    "path": [[0, x, y, yaw, z0 + 6, -70], [a, x, y, yaw, z0, -70], [b, x, y, yaw, 0.0, -10]]})
    return out

def BUBBLE_ON(name, x, y, t_grow, h_end, t_rise, t_end, z_start=0.0):
    """A bubble that grows around a person standing at (x, y) and then rises with them to height h_end."""
    base0 = z_start + 2.5 - R
    grown = ("%s+0.35" % t_grow) if isinstance(t_grow, str) else t_grow + 0.35
    return {"prop": "bubble", "name": name, "pos": [x, y, base0], "yaw": 0, "scale": R,
            "path": [[0, x, y + 0.01, 0, base0 + R - 0.2, 0, 0.08], [t_grow, x, y + 0.01, 0, base0 + R - 0.2, 0, 0.08],
                     [grown, x, y, 0, base0, 0, R], [t_rise, x, y, 0, base0, 0, R],
                     [t_end, x, y, 0, h_end + 2.5 - R, 0, R]]}

# 0 HOOK: fish rain down on the dock around the baker's kid
beat("In this town,", S, {"bun": [0, 0, 0]},
     [P("bun", "both_arms_up", 0.05, "joy", True), dict(who="bun", do="hop", at=0.5)],
     props=FISH(0.0, 0, 0, n=10, spread=5.0, seed=3), life=[0, 0], sfx=[["whoosh", 0, 0.6]],
     signs=[SIGN("SALTCREST", "bun", 0, BL)],
     shots=[SH("bun", "medium", "chest", az=0, at=0)])
# 1 the rule: eat one bite of a Sea Fruit
t = "on your twelfth birthday, you eat one bite of a Sea Fruit."
beat(t, S, {"nico": [0, -1.5, 0], "mia": [-5, 1.5, 25], "theo": [5, 1.5, -25]},
     [dict(who="nico", do="eat", item="sea_fruit", at="eat", until="sea"), HOLD("nico", "sea_fruit", 0, "eat", "happy"),
      PW("nico", "fruit", PU, "shock"), F("mia", "joy"), F("theo", "joy")],
     props=[TABLE], life=[0, 0], signs=[SIGN("SEA FRUIT", "nico", "w9", PU)],
     shots=[SH(["nico", "prop:table"], "medium", az=0, at=0), SH("nico", "close", az=10, at="w5"),
            SH("nico", "medium", "ground", az=-10, at="w9")])
# 2 superpower
t = "You get a superpower."
beat(t, S, {"nico": [0, 0, 0]}, [HOLD("nico", "fireball", "superpower", face="joy"), PW("nico", "superpower", OR, "joy", pose=False)],
     life=[0, 0], shots=[SH("nico", "medium", az=-10, at=0), SH("nico", "close", az=10, at="w3")])
# 3 never swim again: at the dock edge, the sea right behind
t = "But you can never swim again."
beat(t, S, {"theo": [0, -11.8, 0]}, [F("theo", "worried"), P("theo", "hands_on_head", "never", "shock", True)],
     life=[0, 0], signs=[SIGN("NO SWIMMING!", "theo", "w3", "#ef4444")],
     shots=[SH("theo", "medium", "high", az=0, at=0)])
# 4 Nico: fire fists
t = "My cousin Nico got fire fists."
beat(t, S, {"nico": [0, 0, 0]}, [HOLD("nico", "fireball", 0, face="smug"), PW("nico", "fire", OR, "furious", pose=False),
     P("nico", "flex_l", "fists", "furious", True)],
     life=[0, 0], signs=[SIGN("NICO", "nico", 0, OR)], sfx=[["whoosh", "w4", 0.6]],
     shots=[SH("nico", "medium", az=0, at=0), SH("nico", "close", "ground", az=-10, at="w4")])
# 5 the baker's kid: rain fish
t = "The baker's kid made it rain fish."
beat(t, S, {"bun": [0, 0, 0]}, [P("bun", "both_arms_up", "made", "joy", True)],
     props=FISH("w4", 0, 0, n=12, spread=6.0, seed=7), life=[0, 0], sfx=[["whoosh", "w4", 0.6]],
     shots=[SH("bun", "medium", az=10, at=0), SH("bun", "wide", "chest", az=-10, at="w4")])
# 6 my turn
t = "Then it was my turn."
beat(t, S, {"kaito": [-7, -1.5, -90]}, [WALK("kaito", [0, -1.5], 0), dict(who="kaito", do="turn", yaw=0, at="my")],
     props=[TABLE], life=[0, 0], shots=[SH("kaito", "medium", az=35, follow=True, world_az=False, at=0)])
# 7 I'm Kai
t = "I'm Kai."
beat(t, S, {"kaito": [0, -1.5, 0]}, [dict(who="kaito", do="wave", at=0), F("kaito", "happy")],
     props=[TABLE], signs=[SIGN("KAI", "kaito", 0, "#2dd4bf")], life=[0, 0], shots=[SH("kaito", "medium", at=0)])
# 8 bite, blew a bubble
t = "I took a bite, and blew a bubble."
beat(t, S, {"kaito": [0, -1.5, 0]},
     [dict(who="kaito", do="eat", item="sea_fruit", at="took", until="blew"), PW("kaito", "blew", BL, "shock", pose=False)],
     props=[TABLE, {"prop": "bubble", "name": "tiny", "pos": [0.3, -0.4, 4.0], "yaw": 0, "scale": 0.3,
                    "path": [[0, 0.3, -0.6, 0, -20, 0, 0.3], ["w5", 0.3, -0.6, 0, 4.2, 0, 0.05], ["w6", 0.3, -0.4, 0, 4.4, 0, 0.4],
                             ["w7", 0.5, 0.2, 0, 5.4, 0, 0.45]]}],
     life=[0, 0], sfx=[["ui_pop", "w7", 0.6]],
     shots=[SH("kaito", "medium", az=0, at=0), SH("kaito", "close", az=10, at="w5")])
# 9 one tiny bubble
t = "One tiny bubble."
beat(t, S, {"kaito": [0, -1.5, 0]}, [P("kaito", "shrug", 0, "worried", True)],
     props=[{"prop": "bubble", "name": "tiny", "pos": [0.5, -0.2, 5.4], "yaw": 0, "scale": 0.5,
             "path": [[0, 0.5, -0.2, 0, 5.4, 0, 0.5], [1.4, 0.8, 0.4, 0, 6.2, 0, 0.5]]}],
     signs=[SIGN("TINY", "kaito", "w1", BL)], life=[0, 0], shots=[SH("kaito", "close", az=-10, at=0)])
# 10 That was it.
t = "That was it."
beat(t, S, {"kaito": [0, -1.5, 0]}, [P("kaito", "facepalm", 0, "sad", True)],
     life=[0, 0], sfx=[["ui_pop", 0.1, 0.4]], shots=[SH("kaito", "medium", az=10, at=0)])
# 11 Everyone laughed
t = "Everyone laughed."
beat(t, S, {"mia": [-7.5, 1, 15], "lily": [-2.6, 0, 5], "milo": [2.6, 0, -5], "tess": [7.5, 1, -15]},
     [F(w, "joy") for w in ("mia", "lily", "milo", "tess")] +
     [dict(who="lily", do="point", xy=[0, 8], at=0.1), P("milo", "both_arms_up", 0.1, "joy"), P("mia", "hips", 0.1, "joy")],
     life=[0, 0], shots=[SH(["lily", "milo"], "medium", at=0)])
# 12 Bubble Boy for a whole year
t = "For a whole year, they called me Bubble Boy."
beat(t, S, {"nico": [-2.4, 0, 20], "bun": [2.4, 0, -20]},
     [F("nico", "smug"), F("bun", "joy"), dict(who="nico", do="point", xy=[0, 8], at="called"), P("bun", "both_arms_up", "bubble", "joy")],
     signs=[SIGN("BUBBLE BOY", "nico", "w7", BL)], life=[0, 0],
     shots=[SH(["nico", "bun"], "medium", at=0), SH("nico", "close", az=10, at="w5")])
# 13 a black ship sails into the harbor
t = "Then one morning, a black ship sailed into the harbor."
beat(t, S, {"mia": [-2.4, -3, 20], "lily": [2.4, -3, -20]},
     [F("mia", "terror"), F("lily", "shock"), dict(who="mia", do="point", xy=[-10, -40], at="sailed"),
      P("lily", "hands_on_face", "sailed", "terror", True)],
     props=[{"prop": "pirate_ship", "name": "ship", "pos": [-80, -48, SEA_Z], "yaw": -90,
             "path": [[0, -80, -48, -90, SEA_Z], ["w9", -6, -40, -90, SEA_Z]]}],
     life=[0, 0], sfx=[["rise", 0, 0.5]],
     shots=[SH("prop:ship", "wide", "chest", az=0, at=0), SH(["mia", "lily"], "medium", az=0, at="w6")])
# 14 Captain Ironjaw
t = "Captain Ironjaw, the scariest pirate on the sea."
beat(t, S, {"ironjaw": [-7, 0, -90]},
     [WALK("ironjaw", [0, 0], 0), dict(who="ironjaw", do="turn", yaw=0, at="scariest"), P("ironjaw", "hips", "scariest", "evil", True)],
     props=[{"prop": "pirate_ship", "name": "ship", "pos": [-6, -40, SEA_Z], "yaw": -90}],
     signs=[SIGN("CAPTAIN IRONJAW", "ironjaw", "w2", "#ef4444")], life=[0, 0], sfx=[["thud", "w2", 0.6]],
     shots=[SH("ironjaw", "medium", az=35, follow=True, world_az=False, at=0), SH("ironjaw", "medium", "ground", az=0, at="w3")])
# 15 crew stole the gold
t = "His crew stole everyone's gold."
beat(t, S, {"gull": [-2.5, 0, 15], "barnacle": [2.5, 0, -15]},
     [HOLD("gull", "gold_sack", 0, face="evil"), HOLD("barnacle", "gold_sack", 0, face="grin"),
      dict(who="gull", do="hop", at="stole"), dict(who="barnacle", do="hop", at="gold")],
     props=[{"prop": "pirate_ship", "name": "ship", "pos": [-6, -40, SEA_Z], "yaw": -90}],
     signs=[SIGN("GOLD!", "barnacle", "w3")], life=[0, 0], sfx=[["metal", "w3", 0.5]],
     shots=[SH(["gull", "barnacle"], "medium", at=0)])
# 16 Nico threw a fire punch
t = "Nico threw a fire punch."
beat(t, S, {"nico": [0, 0, 0]}, [HOLD("nico", "fireball", 0, face="furious"), P("nico", "point", "threw", "furious", True),
     PW("nico", "punch", OR, "furious", pose=False)],
     life=[0, 0], sfx=[["punch", "w4", 0.8]], shots=[SH("nico", "medium", az=-10, at=0), SH("nico", "close", "ground", az=10, at="w3")])
# 17 Ironjaw throws him off the dock (side view: the sea is on screen-left)
t = "Ironjaw grabbed him and threw him off the dock."
beat(t, S, {"ironjaw": [-1.6, -11.0, -60], "nico": [1.4, -11.6, 60]},
     [P("ironjaw", "hold_forward", "grabbed", "evil", True), F("nico", "terror", "grabbed"),
      dict(who="nico", do="backwards", at="threw", dur=0.45, dist=6.0), SINK("nico", 7.0, "off", 0.5)],
     life=[0, 0], contacts=[["ironjaw", "nico", 0, "w4"]], sfx=[["whoosh", "w4", 0.7], ["bodyfall", "w7", 0.6]],
     shots=[SH(["ironjaw", "nico"], "medium", az=0, at=0), SH("nico", "medium", "high", az=45, at="w5")])
# 18 into the water
t = "Right into the water."
beat(t, S, {"nico": [0, -18, 0]}, [SINK("nico", 4.0, 0), F("nico", "scream"), P("nico", "both_arms_up", 0, "scream", True)],
     life=[0, 0], sfx=[["hit_soft", 0, 0.7]],
     shots=[SH("nico", "medium", "high", az=0, at=0)])
# 19 sink like rocks
t = "And fruit eaters sink like rocks."
beat(t, S, {"nico": [0, -18, 0]}, [SINK("nico", 4.0, 0), F("nico", "terror"), P("nico", "both_arms_up", 0, "terror", True),
     SINK("nico", 7.5, "sink", 0.9)],
     life=[0, 0], signs=[SIGN("SINKING!", "nico", 0, "#ef4444")],
     shots=[SH("nico", "medium", "high", az=-10, at=0)])
# 20 Nobody could jump in
t = "Nobody could jump in."
beat(t, S, {"mia": [-4.6, -11.5, 10], "bun": [0, -11.8, 0], "tess": [4.6, -11.5, -10]},
     [F("mia", "worried"), F("bun", "cry"), F("tess", "worried"), P("bun", "hands_on_face", 0, "cry", True),
      dict(who="mia", do="point", xy=[0, -20], at="jump")],
     not_shown={"jump": "nobody jumps: that is the point of the line"}, life=[0, 0], shots=[SH(["mia", "bun", "tess"], "medium", "high", az=0, at=0)])
# 21 Nobody could swim
t = "Nobody could swim."
beat(t, S, {"theo": [0, -11.8, 0]}, [P("theo", "hands_on_head", 0, "sob", True)],
     life=[0, 0], shots=[SH("theo", "close", "chest", az=10, at=0)])
# 22 So I did the only thing I could
t = "So I did the only thing I could."
beat(t, S, {"kaito": [-6, -10, -90]}, [WALK("kaito", [0, -11.5], 0), dict(who="kaito", do="turn", yaw=0, at="thing"),
     F("kaito", "furious", "only")],
     life=[0, 0], shots=[SH("kaito", "medium", az=35, follow=True, world_az=False, at=0), SH("kaito", "close", az=0, at="w5")])
# 23 the biggest bubble of my life
t = "I blew the biggest bubble of my life."
beat(t, S, {"kaito": [0, -11.5, 0]},
     [PW("kaito", "blew", BL, "furious"), P("kaito", "hold_forward", "biggest", "furious", True)],
     props=[{"prop": "bubble", "name": "big", "pos": [0, -12.5, 3.0], "yaw": 0, "scale": 3.4,
             "path": [[0, 0, -12.6, 0, 3.4, 0, 0.1], ["w2", 0, -12.6, 0, 3.4, 0, 0.1], ["w4", 0, -13.5, 0, 2.0, 0, 3.4],
                      ["w7", 0, -17.0, 0, 1.0, 0, 3.6]]}],
     signs=[SIGN("BIGGEST BUBBLE", "kaito", "w4", BL)], life=[0, 0], sfx=[["rise", "w2", 0.6]],
     shots=[SH("kaito", "medium", az=0, at=0), SH("prop:big", "medium", "high", az=10, at="w4")])
# 24 sank down, wrapped around Nico, floated him back up
t = "It sank down, wrapped around Nico, and floated him back up."
beat(t, S, {"nico": [0, -18, 0]},
     [SINK("nico", 7.5, 0), F("nico", "terror"), SINK("nico", 0.0, "floated", 0.8), FLYH("nico", 2.0, "back", 0.6),
      F("nico", "joy", "up")],
     props=[{"prop": "bubble", "name": "big", "pos": [0, -18, 1.0], "yaw": 0, "scale": R,
             "path": [[0, 0, -18, 0, 1.0, 0, R], ["w3", 0, -18, 0, -8.2, 0, R], [W(t, "floated"), 0, -18, 0, -8.2, 0, R],
                      [W(t, "back"), 0, -18, 0, -0.7, 0, R], [W(t, "up"), 0, -18, 0, 1.3, 0, R]]}],
     life=[0, 0], sfx=[["hit_soft", "w2", 0.5], ["ui_pop", "w7", 0.6]],
     shots=[SH("prop:big", "wide", "high", az=0, at=0), SH("prop:big", "medium", "chest", az=-10, at="w7")])
# 25 another one around Ironjaw
t = "Then I blew another one, right around Ironjaw."
beat(t, S, {"ironjaw": [0, 0, 0]},
     [F("ironjaw", "evil"), F("ironjaw", "shock", "around"), FLYH("ironjaw", 2.5, "ironjaw", 0.5)],
     props=[BUBBLE_ON("b_iron", 0, 0, W(t, "around"), 2.5, W(t, "ironjaw"), W(t, "ironjaw", 0, "+0.5"), 0.0)], life=[0, 0], sfx=[["ui_pop", "w6", 0.6]],
     shots=[SH("ironjaw", "medium", az=0, at=0), SH("ironjaw", "medium", "ground", az=10, at="w6")])
# 26 And another.
t = "And another."
beat(t, S, {"gull": [0, 0, 0]}, [F("gull", "terror"), FLYH("gull", 2.5, 0.35, 0.4)],
     props=[BUBBLE_ON("b_gull", 0, 0, 0.0, 2.5, 0.35, 0.75)], life=[0, 0], sfx=[["ui_pop", 0.05, 0.6]],
     shots=[SH("gull", "medium", az=-10, at=0)])
# 27 And another.
t = "And another."
beat(t, S, {"barnacle": [0, 0, 0]}, [F("barnacle", "scream"), FLYH("barnacle", 2.5, 0.35, 0.4)],
     props=[BUBBLE_ON("b_barn", 0, 0, 0.0, 2.5, 0.35, 0.75)], life=[0, 0], sfx=[["ui_pop", 0.05, 0.6]],
     shots=[SH("barnacle", "medium", az=10, at=0)])
# 28 the whole crew floats away over the sea
t = "The whole pirate crew, floating away over the sea."
crew = {"gull": [-7, -16, 10], "ironjaw": [0, -18, 0], "barnacle": [7, -16, -10]}
props = []
for i, (w, (x, y, yaw)) in enumerate(crew.items()):
    h0, h1 = 5.0 + i, 13.0 + 2 * i
    props.append({"prop": "bubble", "name": "b_" + w, "pos": [x, y, h0 + 2.5 - R], "yaw": 0, "scale": R,
                  "path": [[0, x, y, 0, h0 + 2.5 - R, 0, R], [2.6, x, y - 14, 0, h1 + 2.5 - R, 0, R]]})
beat(t, S, crew,
     [FLYH(w, 5.0 + i, 0) for i, w in enumerate(crew)] + [FLYH(w, 13.0 + 2 * i, 0.05, 2.5) for i, w in enumerate(crew)] +
     [dict(who=w, do="backwards", at=0.05, dur=2.5, dist=14) for w in crew] +
     [F("ironjaw", "cry"), F("gull", "terror"), F("barnacle", "scream"), P("ironjaw", "both_arms_up", 0.1, "cry", True)],
     props=props, life=[0, 0], sfx=[["whoosh", 0, 0.5]],
     shots=[SH(["gull", "ironjaw", "barnacle"], "wide", "chest", az=0, at=0, follow=True)])
# 29 nobody calls me Bubble Boy
t = "Now nobody calls me Bubble Boy."
beat(t, S, {"kaito_cap": [0, 0, 0], "mia": [-6, 2, 20], "lily": [-3.4, -2.5, 10], "milo": [3.4, -2.5, -10], "tess": [6, 2, -20]},
     [F("kaito_cap", "smug")] + [P(w, "both_arms_up", 0.05, "joy") for w in ("mia", "lily", "milo", "tess")],
     life=[0, 0], shots=[SH(["lily", "kaito_cap", "milo"], "wide", at=0), SH("kaito_cap", "medium", az=10, at="w3")])
# 30 Captain Kai
t = "They call me Captain Kai."
beat(t, S, {"kaito_cap": [0, 0, 0], "bun": [-3, 2, 20], "theo": [3, 2, -20]},
     [P("kaito_cap", "hips", 0, "smug", True), P("bun", "both_arms_up", 0.05, "joy"), P("theo", "both_arms_up", 0.05, "joy")],
     signs=[SIGN("CAPTAIN KAI", "kaito_cap", "w3", "#2dd4bf")], life=[0, 0], sfx=[["ding", "w3", 0.5]],
     shots=[SH("kaito_cap", "medium", "ground", az=0, at=0)])
# 31 Nico still can't swim
t = "And Nico still can't swim."
beat(t, S, {"nico": [0, 0, 0]}, [P("nico", "shrug", 0, "sad", True)],
     signs=[SIGN("STILL CAN'T SWIM", "nico", "w3", OR)], life=[0, 0],
     shots=[SH("nico", "medium", az=-10, at=0)])
# 32 Neither can I
t = "Neither can I."
beat(t, S, {"kaito_cap": [0, 0, 0]}, [P("kaito_cap", "shrug", 0, "smug", True)], life=[0, 0],
     shots=[SH("kaito_cap", "close", at=0)])
tm = json.load(open(CLIP + "/timings.json"))["times"]
wi = 0
for k, b in enumerate(beats):
    n = len(b["text"].split()); t0 = tm[wi][0]; wi += n
    t1 = tm[wi][0] if wi < len(tm) else tm[-1][1] + 0.3
    if b.get("shots"):
        for sh in b["shots"]:
            sh.setdefault("world_az", True)
        continue
    dur = t1 - t0
    subs = [w for w in b["place"]]
    ground = [w for w in subs if (b.get("flying") or {}).get(w, 0) < 5] or subs
    nsh = max(1, round(dur / 1.25))
    seq = []
    import math as _m
    def near(a, c):
        pa, pc = b["place"][a], b["place"][c]
        return _m.hypot(pa[0] - pc[0], pa[1] - pc[1]) <= 4.3
    pair = len(ground) > 1 and near(ground[0], ground[1])
    for j in range(nsh):
        if j == 0 and pair:
            seq.append(dict(on=ground[:2], size="medium", az=0))
        else:
            who = ground[(j - (1 if pair else 0)) % len(ground)]
            seq.append(dict(on=who, size=["medium", "close"][j % 2], az=[15, -15, 0][j % 3]))
    flyers = {d["who"] for d in b["do"] if d["do"] in ("fly", "land")} | set(b.get("flying") or {})
    for j, sh in enumerate(seq):
        if isinstance(sh["on"], str) and sh["on"] in flyers:
            sh["follow"] = True
        sh.update(at=round(j * dur / nsh, 2), height="chest", world_az=True)
    b["shots"] = seq
cast = {k: k for k in ["kaito","kaito_cap","nico","bun","ironjaw","gull","barnacle","mia","milo","lily","theo","tess","nora"]}
script = open(CLIP + "/script.txt").read().split()
got = " ".join(b["text"] for b in beats).split()
assert got == script, [(i, a, b) for i, (a, b) in enumerate(zip(got, script)) if a != b][:3]
json.dump({"fps": 30, "extras": ["mia","milo","lily","theo","tess","nora"], "cast": cast, "beats": beats}, open(CLIP + "/plan.json", "w"), indent=1)
print(len(beats), "beats")
