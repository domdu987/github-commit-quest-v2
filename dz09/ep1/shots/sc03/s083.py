"""S083 (A)  'มือเขาไปเอง / ตามความเคยชิน'  -- MCU 22 mm from the dash: Kong at the wheel, eyes on the lorry ahead (he faces
the windscreen, so the lens has him full face); his left hand leaves the wheel by itself and goes down to the console.
Tos behind him on the bench."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong", "d_tos"]
PPD = {"d_kong": 420}


def setup(F):
    L.prep_cab(F, ext=False)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    hd = L.head_at("drv")
    F.camera(L.cw((0.42, 2.02, G.FL + 2.62)), hd + Z(-0.26), F.pick(22, 20), focus=hd, k=6.0, kmax=18, clip=0.02, shake=hand_cam(t, 0.04, 0.8))
    k = smooth(ramp(tau, 0.95, 1.75))
    L.seat(F, F.d_kong, "drv", expr="alarmed", gaze=(0.0, 0.0), blink=C.blink("d_kong", t),
           arm_r=dict(hand=(-0.22, 0.42), elbow=None, hand_shape="grip"),
           arm_l=dict(hand=(0.22 + 0.40 * k, 0.42 + 0.34 * k), elbow=None, hand_shape="grip" if k < 0.3 else "point"), arm_n="wheel", arm_f="wheel")
    L.seat(F, F.d_tos, "rr", expr="panicked")
    return L.post_cab(1.8)


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
        sys.modules['stage'].S8.shadow_link([a.a for a in F.cast if a.name in ('d_james', 'd_kong', 'd_tos')], bpy.data.objects['moon_key'])   # D1 (wk7): the approved shadow link
    F.d_kong.a.set_glow(L.RIM, 0.2)
