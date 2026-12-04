"""S140 (A)  'แต่เสียงตัดเหล็ก'  -- CU Kong at the chain (3/4 front, facing screen right, the lens on the post's street side,
40 mm): the jaws are on the link; his eyes leave it and go back over his shoulder to the street behind him (screen left),
the head following them a little (eyes k 3-11, head k 5-16, eased), and they stay there.  The cutter's handles in his
gloves are under the frame."""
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
KM = (4.25, -1.20)
DIST, LENS = 1.95, 40                                       # head ~0.75 of the frame width (scene 05 CUs: 0.6-0.85)


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    a = F.d_kong6
    loc = L.gp(*KM)
    fd = L.toward(KM, L.W2(L.CHAIN))
    bearing = fd - 38.0
    ey = L.ease(kp, 3, 11); hd = L.ease(kp, 5, 16)
    h = B.hold(a, "q", 1, grip=(0.44, 0.30), tilt=100.0, jaw=0.55)
    h.update(expr="resolve", blink=0 if 2 <= kp <= 12 else C.blink("d_kong6", t), legs="wide", lean=2.0,
             head=(-40.0 * hd, 2.0 - 3.0 * hd, 0.0, 0.0), gaze=(0.6 - 2.2 * ey, 0.1 - 0.1 * ey))
    head, d, v, s = L.cu_place(F, a, loc, fd, bearing, DIST, LENS, view="q", s=1, **h)
    F.camera(head + d * (DIST - 0.05 * smooth(u)) + Z(0.05), head + Z(-0.16), F.pick(LENS, 32), focus=head, k=3.0, kmax=10)
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_0", (F.d_kong6,), glow=0.22, col=L.WARM)
