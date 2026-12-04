"""S127 (A)  'ก้องยังไม่ทันรับปาก'  -- ECU Kong's mouth (50 mm close, not a long lens): the phone still at his ear; his
mouth opens to answer, the round 'พ่อ' shape (k 10-16, eased), and no sound comes; it closes again (k 26-34)."""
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
K_OPEN = (10, 16); K_SHUT = (26, 34)


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    kp = int(round(tau * 24))
    K_ = L.KM; fd = L.kfd(); left = Vector((-fd.y, fd.x, 0.0))
    mouth_z = 2.255                       # measured on the first still (eyes 2.44)
    cam = L.orbit(K_, fd, 16.0, 0.78 - 0.02 * u, mouth_z + 0.02)
    F.camera(cam, K_ + fd * 0.10 + Z(mouth_z - 0.035), F.pick(50, 38), focus=K_ + fd * 0.12 + Z(mouth_z), k=3.0, kmax=10)
    L.phone_light(K_ + left * 0.28 + fd * 0.10 + Z(2.36), 6.0)
    L.soft_key(L.orbit(K_, fd, -38.0, 2.0, 3.0), 40.0)
    lvl = 0.55 * smooth(ramp(kp, *K_OPEN)) * (1.0 - smooth(ramp(kp, *K_SHUT)))
    a = F.d_kong5
    v, s = "front", 1
    pose = dict(expr="grief", blink=C.blink("d_kong5", t), head=(0.0, 2.0, 0.0, 0.0), legs="stand")
    if lvl > 0.0: pose["mouth"] = ("o", lvl)
    pose.update(L.kong_hands(v, s, "ear", glow=1.0))
    L.stand(a, K_, face=facing(fd), view=v, s=s, **pose)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, L.KM + Z(1.2), (F.d_kong5,), glow=0.24)
