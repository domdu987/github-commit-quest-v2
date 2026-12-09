"""S135 (B)  'แต่ประตูเหล็ก / ปิดสนิท'  -- INSERT low, 24 mm, from the street behind Kong's right shoulder, looking up: his
gloves on two bars of the sliding leaf next to the chained post; he shakes the gate in two bursts (the leaf rattles on
its track); the chain's tail and the brass padlock swing and knock against the post face, nearest the lens at the right.
The hospital's sodium forecourt is the back light through the bars."""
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
LOC = "RIV"; CLASS = "B"; CAST = ["d_kong6"]
KM = (3.9, -0.25)                                           # Kong at the leaf, a hand from the post
BURSTS = ((0.15, 1.00), (1.35, 2.10))                       # shot seconds of the two shakes
HZ = 6.0


def setup(F):
    L.prep6(F)


def shake_amt(tc):
    a = 0.0
    for t0, t1 in BURSTS:
        if t0 <= tc <= t1 + 0.25:
            env = smooth(ramp(tc, t0, t0 + 0.12)) * (1.0 - smooth(ramp(tc, t1, t1 + 0.25)))
            a += env * math.sin(2 * math.pi * HZ * (tc - t0))
    return a


def swing(tc):
    """the padlock's swing (degrees): driven by the shakes, ringing down after each (a damped pendulum, pure function)."""
    w = 0.0
    for t0, t1 in BURSTS:
        if tc < t0: continue
        te = min(tc, t1)
        w += 14.0 * math.sin(2 * math.pi * HZ * (te - t0) + 0.6) * (1.0 if tc <= t1 else 0.0)
        if tc > t1:
            w += 16.0 * math.exp(-(tc - t1) / 0.55) * math.cos(2 * math.pi * (tc - t1) / 0.62)
    return max(-22.0, min(22.0, w))


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    sh = shake_amt(tc)                                     # the steel moves on ones; the drawn arms below on twos
    dy = 0.035 * sh
    L.riv.gate_shake(0.008 * sh, dy, 0.0)
    L.riv.chain(swing(tc), 3.0 * math.sin(tc * 5.1))
    cam = L.gp(4.9, -2.1, 0.5)
    F.camera(cam + Vector((0.0, 0.01 * u, 0.0)), L.gp(4.2, 0.2, 1.95), F.pick(24, 20), focus=L.gp(4.3, 0.1, 1.9), k=3.0, kmax=10)
    a = F.d_kong6
    loc = L.gp(KM[0], KM[1] + 0.6 * dy)
    fd = 180.0
    v, s = L.vs(F, loc, fd)
    shp = shake_amt(tau)
    pull = 0.03 * shp
    if v in ("front", "back"):
        arms = dict(arm_r=dict(hand=(0.14, -0.22 + pull), elbow=None, hand_shape="grip"),
                    arm_l=dict(hand=(0.14, -0.22 - pull), elbow=None, hand_shape="grip"))
    else:
        arms = dict(arm_n=dict(hand=(0.40, -0.16 + pull), elbow=None, hand_shape="grip"),
                    arm_f=dict(hand=(0.30, -0.22 - pull), elbow=None, hand_shape="grip"))
    L.stand(a, loc, face=fd, view=v, s=s, expr="angry", blink=0, legs="wide", lean=-3.0 - 4.0 * abs(shp), **arms)
    L.crowd_put(F, lift=0.0)
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_0", (F.d_kong6,), glow=0.20, col=L.WARM)
