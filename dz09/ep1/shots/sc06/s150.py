"""S150 (A)  'ไม่มีอะไร!'  -- MCU Tos from the west (Kong's side), 35 mm: he jerks back (k 0-7, fast, eased) until his back
hits column A's north-west corner (a small bounce), twisting his body so the torn arm goes away from Praew (off screen
left), from the side drawing to the 3/4 (one in-between step); he shouts the line (shout face, "firm" lip-sync mouth,
eyes squeezed).  The clamped arm stays in frame under the caption band."""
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
T0_, T1_ = (30.52, 7.25), L.TOS_COL                         # from in front of Praew to his back on the column's corner
F0, F1 = 200.0, 245.0                                       # facing: toward Praew -> turned, the torn arm away from her
K_JERK = (0, 7)


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    F.camera(L.sp(29.05, 7.25, 2.0), L.sp(30.55, 6.85, 2.2), F.pick(35, 28), focus=L.sp(30.55, 6.7, 2.3), k=3.0, kmax=10)
    a = F.d_tosb
    w = L.ease(kp, *K_JERK)
    hit = math.exp(-max(0.0, kp - 7.0) / 3.0) if kp >= 7.0 else 0.0
    loc = L.sp(T0_[0] + (T1_[0] - T0_[0]) * w, T0_[1] + (T1_[1] - T0_[1]) * w)
    fd = F0 + (F1 - F0) * L.ease(kp, 0, 8)
    v, s = L.vs(F, loc, fd)
    pose = L.tos_pose(v, s, "sc06_shout", spec="tos_bleed")
    pose.update(blink=0, lean=-6.0 * w + 3.0 * hit, head=(0.0, -4.0 * w, 0.0, 0.0))
    pose.update(talk("tos", g, "firm"))
    L.stand(a, loc, face=fd, view=v, s=s, **pose)
    L.point6("sc06_key", L.sp(28.6, 6.0, 3.0), 60.0, colour=(1.0, 0.68, 0.40), radius=0.7)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_tosb,), glow=0.24, col=L.WARM)
