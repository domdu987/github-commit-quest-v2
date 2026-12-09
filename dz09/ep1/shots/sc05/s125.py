"""S125 (A)  'เขาพาหนู / ขึ้นรถอพยพ / บอกว่าจะไปท่าเรือ'  -- OTS past Kong's left ear and the phone's glowing edge (his head
soft in the foreground, right edge): Praew and James have stopped and watch him, hearing the small voice; Tos stands
apart, arms crossed.  Nobody moves but for breath (slow head drift, 0.3 deg) and the drips.  Focus on Praew.
v2 (review): the camera 1.15 to his left and panned 2.6 deg right (was 0.95: his hair touched her cheek) and Kong in the qb drawing it sees
(v1 forced 'back', where the ear hand hid inside his head: no call on screen): his left elbow out at shoulder height on
the camera side, the phone's lit edge at the rim of his head; the phone light 25 W (was 5) on his hair and her cheek."""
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
LOC = "UND"; CLASS = "A"; CAST = ["d_kong5", "d_praew", "d_james", "d_tost"]


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    K_ = L.KM; fd = L.kfd(); left = Vector((-fd.y, fd.x, 0.0))
    cam = K_ - fd * (1.90 + 0.05 * u) + left * 1.15 + Z(2.65)          # Praew clear of his head
    # v2: aimed 2.6 deg further right than v1's (7.6, 196.5) so Kong's head keeps v1's place at the right edge (centre ~18.5 deg
    # off the axis, the half-width 16 deg) while the wider camera opens ~0.1 of the frame between his head and her face, and
    # Tos stays in at the left (13 deg; at left 1.30 with a 4 deg pan he was half out of frame)
    F.camera(cam, Vector((7.36, 196.365, L.ZG + 2.0)), F.pick(35, 28), focus=L.PM + Z(2.0), k=3.0, kmax=10)
    L.phone_light(K_ + left * 0.28 + fd * 0.14 + Z(2.36), 25.0)
    L.soft_key(Vector((4.2, 196.2, L.ZG + 3.1)), 70.0)                  # the street's spill from the pier side, on their faces
    a = F.d_kong5
    v, s = L.vs(F, K_, facing(fd))        # qb, his left (the phone) side to the camera
    br = math.sin(2 * math.pi * tau / 3.6)
    pose = dict(expr="sc05_listen", blink=C.blink("d_kong5", t), head=(0.0, 1.0 + 0.3 * br, 0.0, 0.0), legs="stand")
    pose.update(L.kong_hands(v, s, "ear_out", glow=1.0))
    L.stand(a, K_, face=facing(fd), view=v, s=s, **pose)
    hd = dict(praew=(0.0, 2.0 + 0.3 * math.sin(2 * math.pi * tau / 3.1 + 1.0), 0.0, 0.0),
              james=(0.0, 1.0 + 0.3 * math.sin(2 * math.pi * tau / 3.4 + 2.0), 0.0, 0.0),
              tos=(0.0, 6.0, 0.0, 0.0))
    L.others(F, t, g, expr=dict(praew="worried", james="sad"), heads=hd, tos_expr="evasive")
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, L.PM + Z(1.2), (F.d_kong5, F.d_praew, F.d_james, F.d_tost), glow=0.24)
