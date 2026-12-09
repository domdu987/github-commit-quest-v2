"""S096 (A, James)  'พี่! ผมเคยผ่านแถวนี้'  -- MCU 28 mm from the driver's side of the dash: James in the passenger seat,
turned to Kong (three-quarter), visor up, frightened and urgent, pointing ahead-left through the windscreen (lip sync); Praew behind."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_james", "d_praew"]
PPD = {"d_james": 420}


def setup(F):
    L.prep_cab(F, ext=False, beacon=False)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    hd = L.head_at("pas")
    F.camera(L.cw((0.30, 1.92, G.FL + 2.55)), hd + Z(-0.20), F.pick(28, 24), focus=hd, k=6.0, kmax=18, clip=0.02, shake=hand_cam(t, 0.06, 1.0))
    m = talk("james", g)
    pt = smooth(ramp(tau, 0.22, 0.62))
    pa = dict(hand=(0.30 + 0.55 * pt, 0.75 - 0.80 * pt), elbow=None)          # v3: lap -> point eased over 10 frames, the finger
    if pt > 0.35: pa["hand_shape"] = "point"                                  # kept a little short of the right edge
    L.seat(F, F.d_james, "pas", expr="terrified" if m else "alarmed", visor="up", blink=C.blink("d_james", t), lean=4.0,
           arm_n=dict(pa), arm_f="lap", arm_r="lap", arm_l=dict(pa))
    L.seat(F, F.d_praew, "rl", expr="alarmed")
    return L.post_cab(1.8)


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
        sys.modules['stage'].S8.shadow_link([a.a for a in F.cast if a.name in ('d_james', 'd_kong', 'd_tos')], bpy.data.objects['moon_key'])   # D1 (wk7): the approved shadow link
    F.d_james.a.set_glow(L.RIM, 0.2)
