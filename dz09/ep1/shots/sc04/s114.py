"""S114 (A)  'เอาออกมาได้ / เท่านี้'  -- CU Kong under the deck: wet, the crowbar's hook over his left shoulder (the pack), the
cutter hanging from his right hand below the frame; he whispers the line, eyes down (`tired`)."""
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

LOC = "UND"; CLASS = "A"; CAST = ["d_kong4"]


def setup(F):
    L.prep_und(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import under
    M = L.marks(G); K_ = M["kong"]; fd = (M["praew"] - K_); fd.z = 0; fd.normalize()
    cam = L.orbit(K_, fd, 30.0, 1.65 - 0.05 * u, 2.62)                # world units are D (0.6 m)
    F.camera(cam, K_ + fd * 0.20 + Z(2.36), F.pick(50, 45), focus=K_ + Z(2.5), k=3.0, kmax=10, shake=hand_cam(t, 0.03, 0.6))
    under.fill(0.0); under.bounce(under.BOUNCE_W, (K_.x + 3.0, K_.y - 1.0, K_.z + 5.0))
    L.key_light(L.orbit(K_, fd, -20.0, 2.0, 3.4), 90.0)
    a = F.d_kong4
    v, s, d = L.kong_cut(F, K_, facing(fd))
    pose = dict(expr="tired", blink=C.blink("d_kong4", t), head=(0.0, 9.0, 0.0, 0.0), **talk("kong", g, "e")); pose.update(d)   # v2: the smaller flat mouth
    L.stand(a, K_, face=facing(fd), view=v, s=s, **pose)
    return L.post_und(2.05, flat=dict(AMB=0.60, GLOW=0.26))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, L.marks(G)["kong"] + Z(1.2), (F.d_kong4,), glow=0.26)
