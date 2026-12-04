"""S113 (A)  'ของเหลือ / แค่นี้เองเหรอ'  -- MCU Praew under the deck: the red pouch open in both hands at her chest, she
looks down into it and whispers the line without looking up; James soft behind her.  Slow push (4 %)."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc04_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc04_lib.py")
        sp = importlib.util.spec_from_file_location("sc04_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc04_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS

LOC = "UND"; CLASS = "A"; CAST = ["d_praew", "d_james"]


def setup(F):
    L.prep_und(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import under
    M = L.marks(G); P_ = M["praew"]; fd = (M["kong"] - P_); fd.z = 0; fd.normalize()
    cam = L.orbit(P_, fd, 24.0, 2.25 - 0.09 * u, 2.25)                # world units are D (0.6 m)
    F.camera(cam, P_ + Z(2.05), F.pick(50, 45), focus=P_ + Z(2.1), k=3.0, kmax=10, shake=hand_cam(t, 0.03, 0.7))
    under.fill(0.0); under.bounce(under.BOUNCE_W, (P_.x + 3.0, P_.y - 1.0, P_.z + 5.0))
    L.key_light(L.orbit(P_, fd, -25.0, 2.2, 3.1), 90.0)
    a = F.d_praew
    look = smooth(ramp(tau, 0.0, 0.35))
    pose = dict(expr="grief", blink=C.blink("d_praew", t), head=(0.0, 13.0 * look, 0.0, 0.0), lean=4.0,
                arm_r=dict(hand=(-0.10, 0.46), elbow=None, hand_shape="grip"), arm_l=dict(hand=(-0.10, 0.50), elbow=None, hand_shape="grip"),
                prop_r=dict(type="medbag", loop=False), **talk("praew", g, "o"))   # round mouth: dismay, not a smile
    L.stand(a, P_, face=facing(fd), view="front", s=1, **pose)
    j = F.d_james; jp = M["james"]
    L.stand(j, jp, face=facing((M["kong"] - jp).normalized()), expr="worried", blink=C.blink("d_james", t), visor="up", arm_n="down", arm_f="down")
    return L.post_und(2.05, flat=dict(AMB=0.60, GLOW=0.26))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, L.marks(G)["praew"] + Z(1.2), (F.d_praew, F.d_james), glow=0.26)
