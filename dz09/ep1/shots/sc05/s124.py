"""S124 (A)  'พ่ออยู่ไหน!'  -- CU Kong (45 mm, from his left front): the phone comes up from in front of him to his left ear
(k 0-8, eased), elbow out; mouth shut, eyes wide; he listens.  The screen's cool light rides up his cheek with it."""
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
LOC = "UND"; CLASS = "A"; CAST = ["d_kong5"]
K_UP = (0, 8)


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    k = int(round(tc * 24)); kp = int(round(tau * 24))
    K_ = L.KM; fd = L.kfd(); left = Vector((-fd.y, fd.x, 0.0))
    a15 = math.radians(15.0)                # from his front-left: the phone side, so the phone at the ear stays in frame
    cam = K_ + (fd * math.cos(a15) + left * math.sin(a15)) * (2.05 - 0.04 * u) + Z(2.36)
    F.camera(cam, K_ + fd * 0.10 + left * 0.09 + Z(2.27), F.pick(45, 34), focus=K_ + Z(2.40), k=3.0, kmax=10)
    up = smooth(ramp(kp, *K_UP))
    ph = (K_ + fd * 0.48 + Z(1.86)).lerp(K_ + left * 0.26 + fd * 0.06 + Z(2.36), up)
    L.phone_light(ph + fd * 0.06, 9.0)
    L.soft_key(L.orbit(K_, fd, -38.0, 2.4, 3.2), 45.0)
    a = F.d_kong5
    v, s = "front", 1
    pose = dict(expr="sc05_listen", blink=C.blink("d_kong5", t), head=(0.0, 10.0 * (1 - up) + 1.0, 0.0, 0.0),
                gaze=(0.25 * up, 1.0 * (1 - up)), legs="stand")
    pose.update(L.kong_hands(v, s, "look", to="ear", w=up, glow=1.0))
    L.stand(a, K_, face=facing(fd), view=v, s=s, **pose)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, L.KM + Z(1.2), (F.d_kong5,), glow=0.24)
