"""S090 (A)  'แต่สายไปแล้ว'  -- CU 50 mm locked to the cab, through the windscreen from over the bonnet, a wiper crossing
him: Kong `alarmed`, eyes going to the mirror.  (Plan set X2c; shot with the cab interior, which carries the glass.)"""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong", "d_tos", "d_james"]
PPD = {"d_kong": 420}


def setup(F):
    L.prep_cab(F, ext=False, siren=False, wip=0.0)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    cab.wipers(max(tc, 0.0) + (1411 - 1047) / 24.0 + 0.2)     # v3: one wiper clock from S081 (+0.2 s) to the end
    hd = L.ca("head_drv")
    F.camera(L.cw((0.62, 3.25, G.FL + 2.62)), hd + Z(-0.22), F.pick(50, 40), focus=hd, k=6.0, kmax=18, clip=0.03, shake=hand_cam(t, 0.03, 0.8))
    gz = (0.0, 0.0) if tau < 0.5 else (-0.9, -0.1)
    L.seat(F, F.d_kong, "drv", expr="alarmed", gaze=gz, blink=C.blink("d_kong", t), **L.WHEEL)
    L.seat(F, F.d_james, "pas", expr="terrified", visor="up")
    L.seat(F, F.d_tos, "rr", expr="panicked")
    return L.post_cab(1.8)


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
    F.d_kong.a.set_glow(L.RIM, 0.2)
