"""S138 (A)  'ก้องยกเครื่องตัดขึ้น'  -- M from the street south-east of the chained post, 40 mm, a slow push: Kong in profile
(facing screen right, north-east, at the post) brings the cutter up two-handed from a low hold and sets the open jaws to
the chain's front link; they close on it (k 26-32).  The swing is one eased move (k 2-22), the jaws open on the way up.
His hands stay above the caption band through the whole swing."""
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
LOC = "RIV"; CLASS = "A"; CAST = ["d_kong6"]
KM = (4.25, -1.20)                                         # Kong, a long arm's reach south-west of the link
K_SWING = (2, 22); K_BITE = (26, 32)
GRIP0, TILT0 = (0.34, 0.45), 35.0                           # the low two-handed hold he starts from


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    p = smooth(u)
    cam = L.gp(6.9, -3.3, 1.7).lerp(L.gp(4.55, -0.75, 1.85), 0.05 * p)
    F.camera(cam, L.gp(4.55, -0.75, 1.85), F.pick(40, 32), focus=L.gp(4.6, -0.9, 2.1), k=3.0, kmax=10)
    a = F.d_kong6
    loc = L.gp(*KM)
    fd = L.toward(KM, L.W2(L.CHAIN))
    grip_t, tilt_t, v, s = B.take_cached(F, "g138", lambda: L.chain_grip(F, a, loc, fd))
    w = L.ease(kp, *K_SWING)
    grip = (GRIP0[0] + (grip_t[0] - GRIP0[0]) * w, GRIP0[1] + (grip_t[1] - GRIP0[1]) * w)
    tilt = TILT0 + (tilt_t - TILT0) * w
    jaw = 0.55 + 0.45 * L.ease(kp, 2, 12) - 0.45 * L.ease(kp, *K_BITE)      # open on the way up, shut on the link
    h = B.hold(a, v, s, grip=grip, tilt=tilt, jaw=jaw)
    h.update(expr="resolve", blink=C.blink("d_kong6", t), legs="wide", lean=4.0 * w - 2.0, head=(0.0, 4.0 - 6.0 * w, 0.0, 0.0))
    L.stand(a, loc, face=fd, view=v, s=s, **h)
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_0", (F.d_kong6,), glow=0.22, col=L.WARM)
