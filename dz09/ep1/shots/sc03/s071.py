"""S071 (A)  'คุณทศหลุดออกมา'  -- M 40 mm from the shoulder: Tos comes up out of the frame onto his feet, gasping, glasses
crooked; Praew (left, her back to us) has his arm (Kong is at the door frame on the far flank, out of this frame).  Framed
above the knees: the feet are out of frame while he is dragged upright."""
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

LOC = "X1s"; CLASS = "A"; CAST = ["d_praew", "d_tos"]
PPD = {"d_tos": 360}
T_A, T_B = Vector((-20.95, -4.05, 0.0)), Vector((-20.97, -3.15, 0.0))
P_A, P_B = Vector((-20.50, -2.75, 0.0)), Vector((-20.42, -2.20, 0.0))
K_A, K_B = Vector((-21.50, -2.05, 0.0)), Vector((-21.58, -1.55, 0.0))


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    F.camera(G.ws + Vector((-1.0, 4.3, 0.80)), Vector((-20.92, -3.3, 2.05)), F.pick(40, 35), focus=T_B + Z(2.0), k=5.0, kmax=16, shake=hand_cam(t, 0.08, 1.0))
    k = smooth(ramp(tau, 0.0, 1.15))
    tl = T_A.lerp(T_B, k)
    sway = 1.5 * math.sin(tau * 5.0) * k
    L.stand(F.d_tos, tl, face=178.0, expr="panicked", blink=C.blink("d_tos", t), legs="crouch" if k < 0.45 else ("wide" if k < 0.9 else "stand"),
            hip=(0.0, 0.70 * (1 - k)), lean=22.0 * (1 - k) + sway, head=(0, -4 * (1 - k), 0, 0),
            arm_r=dict(hand=(-0.50, 0.20 + 0.25 * k), elbow=None, hand_shape="open"), arm_l=dict(hand=(0.30, 0.55), elbow=None, hand_shape="open"),
            arm_n=dict(hand=(0.50, 0.30), elbow=None, hand_shape="open"), arm_f="down")
    pl = P_A.lerp(P_B, k)
    L.stand(F.d_praew, pl, to=tl, expr="focused", blink=0, legs="wide", lean=-8.0 * (1 - k),
            arm_n=dict(hand=(0.62, 0.30), elbow=None, hand_shape="grip"), arm_f=dict(hand=(0.55, 0.42), elbow=None, hand_shape="grip"),
            arm_r=dict(hand=(-0.30, 0.40), elbow=None, hand_shape="grip"), arm_l=dict(hand=(0.30, 0.40), elbow=None, hand_shape="grip"))
    return L.post_x(exposure=1.7)


def late(F, g, t, u):
    L.fin(F, T_B + Z(1.0), (F.d_praew, F.d_tos))
