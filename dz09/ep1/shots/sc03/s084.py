"""S084 (B)  'เปิดไซเรนขอทาง'  -- INSERT 70 mm on the console: Kong's black glove comes down on the red rocker under its
hand-lettered label and presses; the LED comes on."""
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
T_ON = 0.71


def setup(F):
    L.prep_cab(F, ext=False, siren=False)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    cab.switch("siren", tc >= T_ON)
    sw = L.ca("switch_siren"); right = L.cdir((1, 0, 0)); fwd = L.cdir((0, 1, 0))
    F.camera(sw + right * 0.40 - fwd * 1.0 + Z(0.56), sw + right * 0.12 + Z(-0.15), F.pick(70, 60), focus=sw + Z(-0.08), k=9.0, kmax=22, clip=0.02,
             shake=hand_cam(t, 0.03, 0.9))
    cam_ = sw + right * 0.40 - fwd * 1.0 + Z(0.56); v_ = (sw + right * 0.12 + Z(-0.15) - cam_).normalized()
    sr_ = v_.cross(Z(1.0)).normalized(); su_ = sr_.cross(v_)                 # screen right / up: the hand lies in the picture plane
    d = (su_ * 0.80 - sr_ * 0.45 + v_ * 0.38).normalized()
    k = smooth(ramp(tc, 0.20, T_ON))
    dip = 0.014 * max(0.0, 1.0 - abs(tc - T_ON - 0.04) / 0.10)
    back = smooth(ramp(tc, 1.05, 1.45))
    tip = sw - v_ * (0.035 - dip) - d * (0.30 * (1 - k) + 0.08 * back)
    L.glove_card(F, tip + d * 0.015, d, lamp=0.15 if tc < T_ON else 0.8, k=1.7, exposure=1.9 * L.LIFT["c"]["expo"])   # v3: S089's drawn glove
    return L.post_cab(1.9, rain=False)


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
