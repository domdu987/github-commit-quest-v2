"""S134 (B)  'โรงพยาบาลริมแม่น้ำ / ไฟยังสว่าง'  -- EW, 24 mm, low and nearly level from the carriageway (south), a slow push:
the hospital block with its lit windows and the plain lit cross, the pier lane and the river to the right, the
sodium-lit forecourt with its small seated silhouettes behind the tall sliding gate.  The four come in from the left
on the footpath in single file, Kong first (hurried walk, profile, screen-right = east = the way they go); Kong
reaches the gate by the chained post as the shot ends.  The figures stay above the caption band (heads ~0.47, feet
~0.64); the band sits on the empty wet street.
v2 (the hand rule, sc04 builder's audit): the cutter hangs from Kong's anatomical RIGHT hand by scene 05's rule
(hand6.cutter_hang; sc06_lib.cutter_hang's scene-02 keys put it in his left hand in the side drawings)."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc06_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc06_lib.py")
        sp = importlib.util.spec_from_file_location("sc06_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_lib"] = m; sp.loader.exec_module(m)
    return m


def _hand6():
    m = sys.modules.get("sc06_hand6")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand6.py")
        sp = importlib.util.spec_from_file_location("sc06_hand6", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_hand6"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
H = _hand6()
DEPS = L.DEPS + [os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand6.py")]
LOC = "RIV"; CLASS = "B"; CAST = ["d_kong6", "d_praew", "d_james", "d_tost"]
GAIT = dict(T=0.80, step=0.90, lean=6.0)                   # hurried walk: 2 steps per 0.80 s (the mix's footsteps)
# walker: (cast key, path (local xy), gap behind Kong along the path (D), cycle phase (s), expression)
LINE = -1.45
WALKERS = (("d_kong6", ((-16.0, LINE), (2.5, LINE), (3.3, -0.40)), 0.0, 0.00, "serious"),
           ("d_praew", ((-16.0, LINE), (1.7, LINE), (2.2, -1.0)), 1.55, 0.23, "worried"),
           ("d_james", ((-16.0, LINE), (0.9, LINE), (1.2, -0.7)), 3.05, 0.51, "serious"),
           ("d_tost", ((-16.0, -1.6), (1.4, -1.8), (1.8, -2.2)), 4.70, 0.37, "evasive"))
T_STOP = 3.62                                               # Kong's stride is held here (k 87): he is at the gate


def setup(F):
    L.prep6(F)


def _kong_s0(F):
    """where Kong starts along his path so he lands on his mark at T_STOP (computed from the gait)."""
    c = F.__dict__.setdefault("_s134", {})
    if "s0" not in c:
        a = F.d_kong6
        cyc = L.walk_cyc(a.a.spec, **GAIT)
        path = L.Path6([L.gp(*p) for p in WALKERS[0][1]])
        ts = L.stop_time(cyc, a.a.sc, cyc.root(T_STOP)[0] * a.a.sc)
        c["s0"] = path.length - cyc.root(ts)[0] * a.a.sc
        c["ts"] = ts
    return c["s0"], c["ts"]


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    p = smooth(u)
    cam = L.stp(1.6, -12.6 + 1.1 * p, 1.4)
    look = L.gp(0.4, 20.0, 3.4 + 0.2 * p)
    F.camera(cam, look, F.pick(24, 20), focus=L.gp(1.5, -1.4, 1.4), k=3.0, kmax=10)
    s0k, ts = _kong_s0(F)
    for key, pts, gap, ph, ex in WALKERS:
        a = getattr(F, key)
        cyc = B.take_cached(F, "w134_" + key, lambda a=a: L.walk_cyc(a.a.spec, **GAIT))
        path = B.take_cached(F, "p134_" + key, lambda pts=pts: L.Path6([L.gp(*q) for q in pts]))
        tw = L.walk_clock(tau, ts) if key == "d_kong6" else tau
        s0 = s0k - gap - cyc.root(ph)[0] * a.a.sc
        upd = dict(expr=ex, blink=C.blink(key, t))
        if key == "d_james": upd["visor"] = "up"
        loc, v, s, pose = L.path_put(F, a, cyc, tw + ph, path, L.ZF_W, s0=s0, upd=upd)
        if key == "d_kong6":
            pose.update(H.cutter_hang(v, s)); a.set(**pose)
        elif key == "d_tost":
            pose.update(L.tos_pose(v, s, ex)); a.set(**pose)
    L.crowd_put(F, lift=0.0)
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_0", (F.d_kong6, F.d_praew, F.d_james, F.d_tost), glow=0.20, col=L.WARM)
