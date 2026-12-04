"""S148 (A)  'จากแขนเสื้อคุณทศ'  -- INSERT, a tilt up (35 mm, from about where Kong stands, chest high): from the three red
stars on the floor up to Tos's arm: the torn navy sleeve folded across his belly, his right hand clamped over the
forearm, blood running from under the fingers off the elbow; a fourth drop falls from it to the floor (k 22-26).  Tos is
placed so the drawn drip point is right above the drops (his card faces the lens: one correction of his place).  His
face stays above the frame."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc06_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc06_lib.py")
        sp = importlib.util.spec_from_file_location("sc06_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS
LOC = "SITE"; CLASS = "A"; CAST = ["d_tosb"]
K_HITS = (6 - 39, 17 - 39, 29 - 39, 26)                     # S147's three (landed before this shot) and one more
K_TILT = (4, 30)
CAM = (29.98, 6.62, 1.25)


def setup(F):
    L.prep6(F)


def _drip_fig(a, pose, v, s):
    """figure point of the drawn drip (the lowest end of the torn forearm: draw9's tear level 3) in this pose."""
    an = B.anchors(a.a.spec, pose, v, s)
    el = an.get("elbow_L") or an.get("el_L") or an.get("elbow_l")
    wr = an.get("hand_L") or an.get("wrist_L")
    if el is None or wr is None:
        print("S148 anchors:", sorted(an.keys()), flush=True)
        return None
    low = wr if wr[1] > el[1] else el
    return (low[0], low[1] + 0.05)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    hits = L.drop_hits(K_HITS)
    cam = L.sp(*CAM)
    F.camera(cam, hits[0][1], F.pick(35, 28))              # provisional (the drawing and the card's turn)
    a = F.d_tosb
    x0, y0 = L.SITE["tos0"]
    fd = L.toward((x0, y0), L.SITE["kong_col"])
    loc = L.sp(x0, y0)
    v, s = L.vs(F, loc, fd)
    pose = L.tos_pose(v, s, "evasive", spec="tos_bleed")
    pose.update(blink=C.blink("d_tosb", t))
    c = F.__dict__.setdefault("_s148", {})
    if "loc" not in c:                                      # put the drawn drip right above the fourth drop
        c["loc"] = loc
        dfig = _drip_fig(a, dict(pose), v, s)
        if dfig is not None:
            for _ in range(2):
                p = L.fig_world6(F, a, c["loc"], dfig)
                tgt = hits[3][1]
                c["loc"] = c["loc"] + Vector((tgt.x - p.x, tgt.y - p.y, 0.0))
            c["drip_h"] = L.fig_world6(F, a, c["loc"], dfig).z - L.FL_W
    loc = c["loc"]
    L.stand(a, loc, face=fd, view=v, s=s, **pose)
    w = L.ease(kp, *K_TILT)
    arm = Vector(hits[3][1]) + Z(c.get("drip_h", 1.35) + 0.12)
    look = Vector(hits[0][1]).lerp(arm, w)
    F.camera(cam + Z(0.10 * w), look, F.pick(35, 28), focus=look, k=3.0, kmax=10)
    L.drops(F, tc, hits, fall_h=c.get("drip_h", 1.3))
    L.point6("sc06_key", L.sp(28.4, 5.2, 2.6), 55.0, colour=(1.0, 0.66, 0.36), radius=0.7)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_tosb,), glow=0.22, col=L.WARM)
