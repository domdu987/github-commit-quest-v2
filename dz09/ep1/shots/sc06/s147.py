"""S147 (B)  'เลือดหยดลงพื้น'  -- INSERT low over the dusty slab, 35 mm: a red drop falls into frame and lands and stars on
the concrete (k 6), a second beside it (k 17), a third (k 29); each star stays.  A soft warm light from the gap side
(the sodium shaft's spill)."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc06_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc06_lib.py")
        sp = importlib.util.spec_from_file_location("sc06_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS
LOC = "SITE"; CLASS = "B"; CAST = []
K_HITS = (6, 17, 29)


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    dx, dy = L.SITE["drops"]
    tgt = L.sp(dx, dy, 0.0)
    F.camera(L.sp(dx - 0.55, dy - 0.65, 0.75 - 0.05 * smooth(u)), tgt + Z(0.05), F.pick(35, 28), focus=tgt, k=3.0, kmax=10)
    L.drops(F, tc, L.drop_hits(K_HITS))
    L.point6("sc06_key", L.sp(dx - 1.6, dy - 2.2, 2.2), 45.0, colour=(1.0, 0.66, 0.36), radius=0.8)
    return L.post6("SITE")


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
