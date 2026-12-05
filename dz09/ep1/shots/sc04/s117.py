"""S117 (A)  'โรงพยาบาลอยู่ข้างหน้า'  -- CU James, visor up, pointing ahead (screen right, along the street under the deck),
whispering fast, almost cheerful."""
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

LOC = "UND"; CLASS = "A"; CAST = ["d_james"]


def setup(F):
    L.prep_und(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    import under
    M = L.marks(G); J = M["james"]
    fd = Vector((0.55, 0.83, 0.0)).normalized()
    cam = J + Vector((2.3 - 0.06 * u, 0.34, 2.37))                     # world units are D (0.6 m); v2: pedestal down 0.25, back 0.3
    F.camera(cam, J + Vector((0.0, 0.20, 1.93)), F.pick(45, 40), focus=J + Z(2.45), k=3.0, kmax=10, shake=hand_cam(t, 0.035, 0.8))
    # (v2 check: aimed at z 2.17 the mouth cleared the caption but the pointing arm sat in it; 0.24 D lower tilt lifts both)
    under.fill(0.0); under.bounce(under.BOUNCE_W, (J.x + 3.0, J.y - 1.0, J.z + 5.0))
    L.key_light(J + Vector((1.5, -1.3, 3.3)), 90.0)
    a = F.d_james
    L.stand(a, J, face=facing(fd), expr="cheerful", blink=C.blink("d_james", t), visor="up", head=(0.0, -3.0, 0.0, 0.0),
            arm_n="point", arm_f="down", **talk("james", g))
    return L.post_und(2.05, flat=dict(AMB=0.60, GLOW=0.26))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, L.marks(G)["james"] + Z(1.2), (F.d_james,), glow=0.26)
