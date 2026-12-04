"""S139 (C2)  'แบตยังเต็ม 3 ขีด / ตัดโซ่ขาดแน่'  -- INSERT, the hook's S08 jaw macro (S070's staging) on the gate chain: the
modelled cutter turned about its jaw point and put on the loop's front link, the lens on the street side (south-west of
the post), the gauge's three green LEDs steady in the same frame.  The tips sit round the link (jaw 0.45); no cut, no
sparks; a slow push in.  The cut hand is not shown (it is not parented to the cutter)."""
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
LOC = "RIV"; CLASS = "C2"; CAST = []
TOWARD = (-0.55, -0.83)                                     # from the link toward the lens: the street side, south-west


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    tip = L.CHAIN + Z(0.02)
    R = L.L3.cutter_rig(F, tip, TOWARD)
    p = smooth(u)
    loc = tip + R @ (F.fwd * (1.95 - 0.30 * p) + F.right * (1.70 - 0.24 * p)) + Z(0.62 - 0.08 * p)
    look = tip + R @ (F.right * 0.50) + Z(0.05)
    F.camera(loc, look, F.pick(50, 40), focus=tip + R @ (F.right * 0.3), k=F.pick(24, 20), kmax=30, clip=0.03,
             shake=hand_cam(t, 0.10, 1.5))
    F.cutter3d(True, jaw=0.45, bars=3, hand=False)
    return L.post_macro()


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
