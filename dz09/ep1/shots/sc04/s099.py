"""S099 (B)  'กระจกเริ่มร้าว'  -- INSERT from inside: the rear right side window (median side).  An infected's palms
slam the wet glass from outside; a crack runs from the corner; the second slam branches it (the set's crack, mirrored
onto this window by sc04_lib.crack_rr)."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc04_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc04_lib.py")
        sp = importlib.util.spec_from_file_location("sc04_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc04_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS

LOC = "CAB"; CLASS = "B"; CAST = ["d_inf3"]
SLAM = (0.30, 1.00)


def setup(F):
    L.prep_cab4(F, ext=False)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    L.crack_rr(2 if tc >= SLAM[1] else (1 if tc >= SLAM[0] else 0))
    hit = sum(max(0.0, 1.0 - (tc - th) / 0.15) for th in SLAM if tc >= th)
    sh = tuple(a + b for a, b in zip(hand_cam(t, 0.05, 0.9), hand_cam(t, 0.8 * hit, 9.0)))
    win = L.cw((cab.HW, -1.58, G.FL + 2.07))
    F.camera(L.cw((0.05, -1.00, G.FL + 2.30)), win + Z(0.05), F.pick(40, 34), focus=win, k=5.0, kmax=16, clip=0.02, shake=sh)
    a = F.d_inf3
    p = L.cw((cab.HW + 0.40, -1.60, 0.0)); p.z = 0.0
    near = max([math.exp(-((tc - th) / 0.09) ** 2) for th in SLAM])          # 1 at a slam
    L.stand(a, p, face=facing(L.cdir((-1.0, 0.0, 0.0))), expr="lunging", blink=0, legs="wide", lean=8.0 + 10.0 * near,
            head=(0, -4, 0.0, 0.0),
            arm_r=dict(hand=(0.36 - 0.06 * near, -0.70 + 0.10 * near), elbow=None, hand_shape="open"),
            arm_l=dict(hand=(0.34 - 0.06 * near, -0.62 + 0.10 * near), elbow=None, hand_shape="open"),
            arm_n=dict(hand=(0.60, -0.55), elbow=None, hand_shape="open"), arm_f=dict(hand=(0.52, -0.40), elbow=None, hand_shape="open"))
    return L.post_cab(1.8, flat=dict(AMB=0.85, GLOW=0.40))


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
        sys.modules['stage'].S8.shadow_link([F.d_inf3.a], bpy.data.objects['moon_key'])   # D1 (wk7): the approved shadow link
