"""S146 (A)  (picture beat) 'แล้วก้องก็เห็น'  -- MCU inside the site, 35 mm from the north (3/4, Kong facing screen left):
bare columns, a puddle, the gap's sodium far behind him.  He has just stood the cutter against column A (the modelled
cutter, standing on its battery, jaws up, three LEDs) and his near hand leaves its handle (k 0-8); he bends forward,
hands to his knees, getting his breath (k 6-20, eased; the breath rises and falls); his eyes go down to the floor in
front of him (k 18-28) and stay there."""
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
LOC = "SITE"; CLASS = "A"; CAST = ["d_kong6"]
KM = L.SITE["kong_col"]
DIST, LENS = 2.25, 35


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    a = F.d_kong6
    loc = L.sp(*KM)
    fd = L.toward(KM, L.SITE["tos0"])
    B.cutter_stand(F, L.sp(*L.SITE["cutter"]), yaw_deg=fd + 70.0)
    rel = L.ease(kp, 0, 8); bend = L.ease(kp, 6, 20); eyes = L.ease(kp, 18, 28)
    br = math.sin(2 * math.pi * (tau / 0.95)) * (0.4 + 0.6 * bend)
    near = L.mix_hand(dict(hand=(0.62, 0.62), elbow=None, hand_shape="open"),
                      dict(hand=(0.42, 1.02), elbow=None, hand_shape="grip"), 0.35 * rel + 0.65 * bend)
    far = L.mix_hand(dict(hand=(0.10, 0.95), elbow=None, hand_shape="open"),
                     dict(hand=(0.36, 1.04), elbow=None, hand_shape="grip"), bend)
    pose = dict(expr="tired", blink=0 if kp >= 18 else C.blink("d_kong6", t), legs="wide",
                lean=4.0 + 18.0 * bend + 2.0 * br, head=(0.0, 6.0 + 10.0 * eyes - 2.0 * br, 0.0, 0.0),
                gaze=(-1.0 * eyes, 0.3 + 1.4 * eyes), arm_n=near, arm_f=far)
    head, d, v, s = L.cu_place(F, a, loc, fd, fd + 35.0, DIST, LENS, est=2.3, dz=-0.3, view="q", s=-1, **pose)
    F.camera(head + d * DIST + Z(-0.3), head + Z(-0.55), F.pick(LENS, 28), focus=head, k=3.0, kmax=10)
    L.point6("sc06_key", L.sp(28.4, 5.0, 2.8), 60.0, colour=(1.0, 0.66, 0.36), radius=0.8)   # wk7 C: the approved draft's radius (asked 0.6; the reused light kept S147's 0.8)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_kong6,), glow=0.22, col=L.WARM)
