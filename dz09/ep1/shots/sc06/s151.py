"""S151 (A)  'ขอดูเดี๋ยวนี้!'  -- M from the west (Kong's side), 30 mm: Praew steps in and reaches for Tos's arm with both
blue gloves (eased from the line), shouting the order (firm mouth); Tos, his back on the column, twists away from her
(through the 3/4 drawing), the clamped arm turned from her; behind them James backs off a step (east), alarmed."""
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
LOC = "SITE"; CLASS = "A"; CAST = ["d_praew", "d_tosb", "d_james"]


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    tw = W("ขอดูเดี๋ยวนี้!") - T0(F)
    # a step further back and turned a little south, so Tos (twisting away at the column, screen right) and James (backing
    # off, screen left) both stay inside the frame (the first stills cut Tos at the right edge)
    F.camera(L.sp(27.6, 8.0, 1.8), L.sp(31.0, 7.2, 1.75), F.pick(30, 24), focus=L.sp(30.7, 7.1, 1.9), k=3.0, kmax=10)
    # Praew: in and reaching (from the line's start)
    b = F.d_praew
    w = L.ease(tau, tw - 0.05, tw + 0.45)
    (x0, y0), (x1, y1) = L.PRAEW_REACH
    pl = L.sp(x0 + (x1 - x0) * w, y0 + (y1 - y0) * w)
    pf = L.toward((x1, y1), L.TOS_COL)
    v, s = L.vs(F, pl, pf)
    reach_n = L.mix_hand(dict(hand=(0.20, 0.80), elbow=None, hand_shape="open"), dict(hand=(0.78, 0.42), elbow=None, hand_shape="open"), w)
    reach_f = L.mix_hand(dict(hand=(0.15, 0.85), elbow=None, hand_shape="open"), dict(hand=(0.70, 0.50), elbow=None, hand_shape="open"), w)
    pose = dict(expr="sc06_shout", blink=0, lean=4.0 + 8.0 * w, arm_n=reach_n, arm_f=reach_f, arm_r=reach_n, arm_l=reach_f,
                head=(0.0, 6.0, 0.0, 0.0))
    pose.update(talk("praew", g, "firm"))
    L.stand(b, pl, face=pf, view=v, s=s, **pose)
    # Tos: twists away from her (eased, starting a beat after she moves)
    a = F.d_tosb
    tl = L.sp(*L.TOS_COL)
    tf = 245.0 + 40.0 * L.ease(tau, tw + 0.10, tw + 0.55)
    v, s = L.vs(F, tl, tf)
    tp = L.tos_pose(v, s, "panicked", spec="tos_bleed")
    tp.update(blink=C.blink("d_tosb", t), lean=-6.0, head=(0.0, -4.0, 0.0, 0.0))
    L.stand(a, tl, face=tf, view=v, s=s, **tp)
    # James: backs off a step, east
    j = F.d_james
    wj = L.ease(tau, tw + 0.15, tw + 0.75)
    (jx0, jy0), (jx1, jy1) = L.JAMES_OFF
    jl = L.sp(jx0 + (jx1 - jx0) * wj, jy0 + (jy1 - jy0) * wj)
    jf = L.toward((jx1, jy1), L.TOS_COL)
    v, s = L.vs(F, jl, jf)
    hands = L.mix_hand(dict(hand=(0.10, 0.90), elbow=None, hand_shape="open"), dict(hand=(0.45, 0.15), elbow=None, hand_shape="open"), wj)
    L.stand(j, jl, face=jf, view=v, s=s, expr="sc06_alarm", blink=C.blink("d_james", t), visor="up", lean=-5.0 * wj,
            arm_n=hands, arm_f=dict(hands, hand=(hands["hand"][0] * 0.8, hands["hand"][1] + 0.1)), arm_r=hands, arm_l=hands)
    L.point6("sc06_key", L.sp(28.6, 6.2, 3.1), 75.0, colour=(1.0, 0.68, 0.40), radius=0.8)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_praew, F.d_tosb, F.d_james), glow=0.22, col=L.WARM)
