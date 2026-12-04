"""S077 (A)  'ประตูปิดทัน / แค่เสี้ยววินาที'  -- M 35 mm from the lane, square to the door: the driver's door swings shut, and a
breath later the junior sprints up the side of the truck and hits it: both claws on the glass, pounding (he faces the
door, so the lens has his back and the orange sleeves); 4-frame shake on the hit.
12-04 fix pass: at the door he is the views9 BACK drawing (was left to the stage, which picked the 3/4-back one, and
one arm crossed the body: in the front / back drawings a hand's x is OUTWARD for both arms (probed on draw9 anchors), so
the old -0.50 put one claw across the shoulder line), both claws up and out on the glass."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_jun"]
PPD = {"d_jun": 360}
T_ARR = 0.46


def setup(F):
    L.prep_cab(F, truck=L.HOME, ext=True, head=False)


def frame(F, g, t, u):
    L.always(F)
    tau, tc, tt = L.clock(F, t)
    tau = max(tau, 0.0)
    out, fwd = L.tdir(F, (1, 0, 0)), L.tdir(F, (0, 1, 0))
    dc = L.tw(F, (1.56, 0.5, 0.0))
    hit = max(0.0, 1.0 - (tc - T_ARR) / 0.17) if tc >= T_ARR else 0.0
    sh = tuple(a + b for a, b in zip(hand_cam(t, 0.06, 0.9), hand_cam(t, 1.0 * hit, 9.0)))
    F.camera(dc + out * 4.0 - fwd * 1.15 + Z(1.70), dc - fwd * 0.10 + Z(1.92), F.pick(35, 30), focus=dc + Z(2.0), k=5.0, kmax=16, shake=sh)
    L.door(F, 24.0 * (1.0 - smooth(ramp(tc, 0.0, 0.21))))
    jn = F.d_jun
    js = L.tw(F, (2.02, 0.30, 0.0))
    if tau < T_ARR:
        cyc = B.take_cached(F, "spr", lambda: L.gait9.Sprint(jn.a.spec, phase=0.2, style="reach", seed=7))
        v = cyc.v * jn.a.sc
        B.seq_put(F, jn, cyc, tau, js - fwd * (v * T_ARR), fwd, view="side", upd=dict(expr="z_snarl", blink=0))
    else:
        k = int((tau - T_ARR) * 12) % 4
        up_r, up_l = (-0.52 if k in (0, 1) else -0.22), (-0.22 if k in (0, 1) else -0.52)
        L.stand(jn, js, face=facing(-out), view="back", s=1, expr="z_snarl", blink=0, legs="wide", lean=10.0 + (3.0 if k % 2 == 0 else 0.0), head=(0, -4, 0.0, 0.0),
                arm_r=dict(hand=(0.40, up_r - 0.30), elbow=None, hand_shape="claw_glove"), arm_l=dict(hand=(0.40, up_l - 0.30), elbow=None, hand_shape="claw_glove"),
                arm_n=dict(hand=(0.62, up_r), elbow=None, hand_shape="claw_glove"), arm_f=dict(hand=(0.55, up_l), elbow=None, hand_shape="claw_glove"))
    return L.post_cab(1.6, lift_kind="x", flat=dict(AMB=0.66, GLOW=0.34))


def late(F, g, t, u):
    L.fin(F, L.tw(F, (2.2, 0.3, 1.0)), (F.d_jun,), glow=0.28)
