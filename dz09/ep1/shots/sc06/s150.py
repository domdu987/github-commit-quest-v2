"""S150 (A)  'ไม่มีอะไร!'  -- MCU Tos from the west (Kong's side), 35 mm: he jerks back (k 0-7, fast, eased) until his back
hits column A's north-west corner (a small bounce), twisting his body so the torn arm goes away from Praew (off screen
left), from the side drawing to the 3/4 (one in-between step); he shouts the line (shout face, "firm" lip-sync mouth,
eyes squeezed).  The clamped arm stays in frame under the caption band.
v2 (review): the jerk crossed 0.85 of the frame in twos steps, only hair showed at k 0-2 and his face ran off the right
edge for the whole shout.  Now he starts close to the column (T0_: a short move), 3/4 to the lens from k 0 (F0), his
root and facing move on ones (K_JERK on tc; the bounce and the pose stay on twos), and the lens looks LOOK_Y further
south with a wider lens (LENS), so his face sits near the middle and the clamped arm between chin and caption band."""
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
T0_, T1_ = (30.54, 6.85), L.TOS_COL                         # v2: T0_ was (30.52, 7.25)
F0, F1 = 225.0, 245.0                                       # v2: F0 was 200 (the side / back drawing at k 0)
K_JERK = (0, 5)                                             # v2: on ones (was (0, 7) on the twos clock)
LOOK_Y, LENS = 6.58, 30                                     # v2: were 6.85 and 35


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    F.camera(L.sp(29.05, 7.25, 2.0), L.sp(30.55, LOOK_Y, 2.2), F.pick(LENS, 24), focus=L.sp(30.55, LOOK_Y - 0.15, 2.3), k=3.0, kmax=10)
    a = F.d_tosb
    wj = L.ease(tc * 24.0, *K_JERK)                         # root and facing on ones
    kh = float(K_JERK[1])                                   # his back meets the column (the mix's thump)
    hit = math.exp(-max(0.0, kp - kh) / 3.0) if kp >= kh else 0.0
    w = L.ease(kp, 0, kh + 1.0)                             # lean and head on twos
    loc = L.sp(T0_[0] + (T1_[0] - T0_[0]) * wj, T0_[1] + (T1_[1] - T0_[1]) * wj)
    fd = F0 + (F1 - F0) * wj
    v, s = L.vs(F, loc, fd)
    pose = L.tos_pose(v, s, "sc06_shout", spec="tos_bleed")
    pose.update(blink=0, lean=-6.0 * w + 3.0 * hit, head=(0.0, -4.0 * w, 0.0, 0.0))
    pose.update(talk("tos", g, "firm"))
    L.stand(a, loc, face=fd, view=v, s=s, **pose)
    L.point6("sc06_key", L.sp(28.6, 6.0, 3.0), 60.0, colour=(1.0, 0.68, 0.40), radius=0.7)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_tosb,), glow=0.24, col=L.WARM)
