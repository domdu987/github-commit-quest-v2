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
    # v2 (review): nearly square on (4 deg, not 16: the orbit slid the face card off the body-axis aim) at 1.0 D, aimed
    # at z 2.285: both eyes at y ~0.27, the mouth at ~0.58 (above the caption band); the phone may stay out of frame
    # (v2 check: at camera z 2.35 / aim 2.33 the 'frown' sat at y 0.63-0.66, on the caption band's top: both 0.045 lower)
    cam = L.orbit(K_, fd, 4.0, 1.0 - 0.02 * u, 2.305)
    F.camera(cam, K_ + fd * 0.10 + Z(2.285), F.pick(50, 38), focus=K_ + fd * 0.12 + Z(mouth_z), k=3.0, kmax=10)
    L.phone_light(K_ + left * 0.28 + fd * 0.10 + Z(2.36), 6.0)
    L.soft_key(L.orbit(K_, fd, -38.0, 2.0, 3.0), 40.0)
    lvl = 0.55 * smooth(ramp(kp, *K_OPEN)) * (1.0 - smooth(ramp(kp, *K_SHUT)))
    a = F.d_kong5
    v, s = "front", 1
    # v2: 'sc05_hold' (oval eyes; grief's 'down' eye drew a T at this scale), and no blink (it landed on the open 'o')
    pose = dict(expr="sc05_hold", blink=0, head=(0.0, 2.0, 0.0, 0.0), legs="stand")
    if lvl > 0.0: pose["mouth"] = ("o", lvl)
    pose.update(L.kong_hands(v, s, "ear", glow=1.0))
    L.stand(a, K_, face=facing(fd), view=v, s=s, **pose)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, L.KM + Z(1.2), (F.d_kong5,), glow=0.24)
