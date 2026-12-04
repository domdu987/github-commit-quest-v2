"""S091 (B)  'ทั้งฝูงรู้แล้ว / ว่าเขาอยู่ตรงไหน'  -- EW 24 mm locked, high on the median side: the whole horde sprinting north
between the stopped cars toward the truck at the right of the frame, beacons still turning.  (Plan: from the truck
roof; staged from the side so the runners are side-on with planted feet.)"""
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

LOC = "CAB"; CLASS = "B"; CAST = L.INF
CAM, LOOK, LENS = (-3.0, 199.0, 9.0), (-13.0, 182.0, 0.5), 40     # 12-04: was (3, 197, 10) 24 mm: tiny figures
ROWS = [("d_inf0", -12.35, 163.5, 0.10), ("d_inf1", -19.5, 152.0, 0.55), ("d_inf2", -17.6, 166.0, 0.30), ("d_inf3", -6.55, 157.5, 0.80),
        ("d_inf4", -12.35, 168.5, 0.20), ("d_inf5", -19.5, 158.5, 0.65), ("d_inf6", -6.55, 163.0, 0.40), ("d_inf7", -17.6, 170.5, 0.90),
        ("d_inf8", -12.9, 173.0, 0.05), ("d_inf9", -19.5, 165.0, 0.50), ("d_inf10", -6.55, 168.5, 0.75), ("d_inf11", -19.9, 171.0, 0.35),
        ("d_inf12", -13.0, 178.0, 0.60), ("d_inf13", -6.0, 174.0, 0.15)]


def setup(F):
    L.prep_cab(F, ext=True, siren=False)


def frame(F, g, t, u):
    L.always(F)
    tau, tc, tt = L.clock(F, t)
    F.camera(Vector(CAM), Vector(LOOK), F.pick(LENS, LENS - 3), focus=Vector(LOOK) + Z(0.2), k=4.0, kmax=12, shake=hand_cam(t, 0.02, 0.5))
    L.horde(F, max(tau, 0.0), ROWS, stop_y=188.4)
    return L.post_cab(1.6, lift_kind="x", flat=dict(AMB=0.85, GLOW=0.42))


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F); F.shadows(Vector((-13.5, 184.0, 1.0)))
