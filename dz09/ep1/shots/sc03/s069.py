"""S069 (A)  'แต่เขา / วิ่งกลับเข้าไปช่วย'  -- M 24 mm tracking, side-on from beside the stopped car: Kong runs south down the
shoulder to the wreck, right to left, the cutter in both hands; feet planted (the card lies in his motion plane)."""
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

LOC = "X1s"; CLASS = "A"; CAST = ["d_kong"]
X, Y0 = -19.6, 12.0


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    kg = F.d_kong
    cyc = B.take_cached(F, "k", lambda: L.gait9.Run(kg.a.spec, "kong", phase=0.15))
    v = cyc.v * kg.a.sc
    ky = Y0 - v * max(tc, 0.0)
    F.camera(Vector((-17.05, ky + 0.45, 1.30)), Vector((X, ky - 0.40, 1.38)), F.pick(24, 22), focus=Vector((X, ky, 1.6)), k=4.0, kmax=14, shake=hand_cam(t, 0.12, 1.4))
    rel = B.rel_side(F, (X, Y0 - v * max(tau, 0.0), 0.0), facing(L.SOUTH))
    s = -1 if rel > 0 else 1
    upd = dict(expr="serious", blink=0)
    upd.update(B.hold(kg, "side", s, grip=(0.30, 0.70), tilt=78.0))
    B.seq_put(F, kg, cyc, max(tau, 0.0), Vector((X, Y0, 0.0)), L.SOUTH, view="side", upd=upd, s=s)
    return L.post_x()


def late(F, g, t, u):
    L.fin(F, Vector((X, 6.0, 1.0)), (F.d_kong,))
