"""S152 (A)  'ก้องจำได้ดี'  -- CU Kong (40 mm, from the east: 3/4, facing screen left), apart by the west columns: he watches
Tos's arm, still; the eyes fixed on it (a little down), one slow breath, a very slow push in.  Its last frame is the
ground of S153's memory flash (his near eye is kept at the frame's upper middle: see EYE)."""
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
LOC = "SITE"; CLASS = "A"; CAST = ["d_kong6"]
KM = L.SITE["kong"]
DIST, LENS = 1.85, 40                                       # head ~0.8 of the frame width (scene 05 CUs: 0.6-0.85)
EYE = (0.47, 0.40)                                          # where S153 zooms (frame fractions): checked on the still


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    a = F.d_kong6
    loc = L.sp(*KM)
    fd = L.toward(KM, L.TOS_COL)
    br = math.sin(2 * math.pi * (tau / 1.8 + 0.1))
    v0, s0 = "q", -1
    pose = dict(expr="serious", blink=0, legs="stand", lean=1.0 + 0.8 * br, head=(4.0, 6.0 + 0.6 * br, 0.0, 0.0),
                gaze=(-0.5, 0.7), arm_n="down", arm_f="down")      # (the cutter stands against column A since S146)
    head, d, v, s = L.cu_place(F, a, loc, fd, fd + 35.0, DIST, LENS, est=2.55, view=v0, s=s0, **pose)
    F.camera(head + d * (DIST - 0.08 * smooth(u)) + Z(0.04), head + Z(-0.12), F.pick(LENS, 32), focus=head, k=3.0, kmax=10)
    L.point6("sc06_key", L.sp(30.0, 7.9, 3.1), 50.0, colour=(1.0, 0.70, 0.44), radius=0.7)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_kong6,), glow=0.22, col=L.WARM)
