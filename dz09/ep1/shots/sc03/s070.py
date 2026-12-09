"""S070 (C2)  'ก้องเอาเครื่องตัดง้างประตู'  -- INSERT, the hook's S08 macro staging on new metal: the modelled cutter at the
buckled door frame on top of the wreck; the tips go into the gap and open in three pushes (pump recoil, sparks)."""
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

LOC = "X1s"; CLASS = "C2"; CAST = []
PUSH = (0.30, 0.85, 1.38)


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    tip = G.gap + Z(0.06)
    R = L.cutter_rig(F, tip)
    kick = sum(max(0.0, 1 - (tc - p) / 0.22) for p in PUSH if tc >= p)
    sh = tuple(a + b for a, b in zip(hand_cam(t, 0.12, 1.5), hand_cam(t, 0.9 * kick, 9.0)))
    p = smooth(u)
    loc = tip + R @ (F.fwd * (1.95 - 0.45 * p) + F.right * (1.70 - 0.32 * p)) + Z(0.62 - 0.12 * p)
    look = tip + R @ (F.right * 0.50) + Z(0.05)
    F.camera(loc, look, F.pick(50, 40), focus=tip + R @ (F.right * 0.3), k=F.pick(24, 20), kmax=30, clip=0.03, shake=sh)
    jaw = 0.25
    for i, pt in enumerate(PUSH):
        if tc >= pt: jaw = 0.25 + 0.25 * (i + 1) * ease_out(ramp(tc, pt, pt + 0.16), 2.5) + 0.25 * i * (1 - ease_out(ramp(tc, pt, pt + 0.16), 2.5))
    F.cutter3d(True, jaw=min(jaw, 1.0), bars=3)
    amt = max([0.0] + [0.9 - (tc - pt) / 0.35 for pt in PUSH if tc >= pt])
    F.sparks_at(tip + R @ (F.right * 0.05), g, max(amt, 0.0), away=R @ (F.right * 0.8 + F.fwd * 0.6))
    return L.lift({"exposure": 1.25, "tilt": 0.0, "sharp_idx": [2]}, "x", expo=1.2)


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
