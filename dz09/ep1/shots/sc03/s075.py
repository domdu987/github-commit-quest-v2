"""S075 (A)  'แต่ที่ตามหลังมา / คือน้องของก้อง'  -- M long lens from where Kong stands by the wreck (the plan's dark shoulder at the frame edge is left
out: at 150 mm it was only blur): on the roof of the SUV where scene 02 left him, the junior, infected, crouched; the shout
draws him round: profile -> three-quarter -> full face on twos, red pupils; 3 % push on the last words.
(The plan's bus roof is 75 m up the road; scene 02 put him on this roof.)"""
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

LOC = "X1s"; CLASS = "A"; CAST = ["d_jun"]
PPD = {"d_jun": 480}
JX, JY = -9.8, 17.2
CAM = Vector((-20.3, 0.2, 2.6))


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    z = B.take_cached(F, "top", lambda: L.top(F, JX, JY))
    jl = Vector((JX, JY, z))
    head = jl + Z(1.55)
    push = 1.0 + 0.03 * smooth(ramp(tc, 1.1, 2.4))
    F.camera(CAM, head + Z(0.10), F.pick(150, 120) * push, focus=head, k=10.0, kmax=26, shake=hand_cam(t, 0.02, 0.7))
    f0 = L.face_to(jl, CAM)
    if tau < 0.50: face, ex = f0 + 100.0, "searching"
    elif tau < 0.66: face, ex = f0 + 38.0, "searching"
    elif tau < 1.10: face, ex = f0 + 38.0, "z_snarl"
    else: face, ex = f0, "z_snarl_o" if int(tau * 6) % 4 == 0 else "z_snarl"
    tw = 1.5 * math.sin(tau * 9.0)
    L.stand(F.d_jun, jl, face=face, expr=ex, blink=0, legs="crouch", hip=(0.0, 0.45), lean=14.0 + tw, head=(0, -6, 0.03, 0.0),
            **L.both("claw"))
    return L.post_x()


def late(F, g, t, u):
    L.fin(F, Vector((JX, JY, 3.0)), (F.d_jun,), glow=0.30)
