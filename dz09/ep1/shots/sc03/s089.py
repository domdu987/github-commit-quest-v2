"""S089 (B)  'ก้องปิดไซเรน'  -- INSERT 70 mm on the console: the flat of Kong's glove slaps the rocker off; the LED dies."""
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
T_ON = 0.25


def setup(F):
    L.prep_cab(F, ext=False, siren=True)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    cab.switch("siren", tc < T_ON)
    sw = L.ca("switch_siren"); right = L.cdir((1, 0, 0)); fwd = L.cdir((0, 1, 0))
    F.camera(sw + right * 0.40 - fwd * 1.0 + Z(0.56), sw + right * 0.12 + Z(-0.15), F.pick(70, 60), focus=sw + Z(-0.08), k=9.0, kmax=22, clip=0.02,
             shake=hand_cam(t, 0.03, 0.9))
    cam_ = sw + right * 0.40 - fwd * 1.0 + Z(0.56); v_ = (sw + right * 0.12 + Z(-0.15) - cam_).normalized()
    sr_ = v_.cross(Z(1.0)).normalized(); su_ = sr_.cross(v_)                 # screen right / up: the hand lies in the picture plane
    d = (su_ * 0.80 - sr_ * 0.45 + v_ * 0.38).normalized()
    k = ease_in(ramp(tc, 0.04, T_ON), 2.0)
    tip = sw - v_ * 0.04 - d * (0.42 * (1 - k)) - d * 0.03 * smooth(ramp(tc, T_ON + 0.08, T_ON + 0.4))
    # 12-04: the drawn glove card (black glove, orange cuff, reflective band) instead of the dark ellipsoid blob; the
    # rocker's red LED lights the fingertips until the press turns it off
    lamp = (0.55 + 0.45 * k) if tc < T_ON + 0.04 else 0.15
    L.glove_card(F, tip + d * 0.015, d, lamp=lamp, k=1.7, exposure=1.9 * L.LIFT["c"]["expo"])
    return L.post_cab(1.9, rain=False)


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
