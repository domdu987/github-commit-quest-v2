"""S093 (B)  'คือสิ่งที่เรียกมัน'  -- M 24 mm from the gap beside the cab, square to its flank: the light bar is dark; two infected sprint up the
flank and hit it one after the other (they face the truck: their backs to the lens), and it rocks; impact shake 4 f."""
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

LOC = "CAB"; CLASS = "B"; CAST = ["d_inf5", "d_inf11"]
HITS = [("d_inf5", 193.2, 0.70, 0.2), ("d_inf11", 191.45, 1.02, 0.7)]      # v3: 1.75 m apart (his reach landed on her back)
JX, Y_FREE = -15.3, 187.3                                   # v3: 0.5 m off the flank (was about 1.2 m)                                  # the lane-3 car behind the truck ends at 186.5


def setup(F):
    L.prep_cab(F, ext=True, beacon=False)


def frame(F, g, t, u):
    import x2
    L.always(F)
    tau, tc, tt = L.clock(F, t)
    tau = max(tau, 0.0)
    rock = sum(math.exp(-(tc - th) / 0.10) * math.sin((tc - th) * 40.0) for _, _, th, _ in HITS if tc >= th)
    x2.move_truck(F.A, x2.TRUCK["s"], x2.TRUCK["o"] - 0.035 * rock, x2.TRUCK["yaw"])
    hit = sum(max(0.0, 1.0 - (tc - th) / 0.17) for _, _, th, _ in HITS if tc >= th)
    sh = tuple(a + b for a, b in zip(hand_cam(t, 0.04, 0.8), hand_cam(t, 0.9 * hit, 9.0)))
    F.camera(Vector((-11.75, 191.2, 1.5)), Vector((-15.4, 192.3, 1.9)), F.pick(24, 22), focus=Vector((-14.8, 192.3, 1.8)), k=4.0, kmax=14, shake=sh)
    for key, yh, th, ph in HITS:
        a = getattr(F, key)
        if tau < th:
            cyc = B.take_cached(F, key, lambda a=a, ph=ph, key=key: L.gait9.Sprint(a.a.spec, phase=ph, style="reach" if key == "d_inf5" else None, seed=3))   # v3: no reach for the man
            v = cyc.v * a.a.sc
            if yh - v * (th - tau) < Y_FREE:
                a.hide(); continue
            B.seq_put(F, a, cyc, tau, Vector((JX, yh - v * th, 0.0)), L.NORTH, view="side", upd=dict(blink=0))
        else:
            k = int((tau - th) * 12) % 4
            L.stand(a, (JX, yh, 0.0), face=270.0, expr="lunging", blink=0, legs="wide", lean=10.0 + (3.0 if k % 2 == 0 else 0.0),
                    arm_r=dict(hand=(0.40 if key == "d_inf5" else 0.08, -0.50 if k < 2 else -0.20), elbow=None, hand_shape="claw"),
                    arm_l=dict(hand=(0.08 if key == "d_inf5" else 0.40, -0.20 if k < 2 else -0.50), elbow=None, hand_shape="claw"),   # v3: inner arms straight up
                    arm_n=dict(hand=(0.62, -0.4), elbow=None, hand_shape="claw"), arm_f=dict(hand=(0.55, -0.1), elbow=None, hand_shape="claw"))
    return L.post_cab(1.6, lift_kind="x", flat=dict(AMB=0.80, GLOW=0.40))       # 12-04: the two infected lit


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F); F.shadows(Vector((-14.7, 192.0, 1.0)))
