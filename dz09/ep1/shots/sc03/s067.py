"""S067 (B)  'ไกลออกไป / ฝูงของมัน / กำลังวิ่งมา'  -- EW 32 mm locked, high on the median side looking south-west down the
empty road behind the wreck: the horde sprints north toward us, left to right, fourteen different infected on straight
lines (planted feet, the cards in their motion plane) and eight dark repeats further back.
12-04 fix pass: the camera came down and in (was 8.5 m up, 32 mm: heads 1-4 % of the frame) and the horde is lit."""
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

LOC = "X1s"; CLASS = "B"; CAST = L.INF
CAM, LOOK, LENS = (0.8, -22.5, 3.4), (-11.0, -37.5, 1.2), 40
DY = -5.0                                                   # 12-04: the rows start 5 D further back (the front runner ends ~3 D short of the lens)
ROWS = [("d_inf0", -12.35, -33.0, 0.10), ("d_inf1", -17.0, -35.0, 0.55), ("d_inf2", -15.0, -38.5, 0.30), ("d_inf3", -9.4, -36.0, 0.80),
        ("d_inf4", -18.4, -41.0, 0.20), ("d_inf5", -12.9, -42.5, 0.65), ("d_inf6", -6.0, -39.0, 0.40), ("d_inf7", -15.6, -45.5, 0.90),
        ("d_inf8", -10.2, -46.0, 0.05), ("d_inf9", -17.6, -49.0, 0.50), ("d_inf10", -3.5, -44.0, 0.75), ("d_inf11", -13.2, -50.5, 0.35),
        ("d_inf12", -7.4, -51.0, 0.60), ("d_inf13", -19.0, -54.0, 0.15)]
SIL = [(-6.55, -78.0), (-12.35, -74.0), (-17.7, -82.0), (-9.4, -86.5), (-15.0, -90.0), (-3.4, -80.0), (-11.0, -95.0), (-17.0, -70.0)]


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    L.always(F)
    tau, tc, tt = L.clock(F, t)
    F.camera(Vector(CAM), Vector(LOOK), F.pick(LENS, LENS - 4), focus=Vector(LOOK) + Z(0.2), k=4.0, kmax=12, shake=hand_cam(t, 0.02, 0.5))
    L.horde(F, max(tau, 0.0), [(k_, x_, y_ + DY, p_) for k_, x_, y_, p_ in ROWS])
    L.sil_row(F, tt, max(tau, 0.0), SIL)
    return L.post_x(flat=dict(AMB=0.80, GLOW=0.40))


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F); F.shadows(Vector((-11.0, -36.0, 1.0)))
