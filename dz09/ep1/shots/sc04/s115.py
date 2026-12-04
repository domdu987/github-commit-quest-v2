"""S115 (A)  'ถ้ามีคนเจ็บหนัก'  -- OTS: over Kong's wet shoulder and the crowbar hook onto Praew; she looks up at him and
says the first half, level."""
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

LOC = "UND"; CLASS = "A"; CAST = ["d_kong4", "d_praew"]


def setup(F):
    L.prep_und(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import under
    M = L.marks(G); K_ = M["kong"]; P_ = M["praew"]
    fk = (P_ - K_); fk.z = 0; fk.normalize(); rk = Vector((fk.y, -fk.x, 0.0))
    if rk.x < 0: rk = -rk
    cam = K_ - fk * (1.30 - 0.05 * u) + rk * 1.05 + Z(2.55)           # world units are D (0.6 m); clear of his head
    F.camera(cam, P_ + rk * 0.10 + Z(2.22), F.pick(40, 35), focus=P_ + Z(2.3), k=3.0, kmax=10, shake=hand_cam(t, 0.03, 0.6))
    under.fill(0.0); under.bounce(under.BOUNCE_W, (P_.x + 3.0, P_.y - 1.0, P_.z + 5.0))
    L.key_light(P_ - fk * 1.8 + rk * 0.8 + Z(3.2), 90.0)
    k = F.d_kong4
    v, s, d = L.kong_cut(F, K_, facing(fk))
    kw = dict(expr="tired", blink=0); kw.update(d)
    L.stand(k, K_, face=facing(fk), view=v, s=s, **kw)
    a = F.d_praew
    L.stand(a, P_, face=facing(-fk), expr="serious", blink=C.blink("d_praew", t), head=(0.0, -7.0, 0.0, 0.0),
            arm_n=dict(hand=(0.10, 0.95), elbow=None), prop_n=dict(type="medbag"), arm_f="down", arm_r="down",
            arm_l=dict(hand=(0.10, 0.95), elbow=None), prop_l=dict(type="medbag"), **talk("praew", g, "e"))   # flat wide mouth: grave, not a smile
    return L.post_und(2.05, flat=dict(AMB=0.60, GLOW=0.26))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, L.marks(G)["praew"] + Z(1.2), (F.d_kong4, F.d_praew), glow=0.26)
