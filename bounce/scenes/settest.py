"""Set check: SET=<name> python bounce/run.py bounce/scenes/settest.py --fps 24 ... -> 6 stills (one per frame)."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C, crowd  # noqa

def build():
    name = os.environ.get("SET", "school_hall")
    S = anim.Scene("settest_" + name, duration=6 / 24, set_name=name)
    if os.environ.get("LOOK"):                 # LOOK=dusk|night|day: test a set under another look
        S.look = os.environ["LOOK"]
    leo = S.actor("leo", avatar=os.environ.get("HERO", "red"), x=0.0, y=0.0, yaw=0)
    mia = S.actor("mia", avatar="mia", x=2.5, y=0.5, yaw=-30)
    for spec in filter(None, os.environ.get("PROPS", "").split(";")):   # PROPS="clock_tower,0,-30,0,1;..."
        nm, x, y, z, sc = spec.split(",")
        S.props.append(dict(kind="lib", prop=nm, name=nm, pos=(float(x), float(y), float(z)), yaw=0.0,
                            scale=float(sc)))
    crowd.walkers(S, 0.0, 1.0, n=5, seed=3)
    crowd.groups(S, 0.0, 1.0, n=3, seed=4)
    angles = (("wide", "chest", 0), ("medium", "chest", 30), ("medium", "chest", 180),
              ("wide", "high", 60), ("close", "chest", -40), ("wide", "ground", 120))
    if os.environ.get("ANGLES"):               # ANGLES="wide,high,0;medium,chest,90" to test other angles
        angles = [(a.split(",")[0], a.split(",")[1], float(a.split(",")[2])) for a in os.environ["ANGLES"].split(";")]
    S.duration = len(angles) / 24
    for i, (size, h, az) in enumerate(angles):
        subj = [leo, mia]
        if os.environ.get("FRAME"):            # FRAME="x,y,z,sx,sy,sz": frame an invisible box (aerials)
            v = [float(q) for q in os.environ["FRAME"].split(",")]
            subj = dict(pos=tuple(v[:3]), size=tuple(v[3:6]), yaw=0)
        C.shot(S, i / 24, subj, size=size, height=h, az=az, move="hold")
    return S
