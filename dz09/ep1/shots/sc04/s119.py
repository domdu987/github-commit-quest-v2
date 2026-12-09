"""S119 (A)  'ก้องมองโทรศัพท์'  -- M Kong, half turned from the others: the phone comes up from the thigh pouch, its screen
lights his face from below, then he tilts it into his chest to hide the light (phone_chest).  Praew and James soft
behind him."""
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

LOC = "UND"; CLASS = "A"; CAST = ["d_kong4", "d_praew", "d_james"]
T_UP, T_LOOK, T_HIDE = 0.30, 0.62, 0.90


def setup(F):
    L.prep_und(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import under
    M = L.marks(G); K_ = M["kong"]
    fd = Vector((0.80, -0.60, 0.0)).normalized()             # half turned away from Praew (+s), toward the open side
    cam = L.orbit(K_, fd, 18.0, 2.70 - 0.08 * u, 2.35)                # world units are D (0.6 m)
    F.camera(cam, K_ + Z(2.10), F.pick(40, 35), focus=K_ + Z(2.2), k=3.0, kmax=10, shake=hand_cam(t, 0.03, 0.7))
    under.fill(0.0); under.bounce(under.BOUNCE_W * 0.8, (K_.x + 3.0, K_.y - 1.0, K_.z + 5.0))
    up = smooth(ramp(tau, 0.0, T_UP)); hide = smooth(ramp(tau, T_LOOK, T_HIDE))
    hand = (0.10 + (-0.30 - 0.10) * up + (-0.42 + 0.30) * hide, 0.95 + (0.18 - 0.95) * up + (0.14 - 0.18) * hide)   # v2: phone above the caption
    glow = 0.35 + 0.65 * up
    ph = K_ + fd * 0.55 + Z(1.75 + 0.42 * up - 0.08 * hide)
    L.key_light(ph, (30.0 * up) * (1.0 - 0.75 * hide), colour=(0.78, 0.88, 1.0), radius=0.06, name="sc04_phone_light")
    a = F.d_kong4
    pose = dict(expr="grief" if hide > 0.5 else "serious", blink=C.blink("d_kong4", t), head=(0.0, 4.0 + 12.0 * up + 4.0 * hide, 0.0, 0.0),
                arm_l=dict(hand=hand, elbow=None, hand_shape="press" if hide > 0.5 else "grip"), prop_l=dict(type="phone", glow=glow),
                arm_r="hold_cutter", prop_r=dict(type="cutter", bars=3, wet=True))
    L.stand(a, K_, face=facing(fd), view="front", s=1, **pose)
    for key, m in (("d_praew", "praew"), ("d_james", "james")):
        b = getattr(F, key); p_ = M[m]
        kw = dict(expr="worried", blink=C.blink(key, t))
        if key == "d_james": kw["visor"] = "up"
        L.stand(b, p_, face=facing((K_ - p_).normalized()), arm_n="down", arm_f="down", arm_r="down", arm_l="down", **kw)
    return L.post_und(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, L.marks(G)["kong"] + Z(1.2), (F.d_kong4, F.d_praew, F.d_james), glow=0.24)
