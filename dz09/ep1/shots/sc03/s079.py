"""S079 (A)  'คือคนที่เขาสัญญา / ว่าจะพาไปโรงพยาบาล'  -- MCU 50 mm reverse, from outside through the streaked driver's
window, 2 % creep: Kong turned to the glass, `guilty`; the junior's shoulder and pounding claw are the dark near edge
(his back to us); Kong looks away, down, and reaches for the ignition.  (The camera stands where the green hatchback is
parked; that car is left out of this shot.)"""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong", "d_jun", "d_james"]
PPD = {"d_kong": 420}


def setup(F):
    L.prep_cab(F, truck=L.HOME, ext=False, head=False, fog=0.30, fogwin="driver")
    print("S079 hidden:", L.hide_car(F, "l3_a"), flush=True)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    wd = L.ca("win_driver"); hd = L.head_at("drv"); right = L.cdir((1, 0, 0)); fwd = L.cdir((0, 1, 0))
    cam = wd + right * (2.30 - 0.05 * smooth(u)) + fwd * 0.75 + Z(0.12)
    F.camera(cam, hd + Z(-0.05), F.pick(50, 40), focus=hd, k=6.0, kmax=18, clip=0.03, shake=hand_cam(t, 0.04, 0.8))
    reach = smooth(ramp(tau, 2.55, 3.25))
    if tau < 1.55: v, ex, gz, hdp = "q", "guilty", (0.4, 0.0), (0, 0, 0, 0)
    elif tau < 2.45: v, ex, gz, hdp = "side", "guilty", (0.0, 0.6), (0, 8, 0, 0)
    else: v, ex, gz, hdp = "side", "serious", (0.0, 0.4), (0, 6, 0, 0)
    bl = 2 if 1.47 <= tau < 1.64 else C.blink("d_kong", t)     # v3: the q -> side swap under a blink
    L.seat(F, F.d_kong, "drv", view=v, s=1, expr=ex, gaze=gz, head=hdp, blink=bl,
           arm_n=dict(hand=(0.45 + 0.20 * reach, 0.40 + 0.22 * reach), elbow=None, hand_shape="grip"), arm_f="wheel")
    L.seat(F, F.d_james, "pas", expr="terrified", visor="up")
    od = wd + right * 0.95 - fwd * 0.50; od.z = 0.0
    k = int(max(tau, 0.0) * 12) % 4
    L.stand(F.d_jun, od, face=facing(-right), view="back", expr="z_snarl", blink=0, legs="wide", lean=8.0,
            arm_r=dict(hand=(0.50, -0.70 if k < 2 else -0.45), elbow=None, hand_shape="claw_glove"),
            arm_l=dict(hand=(-0.50, -0.45 if k < 2 else -0.70), elbow=None, hand_shape="claw_glove"))
    return L.post_cab(1.8, lift_kind="x")


def late(F, g, t, u):
    L.fin(F, L.ca("win_driver"), (F.d_kong,), glow=0.24)
