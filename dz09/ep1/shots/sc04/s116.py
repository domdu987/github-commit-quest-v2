"""S116 (A)  'เราอาจช่วยไม่ได้'  -- INSERT Tos's crossed arms (Praew's line goes on over it): his right hand clamped round
the left forearm, the torn navy cuff dark and wet under his fingers (tos_soaked); his chest breathing, rain."""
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

LOC = "UND"; CLASS = "A"; CAST = ["d_toss"]


def setup(F):
    L.prep_und(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import under
    M = L.marks(G); T_ = M["tos"]; fd = (M["kong"] + Vector((3.0, 1.0, 0.0)) - T_); fd.z = 0; fd.normalize()
    cam = L.orbit(T_, fd, 12.0, 1.40 - 0.05 * u, 1.52)                # world units are D (0.6 m); the arms, not the face
    F.camera(cam, T_ + Z(1.38), F.pick(50, 45), focus=T_ + Z(1.6), k=3.0, kmax=10, shake=hand_cam(t, 0.03, 0.8))
    under.fill(0.0); under.bounce(under.BOUNCE_W, (T_.x + 3.0, T_.y - 1.0, T_.z + 5.0))
    L.key_light(L.orbit(T_, fd, -30.0, 2.0, 3.0), 80.0)
    a = F.d_toss
    p = L.D9.poses("tos_soaked", "tos_cross", view="front", expr="evasive"); p.pop("view", None); p.pop("s", None)
    p["blink"] = C.blink("d_tos", t); p["lean"] = 1.5 * math.sin(2 * math.pi * tau / 1.6)
    L.stand(a, T_, face=facing(fd), view="front", s=1, **p)
    return L.post_und(2.05, flat=dict(AMB=0.60, GLOW=0.26))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, L.marks(G)["tos"] + Z(1.0), (F.d_toss,), glow=0.24)
