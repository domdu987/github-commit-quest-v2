"""S148 (A)  'จากแขนเสื้อคุณทศ'  -- INSERT, a tilt up (35 mm, from about where Kong stands, chest high): from the three red
stars on the floor up to Tos's arm: the torn navy sleeve folded across his belly, his right hand clamped over the
forearm, blood running from under the fingers off the elbow; a fourth drop falls from it to the floor (k 22-26).  Tos is
placed so the drawn drip point is right above the drops (his card faces the lens: one correction of his place).  His
face stays above the frame.
v2 (review): the tilt ran on the twos pose clock (the whole frame jumped up to 115 px every second frame, then froze
k 31-45).  Now it runs on ones (K_TILT on tc), landing on the words' end (k 30); a slow rise on ones (DRIFT) keeps the
hold alive; the end look point is pulled END_TO_FIST of the way toward his clamping fist and END_DZ lower, and the lens
PULL further back, so the fist sits inside the frame above the caption band."""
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
K_TILT = (2, 32)                                            # v2: on ones (was (4, 30) on the twos clock)
CAM = (29.98, 6.62, 1.25)
END_TO_FIST, END_DZ = 0.38, -0.12                           # v2: the end look point, from the drip toward the fist
PULL = 0.15                                                 # v2: the lens this much further back along the view line
DRIFT = (0.03, 0.02)                                        # v2: camera / look rise per second (on ones)


def setup(F):
    L.prep6(F)


def _fist_fig(a, pose, v, s):
    """v2: figure point of his clamping (right) fist in this pose."""
    an = B.anchors(a.a.spec, pose, v, s)
    return an.get("hand_R") or an.get("wrist_R")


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
        ffig = _fist_fig(a, dict(pose), v, s)
        if ffig is not None: c["fist"] = L.fig_world6(F, a, c["loc"], ffig)
    loc = c["loc"]
    L.stand(a, loc, face=fd, view=v, s=s, **pose)
    w = L.ease(tc * 24.0, *K_TILT)                          # v2: the lens on ones
    arm = Vector(hits[3][1]) + Z(c.get("drip_h", 1.35) + 0.12)
    if "fist" in c: arm = arm.lerp(Vector(c["fist"]), END_TO_FIST) + Z(END_DZ)
    look = Vector(hits[0][1]).lerp(arm, w) + Z(DRIFT[1] * tc)
    cp = cam + Z(0.10 * w + DRIFT[0] * tc)
    cp = cp - (look - cp).normalized() * PULL
    F.camera(cp, look, F.pick(35, 28), focus=look, k=3.0, kmax=10)
    L.drops(F, tc, hits, fall_h=c.get("drip_h", 1.3))
    L.point6("sc06_key", L.sp(28.4, 5.2, 2.6), 55.0, colour=(1.0, 0.66, 0.36), radius=0.7)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_tosb,), glow=0.22, col=L.WARM)
