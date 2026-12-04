"""S136 (A)  'เปิดไม่ได้!'  -- M through the bars from the street, 42 mm, the lens a pace off the leaf: the guard (navy cap,
pale blue shirt, tie, moustache; the torch hanging OFF in his right hand) stands a step inside, framed in the gap between
two soft bars, the top rail across the top of the frame.  On the line his left palm comes up (eased from the line's
start, one small push on the stress); shout face (eyes squint, mouth shut between syllables, the "firm" lip-sync mouth
on them).  Behind him the families sit on the wet forecourt and three stand under the lit canopy."""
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
LOC = "RIV"; CLASS = "A"; CAST = ["d_guard"]
GM = (1.016, 1.9)                                          # the guard, centred in the gap between bars 14 and 15


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    tw = W("เปิดไม่ได้!") - T0(F)                           # the line's start in shot time (the cut is on it)
    cam = L.gp(GM[0] + 0.08, -1.0, 1.95)
    F.camera(cam + Vector((0.0, 0.03 * smooth(u), 0.0)), L.gp(GM[0] + 0.08, GM[1], 2.15), F.pick(42, 34),
             focus=L.gp(GM[0], GM[1] - 0.2, 2.5), k=3.0, kmax=10)
    a = F.d_guard
    loc = L.gp(*GM)
    up = L.ease(tau, tw - 0.12, tw + 0.30)                  # the palm comes up from the line's start
    push = L.ease(tau, tw + 0.42, tw + 0.56) * (1.0 - L.ease(tau, tw + 0.62, tw + 0.86))
    palm = L.mix_hand(dict(hand=(0.20, 0.62), elbow=None, hand_shape="open"),
                      dict(hand=(0.30, -0.34), elbow=None, hand_shape="open"), up)
    palm["hand"] = (palm["hand"][0] + 0.05 * push, palm["hand"][1] - 0.03 * push)
    torch = dict(hand=(-0.05, 0.90), elbow=None, hand_shape="grip")
    pose = dict(expr="sc06_shout", blink=C.blink("d_guard", t), lean=2.0 + 3.0 * up + 1.5 * push,
                head=(0.0, -3.0 * up, 0.0, 0.0), arm_r=torch, prop_r=dict(type="torch"), arm_l=palm)
    pose.update(talk("guard", g, "firm"))
    L.stand(a, loc, face=0.0, view="front", s=1, **pose)
    L.crowd_put(F, lift=0.0)
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_0", (F.d_guard,), glow=0.22, col=L.WARM)
