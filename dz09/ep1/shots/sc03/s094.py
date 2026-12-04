"""S094 (A, Tos)  'ขับไปสิ! / จะจอดให้มันกิน / หรือไง!'  -- MCU 35 mm from the dash looking back: Tos lunges forward off the
bench into the gap between the front seats, jabbing a finger at the windscreen, shouting at the driver (lip sync); Praew beside him, Kong's shoulder at the
edge."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong", "d_praew", "d_tos"]
PPD = {"d_tos": 420}


def setup(F):
    L.prep_cab(F, ext=False, beacon=False)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    F.camera(L.cw((-0.22, 1.45, G.FL + 2.48)), L.cw((0.12, -0.80, G.FL + 2.23)), F.pick(35, 30), focus=L.cw((0.16, -0.80, G.FL + 2.4)), k=6.0, kmax=18,
             clip=0.02, shake=hand_cam(t, 0.08, 1.1))
    m = talk("tos", g)
    sp = smooth(sum(1.0 for dg in range(-4, 5) if speaker(g + dg) == "tos") / 9.0)
    jab = sp * (0.5 - 0.5 * math.cos(2 * math.pi * 3.0 * tau))     # v3: an eased 3 Hz jab over the line (was a 6 Hz toggle on the mouth)
    L.lean_in(F, F.d_tos, (0.16, -0.80), expr="angry", blink=C.blink("d_tos", t), lean=12.0 + 3.0 * jab,
              arm_r=dict(hand=(-0.20, -0.02 - 0.08 * jab), elbow=None, hand_shape="point"), arm_l="lap",
              arm_n=dict(hand=(0.70, 0.05 - 0.08 * jab), elbow=None, hand_shape="point"), arm_f="lap", **m)
    L.seat(F, F.d_praew, "rl", expr="alarmed")
    L.seat(F, F.d_kong, "drv", expr="serious", **L.WHEEL)
    return L.post_cab(1.8)


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
    F.d_tos.a.set_glow(L.RIM, 0.2)
