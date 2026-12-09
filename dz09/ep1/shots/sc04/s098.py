"""S098 (B)  'ฝูงกระแทกรถ / ไม่หยุด'  -- W, high three-quarter from behind the truck's median side: a dozen infected
beat on its right side and its tailgate, each in his own rhythm; the truck rocks on its springs.  Light bar dark."""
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

LOC = "CAB"; CLASS = "B"; CAST = [k for k, *_ in L.BANG]
HITS = [0.06, 0.29, 0.47, 0.71, 0.90, 1.13, 1.36, 1.55, 1.78]


def setup(F):
    L.prep_cab4(F, ext=True)


def frame(F, g, t, u):
    import x2
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    x2.move_truck(F.A, x2.TRUCK["s"], x2.TRUCK["o"], x2.TRUCK["yaw"])
    A = G.x2; tr = Vector(A["truck"]); f = Vector(A["truck_fwd"]); r = Vector(A["truck_right"])
    spots = B.take_cached(F, "spots", lambda: [(k, ph) + L.bang_spot(F, G, sd, uu, vv) for k, sd, uu, vv, ph in L.BANG])
    loc = tr + r * 7.4 - f * 9.0 + Z(5.6)
    look = tr + r * 0.6 - f * 0.4 + Z(1.5)
    F.camera(loc.lerp(look, 0.05 * smooth(u)), look, F.pick(30, 26), focus=tr + r * 2.0 + Z(1.5), k=3.0, kmax=12, shake=hand_cam(t, 0.03, 0.6))
    for key, ph, p, fc in spots:
        L.bang(F, getattr(F, key), p, fc, tau, ph)
    L.rock(F, tc, HITS)
    return L.post_cab(1.6, lift_kind="x", flat=dict(AMB=0.80, GLOW=0.40))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, Vector(G.x2["truck_right_side"]) + Z(1.2), ())
