"""S085 (B)  (siren beat, no caption)  -- M 35 mm, beside the bonnet looking up at the light bar on the cab roof:
beacons turning, the rain coming off it; a fine vibration as the siren hits."""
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

LOC = "CAB"; CLASS = "B"; CAST = []


def setup(F):
    L.prep_cab(F, ext=True, siren=True)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    A = G.x2
    lb = Vector(A["light_bar"]); f = Vector(A["truck_fwd"]); r = Vector(A["truck_right"])
    F.camera(lb + r * 2.3 + f * 2.7 + Z(-0.95), lb + Z(0.05), F.pick(35, 30), focus=lb, k=4.0, kmax=14, shake=hand_cam(t, 0.05, 11.0))
    return L.post_cab(1.6, lift_kind="x")


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
