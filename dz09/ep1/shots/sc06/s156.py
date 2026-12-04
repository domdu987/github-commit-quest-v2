"""S156 (B)  'ในความมืด / มีเสียงฝีเท้า'  -- W, long lens (50 mm) from inside the site, out through the gap (left of
frame; the hoarding's unlit inner face fills the rest: darkness) to the street under the far lamp (riv lamp 1, the one
whose light comes in through the gap).  Dark and empty; then ONE running silhouette crosses under the lamp from the west
(screen right to left), then FIVE, a ragged bunch.  The runners are flat dark cards with a thin rim (sc06_lib.runners6:
gait9.Sprint phases, on the twos)."""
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
CAM = (27.9, 9.0, 1.55)
LOOK = (28.9, -12.0, 1.25)                                  # street (carriageway) point under lamp 1's pool
LENS = 50
Y_RUN = -11.0                                              # their line along the street (they run east)
# runner index, lateral offset (D, + = nearer the site), time (s) they pass x = LOOK.x
RUN = ((0, 0.0, 1.00), (1, -0.9, 1.92), (2, 0.7, 2.02), (3, -0.2, 2.14), (4, 1.3, 2.22), (5, -1.6, 2.34))


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    F.camera(L.sp(*CAM), L.stp(*LOOK), F.pick(LENS, 40), focus=L.stp(LOOK[0], Y_RUN, 1.3), k=3.0, kmax=10)
    rs = L.runners6(F, 6)
    for i, off, tm in RUN:
        sl = rs[i]
        x = LOOK[0] + sl.v * (tau - tm)
        if abs(x - LOOK[0]) > 18.0:
            sl.hide(); continue
        k = int(math.floor(8.0 * tau / sl.T)) % 8
        sl.put(k, L.stp(x, Y_RUN + off, 0.0), F.cam, flip=True)
    return L.post6("SITE")


def late(F, g, t, u):
    pass
