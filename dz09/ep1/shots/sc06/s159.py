"""S159 (A)  'แต่เขาจะหวด / ใคร'  -- ECU Kong's eyes (40 mm, on S158's axis), the bar held up (bar6.raise_bar w 1, the
gloves at the top-left of frame), trembling.  The eyes: right to Tos (screen left), left to the gap (screen right), right
again (each dart 3 frames, eased, the head following a few degrees); then the bar starts down (k 35 on: the gloves tip
forward and drop, the head dips into it).  His eyes sit high in frame (y 0.30), the mouth above the caption band."""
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
LOC = "SITE"; CLASS = "A"; CAST = ["d_kong6b"]
KM = L.SITE["kong"]
KFACE = 225.0                                               # as S158
CAM_B, DIST, LENS = 195.0, 0.85, 40
EYE_Y = 0.30
# gaze keys (frame, x): x < 0 = screen left (Tos), > 0 = screen right (the gap)
GAZE = ((0, 0.0), (5, 0.0), (8, -2.4), (15, -2.4), (18, 2.4), (26, 2.4), (29, -2.4), (44, -2.4))


def setup(F):
    L.prep6(F)


def _gaze(kp):
    for (k0, x0), (k1, x1) in zip(GAZE, GAZE[1:]):
        if kp <= k1:
            return x0 + (x1 - x0) * L.ease(kp, k0, k1)
    return GAZE[-1][1]


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tc * 24.0                                          # eye darts on ones
    a = F.d_kong6b
    loc = L.sp(*KM)
    gx = _gaze(kp)
    dn = 0.40 * L.ease(kp, 35, 44)
    tr = 0.010 * math.sin(tc * 31.0)
    pose = dict(expr="resolve", blink=0, legs="wide", head=(3.0 * gx / 2.4, -4.0 + 8.0 * dn, 0.0, 0.0), gaze=(gx, 0.25))
    c = F.__dict__.setdefault("_s159", {})
    if "head" not in c:                                     # the lens: on his head in the held pose (fixed)
        p0 = L.raise_bar(-1, 1.0); p0.update(pose)
        h, d, v, s = L.cu_place(F, a, loc, KFACE, CAM_B, DIST, LENS, est=2.55, view="q", **p0)
        c.update(head=h, d=d, v=v, s=s)
    h, d, v, s = c["head"], c["d"], c["v"], c["s"]
    half = DIST * 18.0 / LENS
    F.camera(h + d * DIST + Z(0.0), h + Z(-(0.5 - EYE_Y) * 2.0 * half), F.pick(LENS, 32), focus=h, k=3.0, kmax=10)
    pose.update(L.raise_bar(s, 1.0, tremble=tr, down=dn))
    pose["head"] = (3.0 * gx / 2.4, -4.0 + 8.0 * dn, 0.0, 0.0)
    L.stand(a, loc, face=KFACE, view=v, s=s, **pose)
    L.point6("sc06_key", L.sp(28.0, 5.2, 3.3), 80.0, colour=(1.0, 0.68, 0.40), radius=0.8)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_kong6b,), glow=0.24, col=L.WARM)
