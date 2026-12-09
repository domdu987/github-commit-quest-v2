"""S095 (A, Kong)  'รถข้างหน้า / ขยับไม่ได้!'  -- M 35 mm locked to the cab, through the windscreen from over the bonnet:
Kong shouts back (lip sync), one hand off the wheel at the road ahead; James beside him, Tos behind.
(Plan set X2c; shot with the cab interior, which carries the glass.)"""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong", "d_tos", "d_james", "d_praew"]
PPD = {"d_kong": 420}


def setup(F):
    L.prep_cab(F, ext=False, beacon=False, wip=0.0)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    cab.wipers(max(tc, 0.0) + (1654 - 1047) / 24.0 + 0.2)     # v3: one wiper clock from S081 (+0.2 s) to the end
    F.camera(L.cw((0.25, 3.40, G.FL + 2.62)), L.head_at("drv", -0.10) - L.cdir((1, 0, 0)) * 0.28, F.pick(35, 30), focus=L.head_at("drv"), k=5.0, kmax=16, clip=0.03,
             shake=hand_cam(t, 0.05, 0.9))
    m = talk("kong", g)
    ges = smooth(sum(1.0 for dg in range(-4, 5) if speaker(g + dg) == "kong") / 9.0)     # v3: the gesture follows the line, eased
    L.seat(F, F.d_kong, "drv", expr="alarmed", blink=C.blink("d_kong", t),
           arm_r=dict(hand=(-0.22, 0.42), elbow=None, hand_shape="grip"), arm_l=dict(hand=(0.30 + 0.12 * ges, 0.42 - 0.40 * ges), elbow=None, hand_shape="open" if ges > 0.5 else "grip"),
           arm_n="wheel", arm_f="wheel", **m)
    L.seat(F, F.d_james, "pas", expr="terrified", visor="up")
    L.seat(F, F.d_tos, "rr", expr="angry")
    L.seat(F, F.d_praew, "rl", expr="alarmed")
    return L.post_cab(1.8)


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
        sys.modules['stage'].S8.shadow_link([a.a for a in F.cast if a.name in ('d_james', 'd_kong', 'd_tos')], bpy.data.objects['moon_key'])   # D1 (wk7): the approved shadow link
    F.d_kong.a.set_glow(L.RIM, 0.2)
