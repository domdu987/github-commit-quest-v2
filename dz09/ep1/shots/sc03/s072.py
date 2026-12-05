"""S072 (A, James)  'พี่! / รอผมด้วย!'  -- M low 45 mm, from the shoulder up at the roof of the stopped car beside the wreck:
James, visor up, green jacket, no box, turned to the group, waves one arm and shouts (lip sync)."""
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

LOC = "X1s"; CLASS = "A"; CAST = ["d_james"]
PPD = {"d_james": 360}
JX, JY = -15.3, 7.6
Z_ROOF = 2.48
CAM, LENS = (-18.25, 5.75, 1.05), 50                      # 12-04: closer and tighter (knees up), puppets lit


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    z = Z_ROOF                                              # 12-04: measured once (top() on the static set); a ray cast here could
                                                            # meet cards left by the shot before when both run in one process
    jl = Vector((JX, JY, z))
    F.camera(Vector(CAM), jl + Z(1.50), F.pick(LENS, LENS - 7), focus=jl + Z(2.2), k=4.0, kmax=14, shake=hand_cam(t, 0.06, 0.9))
    m = talk("james", g, "o")                               # v3: round mouth (dismay); the D mouth read as a grin
    w = dict(hand=(0.85 + 0.20 * math.sin(2 * math.pi * 2.0 * tau), -0.95), elbow=None, hand_shape="open")   # v3: a 2 Hz wave clear of
                                                                                                           # the helmet (no 6 Hz toggle)
    L.stand(F.d_james, jl, to=(-20.6, -2.5, 0.0), expr="terrified", blink=C.blink("d_james", t), legs="wide", lean=6.0,
            visor="up", arm_n=w, arm_f="down", arm_r=w, arm_l="down", **m)
    return L.post_x(flat=dict(AMB=0.78, GLOW=0.38))


def late(F, g, t, u):
    L.fin(F, Vector((JX, JY, 3.0)), (F.d_james,), glow=0.28)
