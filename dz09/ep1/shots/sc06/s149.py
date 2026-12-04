"""S149 (A)  'แผลอะไร?'  -- CU Praew (40 mm, from Kong's side, 3/4 facing screen right): she steps in (k 0-10, eased) toward
Tos's arm, eyes down on it (screen right, low), and asks, firm and low (the "firm" lip-sync mouth; her face's own mouth
shut between syllables).  The lens is fixed on where she ends up: she comes into it."""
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
LOC = "SITE"; CLASS = "A"; CAST = ["d_praew"]
P0, P1 = (30.85, 9.0), (30.95, 8.3)
DIST, LENS = 1.45, 40
K_STEP = (0, 10)


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    a = F.d_praew
    fd = L.toward(P1, L.SITE["drops"])
    bearing = fd - 35.0
    c = F.__dict__.setdefault("_s149", {})
    pose = dict(expr="sc06_alarm", blink=C.blink("d_praew", t), arm_n="down", arm_f="down", arm_r="down", arm_l="down")
    if "head" not in c:                                     # the lens: on her head where she stops
        h1, d, v, s = L.cu_place(F, a, L.sp(*P1), fd, bearing, DIST, LENS, est=2.25, **pose)
        c.update(head=h1, d=d, v=v, s=s)
    h1, d, v, s = c["head"], c["d"], c["v"], c["s"]
    F.camera(h1 + d * DIST + Z(0.02), h1 + Z(-0.14), F.pick(LENS, 32), focus=h1, k=3.0, kmax=10)
    w = L.ease(kp, *K_STEP)
    loc = L.sp(P0[0] + (P1[0] - P0[0]) * w, P0[1] + (P1[1] - P0[1]) * w)
    pose.update(lean=3.0 + 5.0 * w, head=(6.0, 8.0 + 6.0 * w, 0.0, 0.0), gaze=(0.9 + 0.3 * w, 0.9 + 0.6 * w))
    pose.update(talk("praew", g, "firm"))
    L.stand(a, loc, face=fd, view=v, s=s, **pose)
    L.point6("sc06_key", L.sp(28.9, 7.2, 3.0), 55.0, colour=(1.0, 0.70, 0.42), radius=0.7)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_praew,), glow=0.24, col=L.WARM)
