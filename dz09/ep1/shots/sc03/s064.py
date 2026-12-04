"""S064 (A)  'หมอแพรว / หมอห้องฉุกเฉิน'  -- MCU 35 mm handheld, from just inside the empty windscreen frame looking out at
her: Praew faces the opening (front drawing), soaked, eyes down on the man she is pulling, the heave in her shoulders."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc03_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc03_lib.py")
        sp = importlib.util.spec_from_file_location("sc03_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc03_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS

LOC = "X1s"; CLASS = "A"; CAST = ["d_praew"]
PPD = {"d_praew": 420}


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    head = G.pm + Z(2.20)
    cam = G.ws + G.nws * 0.45 + Z(0.55)
    F.camera(cam, head + Z(-0.22), F.pick(35, 30), focus=head, k=8.0, kmax=22, clip=0.03, shake=hand_cam(t, 0.10, 1.1))
    hv = 0.5 - 0.5 * math.cos(2 * math.pi * tau / 0.75)
    L.haul(F, tau, lean=0.0, gaze=(0.0, 0.35), head=(0, 2.0 + 4.0 * hv, 0.0, 0.012 * hv))
    return L.post_x()


def late(F, g, t, u):
    L.fin(F, F.d_geo.pm + Z(1.0), (F.d_praew,), glow=0.28)
