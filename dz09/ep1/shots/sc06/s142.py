"""S142 (B)  'และคนข้างใน / จะไม่เหลือประตูกั้น'  -- through the bars, wide (32 mm from the street, eye height): the guard
has stepped back from the leaf (he eases half a pace further, wary, torch still off); behind him the families sitting
on the forecourt lift their heads toward the gate, one after another (eased, staggered), and one parent pulls the child
in close.  All of them are flat dark silhouettes against the lit canopy and lobby, heads under a tenth of the frame."""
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
LOC = "RIV"; CLASS = "B"; CAST = ["d_guard"]


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    p = smooth(u)
    cam = L.gp(-0.2, -2.6 + 0.25 * p, 1.9)
    F.camera(cam, L.gp(-1.0, 12.0, 1.6), F.pick(32, 26), focus=L.gp(0.3, 4.2, 1.8), k=3.0, kmax=10)
    a = F.d_guard
    back = L.ease(tau, 0.2, 1.1)
    gx, gy = L.GUARD_BACK
    loc = L.gp(gx, gy + 0.45 * back)
    v, s = L.vs(F, loc, 0.0)
    L.stand(a, loc, face=0.0, view=v, s=s, expr="wary", blink=C.blink("d_guard", t), lean=-2.0 - 2.0 * back,
            arm_r=dict(hand=(-0.05, 0.90), elbow=None, hand_shape="grip"), prop_r=dict(type="torch"),
            arm_l=dict(hand=(0.12, 0.86), elbow=None, hand_shape="open"),
            arm_n=dict(hand=(0.05, 0.90), elbow=None, hand_shape="grip"), prop_n=dict(type="torch"),
            arm_f=dict(hand=(0.08, 0.86), elbow=None, hand_shape="open"))
    L.crowd_put(F, lift=L.ease(tau, 0.30, 1.90), pull=L.ease(tau, 1.20, 2.20))
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_0", (F.d_guard,), glow=0.20, col=L.WARM)
