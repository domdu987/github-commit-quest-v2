"""S155 (B)  'แต่เสียงเถียงกัน / ดังเกินไป'  -- W from the back of the bare hall (24 mm, looking south to the street): the
three in a knot at column A, still at it with no words heard (their mouths going, silent under the narration): Tos with
his back on the column twisting the arm away, Praew pulling at it with both gloves, James a step off with his palms up;
Kong apart to the west with the crowbar on his shoulder, watching.  The cutter stands against column A where he left it.
Behind them the bent hoarding panel (the gap, screen right) and the lit street.  A slow push in."""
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
LOC = "SITE"; CLASS = "B"; CAST = ["d_kong6b", "d_tosb", "d_praew", "d_james"]
CAM = (30.0, 15.5, 2.2)
LOOK = (30.6, 4.5, 1.4)                                      # the four centred: James (east) clear of the left edge
LENS = 24
PRAEW = (31.2, 6.9)                                         # east of Tos, side by side with him for this lens (at S151's
                                                            # reach point she stood right in front of him from here)
JAMES = L.JAMES_OFF[1]


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    F.camera(L.sp(CAM[0], CAM[1] - 0.6 * smooth(u), CAM[2]), L.sp(*LOOK), F.pick(LENS, 20), focus=L.sp(30.2, 7.4, 1.6),
             k=3.0, kmax=10)
    B.cutter_stand(F, L.sp(*L.SITE["cutter"]), yaw_deg=L.toward(L.SITE["kong_col"], L.SITE["tos0"]) + 70.0)
    # Tos: back on the column, twisting the arm away (one drawing: the side view the lens gets)
    a = F.d_tosb
    tl = L.sp(*L.TOS_COL)
    tw = math.sin(2 * math.pi * tau / 1.3)
    tf = 285.0 + 8.0 * tw
    v, s = L.vs(F, tl, tf)
    tp = L.tos_pose(v, s, "sc06_shout", spec="tos_bleed")
    tp.update(blink=C.blink("d_tosb", t), lean=-6.0 + 2.0 * tw, head=(0.0, -4.0, 0.0, 0.0))
    tp.update(L.jabber(tau, 1))
    L.stand(a, tl, face=tf, view=v, s=s, **tp)
    # Praew: pulling at the arm with both gloves
    b = F.d_praew
    pl = L.sp(*PRAEW)
    pf = L.toward(PRAEW, L.TOS_COL)
    v, s = L.vs(F, pl, pf)
    pull = 0.5 + 0.5 * math.sin(2 * math.pi * (tau / 1.1 + 0.3))
    hn = dict(hand=(0.78 - 0.18 * pull, 0.42 + 0.05 * pull), elbow=None, hand_shape="grip")
    hf = dict(hand=(0.70 - 0.18 * pull, 0.50 + 0.05 * pull), elbow=None, hand_shape="grip")
    pose = dict(expr="sc06_shout", blink=C.blink("d_praew", t), lean=6.0 - 10.0 * pull, arm_n=hn, arm_f=hf, arm_r=hn, arm_l=hf,
                head=(0.0, 6.0, 0.0, 0.0))
    pose.update(L.jabber(tau, 2))
    L.stand(b, pl, face=pf, view=v, s=s, **pose)
    # James: a step off, palms up, at them
    j = F.d_james
    jl = L.sp(*JAMES)
    jf = L.toward(JAMES, L.TOS_COL)
    v, s = L.vs(F, jl, jf)
    wv = math.sin(2 * math.pi * tau / 0.9)
    hands = dict(hand=(0.45, 0.15 - 0.06 * wv), elbow=None, hand_shape="open")
    jp = dict(expr="sc06_alarm", blink=C.blink("d_james", t), visor="up", lean=-3.0, arm_n=hands,
              arm_f=dict(hands, hand=(0.36, 0.25 - 0.06 * wv)), arm_r=hands, arm_l=hands)
    jp.update(L.jabber(tau, 3))
    L.stand(j, jl, face=jf, view=v, s=s, **jp)
    # Kong: apart, the bar on his shoulder, watching them
    k = F.d_kong6b
    kl = L.sp(*L.SITE["kong"])
    kf = L.toward(L.SITE["kong"], L.TOS_COL)
    v, s = L.vs(F, kl, kf)
    kp_ = L.shoulder_bar(s)
    kp_.update(expr="serious", blink=C.blink("d_kong6b", t), legs="stand", head=(0.0, 4.0, 0.0, 0.0))
    L.stand(k, kl, face=kf, view=v, s=s, **kp_)
    L.point6("sc06_key", L.sp(28.6, 4.6, 3.2), 110.0, colour=(1.0, 0.68, 0.40), radius=0.8)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_kong6b, F.d_tosb, F.d_praew, F.d_james), glow=0.24, col=L.WARM)
