"""S121 (A)  lead-in to 'แล้วโทรศัพท์ก็สั่น'  -- CU Kong at the pier, the dark phone pressed to his chest (as S119 left
it): it buzzes twice in the glove (2 px jitter), the screen lights and throws cool light back on his face, and his eyes
go down to it.  Locked off, 2 % creep."""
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
BUZZ = ((8, 17), (25, 34))          # the two buzzes (shot frames); the sound mix uses the same frames
K_LIT = 8                           # the screen lights on the first buzz
K_EYES = (11, 21)                   # eyes and head go down to it


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    k = int(round(tc * 24)); kp = int(round(tau * 24))
    K_ = L.KM; fd = L.kfd()
    cam = L.orbit(K_, fd, 14.0, 1.86 - 0.04 * u, 2.32)
    F.camera(cam, K_ + fd * 0.18 + Z(2.30), F.pick(45, 34), focus=K_ + Z(2.35), k=3.0, kmax=10)
    lit = smooth(ramp(k, K_LIT, K_LIT + 3))
    glow = 0.10 + 0.90 * lit
    L.phone_light(K_ + fd * 0.48 + Z(1.90), 2.0 + 30.0 * lit)
    L.soft_key(L.orbit(K_, fd, -35.0, 2.4, 3.3), 45.0)
    a = F.d_kong5
    v, s = "front", 1                    # S119's way: the phone hand is the anatomical left in the front drawing
    look = smooth(ramp(kp, *K_EYES))
    # v2 (review): S119's grief until the first buzz, then the listening face (ring eyes) -- no scowl; the look down is a
    # small chin drop (head dy) plus the pupils travelling down inside the rings -- no 13-16 deg head roll (it read as a
    # quizzical head cock); the phone hand lifts a little off the chest to be read (eased with the eyes)
    pose = dict(expr="grief" if kp < K_LIT else "sc05_listen", blink=C.blink("d_kong5", t), head=(0.0, 2.0, 0.0, 0.03 * look),
                gaze=(0.0, 2.2 * look), legs="stand")
    pose.update(L.kong_hands(v, s, "chest", to="look", w=look, glow=glow, buzz=L.buzz(k, BUZZ)))
    L.stand(a, K_, face=facing(fd), view=v, s=s, **pose)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, L.KM + Z(1.2), (F.d_kong5,), glow=0.24)
