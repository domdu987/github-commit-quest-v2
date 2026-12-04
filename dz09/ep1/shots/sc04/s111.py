"""S111 (B)  'ทุกคนวิ่งลง / บันไดเหล็ก / ข้างทางด่วน'  -- W side from the next pier (camdefs.stair_s111, crane down 1 D): the
deck edge, the gate landing and the top two flights bolted to the pier, rain falling past.  The four come off the gate
landing one after another and run down, left to right on flight 0, then back right to left on flight 1 (nearer), out of
the bottom of the frame; the flare's red glow sits over the deck behind them.  Planted on the treads (stair_step)."""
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

LOC = "UND"; CLASS = "B"; CAST = ["d_tost", "d_praew", "d_james", "d_kong4"]
ORDER = (("d_tost", 3.2, "evasive"), ("d_praew", 0.6, "scared"), ("d_james", -1.9, "terrified"), ("d_kong4", -4.4, "serious"))
CAM_Z, LOOK_Z, CRANE = 1.3, -0.8, 1.0                       # v2 (review: was 0.1 / -0.8 / 1.5, level with the flights)
RATE = 5.0                                                  # route points per second (a tread is 0.45 D along, 0.30 D down)


def setup(F):
    L.prep_und(F)


def _tos(s):
    p = L.D9.poses("tos_torn", "tos_cross", view="side", s=s)
    for k in ("view", "s", "expr"): p.pop(k, None)
    return p


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import stair, under
    A = G.T["anchors"]
    p0 = Vector(stair.tread(0, 5)); cy = (A["s_a"] + A["s_b"]) / 2
    F.camera(Vector((p0.x - 6.2, cy + 0.5, CAM_Z - CRANE * u)), Vector((A["x_in"] + 0.6, cy, LOOK_Z - CRANE * u)), F.pick(28, 24),
             focus=p0 + Z(0.5), k=2.5, kmax=10)              # v2: higher, ~17 deg down: deck edge, gate, treads; crane 1.0 D
    under.fill(0.0); under.bounce(260.0, (p0.x - 3.2, cy + 0.6, 1.2))
    pts = L.stair_route(G, 2)
    for key, n0, ex in ORDER:
        a = getattr(F, key); n = n0 + RATE * tau
        if n < 0.0: a.hide(); continue
        kw = dict(expr=ex, blink=C.blink(key, t), lean=10.0)
        if key == "d_kong4": kw["posefn"] = lambda s: B.hang_cutter("side", s)
        elif key == "d_tost": kw["posefn"] = _tos
        elif key == "d_james": kw["visor"] = "up"
        L.stair_step(F, a, pts, min(n, len(pts) - 1.01), **kw)
    return L.post_und(2.05, flat=dict(AMB=0.55, GLOW=0.24), RAIN=0.2)


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, Vector(G.T["landings"][1]) + Z(1.0), (F.d_tost, F.d_praew, F.d_james, F.d_kong4), glow=0.26)
