"""S130 (A)  'ถ้าคุณไปคนเดียว / ตอนนี้'  -- CU Praew (50 mm, from her front right), low and firm (stern), still holding his
pack strap: her arm goes out of frame right toward his back (he is off frame right).  Lip sync from the line; her
head drives a small nod on 'ตอนนี้' (eased, from the words)."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc05_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc05_lib.py")
        sp = importlib.util.spec_from_file_location("sc05_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc05_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS
LOC = "UND"; CLASS = "A"; CAST = ["d_praew", "d_kong5"]


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    k_stop, p_goal, tk, tp, p_start, pd = L.catch_marks(F)
    mouth_z = 2.09                        # measured on the first still (eyes 2.42)
    cam = p_goal + Vector((1.22, 1.19, 0.0)) + Z(mouth_z + 0.14)
    F.camera(cam, p_goal + Vector((0.12, 0.10, 0.0)) + Z(mouth_z + 0.085), F.pick(50, 38), focus=p_goal + Z(mouth_z + 0.2), k=3.0, kmax=10)
    L.soft_key(p_goal + Vector((1.6, 0.4, 0.0)) + Z(3.0), 55.0)
    L.soft_key(p_goal + Vector((-1.4, 1.2, 0.0)) + Z(2.6), 18.0, name="sc05_key2", colour=(0.70, 0.80, 1.0))
    b = F.d_praew
    # the nod on 'ตอนนี้' (scene 20.16-20.78 s): shot f0 = 451 -> shot seconds 1.37-1.99
    nod = smooth(ramp(tau, 1.30, 1.55)) * (1.0 - smooth(ramp(tau, 1.70, 2.00)))
    fdv = L.NORTH_V.copy()
    pose = dict(expr="stern", blink=C.blink("d_praew", t), head=(0.0, -2.0 + 5.0 * nod, 0.0, 0.0), lean=-5.0,
                arm_n=dict(hand=(0.74, 0.02), elbow=None, hand_shape="grip"), arm_f="down", legs="stand")
    pose.update(talk("praew", g, "firm"))              # mouth5: the stern mouth (draw8's D reads as a grin)
    L.stand(b, p_goal, face=facing(fdv), **pose)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    k_stop, p_goal, tk, tp, p_start, pd = L.catch_marks(F)
    L.fin(F, p_goal + Z(1.2), (F.d_praew,), glow=0.24)
