"""S076 (B)  'ทุกคนขึ้นรถกู้ภัย'  -- W side 24 mm, low in the lane beside the wreck, a slow pan right: all four run north up the
shoulder toward the truck, left to right, feet planted: James first, Tos and Praew (her hand out to his arm), Kong last
round the wreck with the cutter; as they clear the frame the first of the horde sprints in at the left."""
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

LOC = "X1s"; CLASS = "B"; CAST = ["d_kong", "d_praew", "d_tos", "d_james", "d_inf0", "d_inf2", "d_inf4"]
ROWS = [("d_inf0", -15.0, -15.5, 0.10), ("d_inf2", -17.0, -12.5, 0.30), ("d_inf4", -18.4, -17.0, 0.45)]
WHO = [("d_james", "james", -18.7, 0.8, 0.10), ("d_tos", "tos", -20.1, -0.6, 0.50), ("d_praew", "praew", -19.6, -1.1, 0.80), ("d_kong", "kong", -18.2, -4.0, 0.30)]


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    tau = max(tau, 0.0)
    F.camera(Vector((-12.5, 0.5, 1.4)), Vector((-19.4, 0.6 + 1.9 * smooth(u), 1.55)), F.pick(24, 22), focus=Vector((-19.3, 1.5, 1.4)), k=3.0, kmax=12,
             shake=hand_cam(t, 0.05, 0.8))
    # v3: Praew's run clock scaled to Tos's ground speed (she gained 0.56 m/s and ran through him), and she starts 1.0 m
    # behind him (was 0.5) so the two heads stay a head-width apart
    rate = B.take_cached(F, "rate", lambda: (L.gait9.Run(F.d_tos.a.spec, "tos", phase=0.5).v * F.d_tos.a.sc) /
                         (L.gait9.Run(F.d_praew.a.spec, "praew", phase=0.8).v * F.d_praew.a.sc))
    for key, who, x, y0, ph in WHO:
        a = getattr(F, key)
        if key == "d_praew":
            L.run(F, a, who, tau * rate, (x, y0 - 0.5, 0.0), L.NORTH, phase=ph, upd=dict(blink=0, expr="focused",
                  arm_n=dict(hand=(0.62, 0.30), elbow=None, hand_shape="grip")))
            continue
        upd = dict(blink=0)
        if key == "d_james": upd.update(expr="terrified", visor="up")
        elif key == "d_tos": upd.update(expr="panicked")
        elif key == "d_praew": upd.update(expr="focused", arm_n=dict(hand=(0.62, 0.30), elbow=None, hand_shape="grip"))
        else:
            rel = B.rel_side(F, (x, y0, 0.0), facing(L.NORTH)); s = -1 if rel > 0 else 1
            upd.update(expr="alarmed"); upd.update(B.hold(a, "side", s, grip=(0.30, 0.70), tilt=78.0))
        L.run(F, a, who, tau, (x, y0, 0.0), L.NORTH, phase=ph, upd=upd)
    L.horde(F, tau, ROWS)
    return L.post_x()


def late(F, g, t, u):
    L.fin(F, Vector((-19.3, 2.0, 1.0)), (F.d_kong, F.d_praew, F.d_tos, F.d_james))
