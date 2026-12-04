"""S088 (A, Praew)  'ปิดเสียง! / เร็ว!'  -- CU 35 mm from the dash looking back: Praew leans forward between the front seats
from the bench and shouts at Kong (lip sync); Kong's shoulder at the edge, Tos behind, the siren LED lit."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong", "d_praew", "d_tos", "d_james"]
PPD = {"d_praew": 420}


def setup(F):
    L.prep_cab(F, ext=False, siren=True)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    F.camera(L.cw((-0.30, 1.45 - 0.1 * u, G.FL + 2.45)), L.cw((0.05, -0.8, G.FL + 2.10)), F.pick(35, 30), focus=L.cw((-0.05, -0.8, G.FL + 2.4)), k=6.0, kmax=18,
             clip=0.02, shake=hand_cam(t, 0.06, 1.0))
    m = talk("praew", g)
    L.lean_in(F, F.d_praew, (-0.05, -0.80), expr="shouting" if m else "alarmed", blink=C.blink("d_praew", t), arm_r="shout", arm_l="lap",
              arm_n="shout", arm_f="lap", lean=10.0 + (3.0 if m else 0.0), **m)
    L.seat(F, F.d_kong, "drv", expr="alarmed", **L.WHEEL)
    L.seat(F, F.d_james, "pas", expr="terrified", visor="up")
    L.seat(F, F.d_tos, "rr", expr="panicked")
    return L.post_cab(1.7)


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
    F.d_praew.a.set_glow(L.RIM, 0.2)
