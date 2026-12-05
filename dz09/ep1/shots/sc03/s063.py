"""S063 (B)  'พลิกตะแคง'  -- MW low 35 mm, slow push: the car on its side from the shoulder north of its nose (underside,
tyres in the air, steam, the briefcase in its puddle); Praew braced at the empty windscreen frame, hauling in heaves,
her back to the lens (she faces the wreck)."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc03_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc03_lib.py")
        sp = importlib.util.spec_from_file_location("sc03_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc03_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS

LOC = "X1s"; CLASS = "B"; CAST = ["d_praew"]


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    nz, ws = G.nose, G.ws
    p = smooth(u)
    F.camera(Vector((nz.x + 2.1 - 0.12 * p, nz.y + 3.75 - 0.38 * p, 1.15)), Vector((ws.x - 0.35, ws.y + 0.75, 1.35)), F.pick(35, 30),
             focus=G.pm + Z(1.4), k=4.0, kmax=14, shake=hand_cam(t, 0.03, 0.6))
    L.haul(F, tau)
    return L.post_x()


def late(F, g, t, u):
    L.fin(F, F.d_geo.pm + Z(1.0), (F.d_praew,))
