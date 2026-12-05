"""S062 (B)  'ไม่ไกลกัน / รถเก๋งคันหนึ่ง'  -- W 28 mm locked, road level behind the truck looking back down the shoulder:
the sedan on its side, Praew a small figure hauling at its windscreen frame (back to us); Kong in the right foreground
turns from the lanes to the wreck (side -> back drawing), the cutter hanging from his right hand."""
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

LOC = "X1s"; CLASS = "B"; CAST = ["d_kong", "d_praew"]
KL = (-20.0, 7.2, 0.0)


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    F.camera(Vector((-18.2, 11.5, 1.5)), Vector((-20.2, -3.0, 1.6)), F.pick(28, 24), focus=G.pm + Z(1.5), k=3.0, kmax=12, shake=hand_cam(t, 0.03, 0.6))
    k = smooth(ramp(tau, 0.50, 1.15))
    face = lerp(66.0, 4.0, k)
    v, s, cut = L.kong_cut(F, KL, face)
    F.d_kong.set(loc=KL, face=face, view=v, s=s, expr="alarmed", blink=C.blink("d_kong", t), legs="step" if 0.2 < k < 0.9 else "stand", lean=2.0, **cut)
    F.d_kong.a.walk_lock = None
    L.haul(F, tau)
    return L.post_x()


def late(F, g, t, u):
    L.fin(F, F.d_geo.pm + Z(1.0), (F.d_kong, F.d_praew))
