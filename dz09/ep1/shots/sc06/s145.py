"""S145 (B)  'มืดสนิท'  -- MW, 30 mm from the street south-west of the site's gap, low: the four slip in through the bent
panel one at a time, left to right (Praew already at the mouth, then James, then Tos clamping his arm), each one lost
behind the hoarding's west edge as they go in; Kong, last, slows to a halt short of the gap with the cutter and looks back
over his shoulder down the street (screen left), eased.  The street lamp's spill through the gap is the only light in.
v2 (review): Kong's look back landed in the last 1-2 frames and read as a glance at the lens (head -42 on the side
drawing's own +60); nobody was through the gap by the cut.  Now the turn starts while he slows (K_LOOK, before his
halt) and lands about k 24, the 3/4 facing screen left (KONG_YAW), held; the three ahead start about 4 D further along
the path (same 1 D spacing), so Praew, then James slip in behind the hoarding and Tos is at the mouth at the cut.
The cutter hangs from Kong's anatomical RIGHT hand by scene 05's rule (hand6.cutter_hang; sc06_lib.cutter_hang's
scene-02 keys put it in his left hand when he faces screen-right)."""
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
GAIT = dict(T=0.80, step=0.90, lean=6.0)                   # S134's hurried walk (the mix's footsteps: 0.40 s apart)
PATH = ((15.0, -1.3), (26.3, -1.3), (27.2, -0.6), (27.5, 0.6), (27.7, 2.4), (28.0, 5.5))
# walker: (cast key, arc length along PATH at shot start (D), cycle phase (s), expression)
WALKERS = (("d_praew", 14.75, 0.10, "worried"), ("d_james", 13.75, 0.42, "serious"), ("d_tost", 12.75, 0.27, "evasive"),
           ("d_kong6", 7.65, 0.00, "serious"))             # v2: the three were at 10.75 / 9.75 / 8.75
K_STOP = 0.95                                               # Kong's walk clock brought to a halt (s), short of the mouth
K_LOOK = (-0.40, -0.05)                                     # v2: the look back, seconds from his halt (was +0.05 .. +0.40)
KONG_YAW = -100.0                                           # v2: was -42 (about -40 deg in all: the 3/4 to screen left)


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    F.camera(L.stp(22.2, -5.6 + 0.15 * smooth(u), 1.5), L.gp(27.0, 0.6, 1.3), F.pick(30, 24), focus=L.gp(26.4, -0.9, 1.4),
             k=3.0, kmax=10)
    path = B.take_cached(F, "p145", lambda: L.Path6([L.gp(*q) for q in PATH]))
    for key, s0, ph, ex in WALKERS:
        a = getattr(F, key)
        cyc = B.take_cached(F, "w145_" + key, lambda a=a: L.walk_cyc(a.a.spec, **GAIT))
        upd = dict(expr=ex, blink=C.blink(key, t))
        if key == "d_james": upd["visor"] = "up"
        if key == "d_kong6":
            ts = L.stop_time(cyc, a.a.sc, cyc.root(K_STOP)[0] * a.a.sc)
            tw = L.walk_clock(tau, ts)
            look = L.ease(tau, ts + K_LOOK[0], ts + K_LOOK[1])
            upd.update(head=(KONG_YAW * look, 0.0, 0.0, 0.0), gaze=(-1.6 * look, 0.0))
            loc, v, s, pose = L.path_put(F, a, cyc, tw + ph, path, L.ZF_W, s0=s0 - cyc.root(ph)[0] * a.a.sc, upd=upd)
            pose.update(H.cutter_hang(v, s)); a.set(**pose)
            continue
        loc, v, s, pose = L.path_put(F, a, cyc, tau + ph, path, L.ZF_W, s0=s0 - cyc.root(ph)[0] * a.a.sc, upd=upd)
        if key == "d_tost":
            pose.update(L.tos_pose(v, s, ex)); a.set(**pose)
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_1", (F.d_kong6, F.d_praew, F.d_james, F.d_tost), glow=0.20, col=L.WARM)
