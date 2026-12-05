"""S103 (A)  'ที่เหลือ / ต้องทิ้งทั้งหมด'  -- INSERT to CU at the wall, low vertical frame: Kong's glove stops on the
handle of the big trauma bag; above it his face (`serious`) looks down at the bag, round at the cracked window, back,
and the glove lets go.
v2 (12-04, review): the camera stands at the right end of the wall, so Kong is in profile over the bag; the look round
at the cracked window is a head turn toward the lens (his face), not a flip of the whole figure (the flip threw him out
of frame for 16 frames)."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong4"]
T_WIN, T_BACK, T_GO = 0.85, 1.55, 1.85
CAM, LOOK, LENS = (1.25, -2.20, 3.30), (-0.45, -2.35, 3.00), 24.0      # cab-local, absolute z (v2: from the right end of the wall)
SIGN, YAW = -1.0, 38.0                                       # the head turn toward the lens (degrees)


def setup(F):
    L.prep_cab4(F, ext=False, shutter=1.0, taken=("cutter", "crowbar", "radio", "pouch"), crack=2)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    FL = G.FL
    F.camera(L.cw((CAM[0], CAM[1], CAM[2] + 0.04 * smooth(u))), L.cw(LOOK), F.pick(LENS, LENS - 4.0),
             focus=L.cw((-0.42, -1.95, FL + 2.5)), k=5.0, kmax=16, clip=0.02, shake=hand_cam(t, 0.04, 0.8))
    k = F.d_kong4; legs = (k.a.spec["legs"] + 0.06) * k.a.sc
    p = L.cw((-0.40, -1.80, cab.CUSH + 0.25 - legs))
    w = smooth(ramp(tau, T_WIN - 0.15, T_WIN + 0.10)) * (1.0 - smooth(ramp(tau, T_BACK - 0.20, T_BACK + 0.05)))
    go = smooth(ramp(tau, T_GO, T_GO + 0.60))
    k.a.pitch_override = 0.0
    k.set(loc=tuple(p), face=facing(L.cdir((0.0, -1.0, 0.0))), view=None, s=None, expr="serious",
          blink=C.blink("kong", t) if w < 0.05 else 0, legs=dict(seated=True), lean=22.0 - 8.0 * go - 6.0 * w,
          head=(YAW * SIGN * w, 16.0 - 10.0 * w, 0.0, 0.02),
          arm_r=dict(hand=(0.30, 0.55 - 0.35 * go), elbow=None, hand_shape="grip"), arm_l=dict(hand=(0.35, 0.45), elbow=None),
          arm_n=dict(hand=(0.55, 0.50 - 0.3 * go), elbow=None, hand_shape="grip"), arm_f="down")
    k.a.walk_lock = None
    if go < 0.99:
        tip = L.cw((-0.56, -2.62 + 0.25 * go, FL + 2.32 + 0.30 * go))
        L.glove(F, "kong", tip, L.cdir((0.0, -0.35, -1.0)), exposure=1.9 * L.LIFT["c"]["expo"])
    else:
        _o = bpy.data.objects.get("sc04_glove_kong_0")
        if _o is not None: _o.hide_render = True
    return L.post_cab(1.8, flat=dict(AMB=0.66))


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
    F.d_kong4.a.set_glow(L.RIM, 0.2)
