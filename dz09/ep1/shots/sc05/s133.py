"""S133 (B)  'แล้วเดินตามเจมส์ไป'  -- EW long view along the piers (from the south-east, 35 mm): the four in single file
on the dark east side under the deck, James leading, then Praew, Tos, Kong last, walking away to the right toward the
pale glow at the street's far end (piers 250 and 300 between).  Walk cadence 2 steps per 0.92 s (the mix's footsteps
use the same); 3/4-back drawings.  Slow track right."""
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
LOC = "UND"; CLASS = "B"; CAST = ["d_james", "d_praew", "d_tost", "d_kong5"]
WALKERS = (("d_james", 212.0, 0.00, "serious"), ("d_praew", 210.0, 0.23, "worried"), ("d_tost", 208.0, 0.51, "evasive"),
        ("d_kong5", 206.0, 0.37, "grief"))
X_FILE = 7.0


def setup(F):
    L.prep(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    tr = 0.75 * u                          # a slow track after them; Kong (last) starts 7 D away (camdefs v2: >= 35 % frame height)
    F.camera(Vector((X_FILE + 5.0, 201.0 + tr, L.ZG + 2.6)), Vector((X_FILE - 1.8, 213.0 + tr, L.ZG + 1.7)), F.pick(35, 28),          # Kong fully in frame from the first frame
             focus=Vector((X_FILE, 207.5 + tr, L.ZG + 1.6)), k=3.0, kmax=10)
    for key, s0, ph, ex in WALKERS:
        a = getattr(F, key)
        cyc = B.take_cached(F, "w133_" + key, lambda a=a: L.walk_cyc(a.a.spec))
        st = Vector((X_FILE, s0, L.ZG))
        kw = dict(expr=ex, blink=C.blink(key, t))
        if key == "d_james": kw["visor"] = "up"
        loc, s, p = B.seq_put(F, a, cyc, tau + ph, st, L.NORTH_V, view="qb", upd=kw, lock=False)
        if key == "d_kong5":
            p.update(L.kong_hands("qb", s, "fist", glow=0.0)); a.set(**p)
        elif key == "d_tost":
            hp = L.D9.poses("tos_torn", "tos_cross", view="q", s=s)
            for k_ in ("view", "s", "expr"): hp.pop(k_, None)
            p.update(hp); a.set(**p)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, Vector((X_FILE, 209.0, L.ZG)) + Z(1.2), (F.d_james, F.d_praew, F.d_tost, F.d_kong5), glow=0.24)
