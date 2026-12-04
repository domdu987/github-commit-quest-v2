"""S151 (A)  'ขอดูเดี๋ยวนี้!'  -- M from the west (Kong's side), 30 mm: Praew steps in and reaches for Tos's arm with both
blue gloves (eased from the line), shouting the order (firm mouth); Tos, his back on the column, twists away from her
(through the 3/4 drawing), the clamped arm turned from her; behind them James backs off a step (east), alarmed.
v2 (review): her head ran into his (her profile pressed on his cheek from k 9: one blob at phone size).  Now she stops
END_SHORT short of sc06_lib's PRAEW_REACH end (a local mark: the library is in every shot's DEPS), leans less, reaches
further (REACH_N / REACH_F), and her facing is cheated CHEAT degrees toward the lens (3/4 for the line); Tos's head
turns a little further away from her (TOS_AWAY); after her line a small tug in both leans keeps the hold alive.
Stills (k 9 / 21): her face 130-134 px at 720 clear of his (skin to skin; v1 overlapped, v2's first try 86-94), the
heads apart by about 8 % of the frame width, the blue gloves still on his clamped arm; James's back-off marks are
moved 0.2 m north (JAMES_OFF) so Praew, now further left, does not hide him."""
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
CAM, LOOK = (27.6, 8.0, 1.8), (31.0, 7.2, 1.75)
END_SHORT = 0.30                                            # v2: Praew's end, this far short of L.PRAEW_REACH[1] (m)
LEAN = (2.0, 1.0)                                           # v2: her lean 2 + 1 w (was 4 + 8 w)
REACH_N, REACH_F = (0.95, 0.42), (0.88, 0.49)                # v2: was (0.78, 0.42) / (0.70, 0.50); the gloves still land
CHEAT = 32.0                                                # v2: her facing turned this far toward the lens
TOS_AWAY = 6.0                                              # v2: Tos's head turned further from her (degrees)
K_HOLD = 21                                                 # v2: her line ends about here: the pull starts
JAMES_OFF = ((32.3, 8.1), (32.9, 7.8))                      # v2: James's back-off marks, 0.2 m north of L.JAMES_OFF so
                                                            # his helmet and eyes clear Praew's bun (S155 / S157 keep L's)


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    tw = W("ขอดูเดี๋ยวนี้!") - T0(F)
    # a step further back and turned a little south, so Tos (twisting away at the column, screen right) and James (backing
    # off, screen left) both stay inside the frame (the first stills cut Tos at the right edge)
    F.camera(L.sp(*CAM), L.sp(*LOOK), F.pick(30, 24), focus=L.sp(30.7, 7.1, 1.9), k=3.0, kmax=10)
    hold = L.ease(kp, K_HOLD, K_HOLD + 4)
    pull = math.sin(2 * math.pi * tau / 0.74) * hold         # v2: the tug after the line (a pose change: on twos)
    # Praew: in and reaching (from the line's start), to a mark short of the library's
    b = F.d_praew
    w = L.ease(tau, tw - 0.05, tw + 0.45)
    (x0, y0), (x1, y1) = L.PRAEW_REACH
    dv = Vector((x1 - x0, y1 - y0)); e1 = Vector((x1, y1)) - dv.normalized() * END_SHORT
    pl = L.sp(x0 + (e1.x - x0) * w, y0 + (e1.y - y0) * w)
    pf = L.toward((e1.x, e1.y), L.TOS_COL)
    fc = L.toward((e1.x, e1.y), CAM[:2])                    # toward the lens
    dd = ((fc - pf + 180.0) % 360.0) - 180.0
    pf = pf + math.copysign(min(CHEAT, abs(dd)), dd)
    v, s = L.vs(F, pl, pf)
    reach_n = L.mix_hand(dict(hand=(0.20, 0.80), elbow=None, hand_shape="open"), dict(hand=REACH_N, elbow=None, hand_shape="open"), w)
    reach_f = L.mix_hand(dict(hand=(0.15, 0.85), elbow=None, hand_shape="open"), dict(hand=REACH_F, elbow=None, hand_shape="open"), w)
    pose = dict(expr="sc06_shout", blink=0, lean=LEAN[0] + LEAN[1] * w + 1.5 * pull, arm_n=reach_n, arm_f=reach_f,
                arm_r=reach_n, arm_l=reach_f, head=(0.0, 6.0, 0.0, 0.0))
    pose.update(talk("praew", g, "firm"))
    L.stand(b, pl, face=pf, view=v, s=s, **pose)
    # Tos: twists away from her (eased, starting a beat after she moves)
    a = F.d_tosb
    tl = L.sp(*L.TOS_COL)
    wt = L.ease(tau, tw + 0.10, tw + 0.55)
    tf = 245.0 + 40.0 * wt                                  # (the tug moves his lean only: a facing change could flip his drawing)
    v, s = L.vs(F, tl, tf)
    tp = L.tos_pose(v, s, "panicked", spec="tos_bleed")
    tp.update(blink=C.blink("d_tosb", t), lean=-6.0 - 1.2 * pull, head=(TOS_AWAY * wt, -4.0, 0.0, 0.0))
    L.stand(a, tl, face=tf, view=v, s=s, **tp)
    # James: backs off a step, east
    j = F.d_james
    wj = L.ease(tau, tw + 0.15, tw + 0.75)
    (jx0, jy0), (jx1, jy1) = JAMES_OFF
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
