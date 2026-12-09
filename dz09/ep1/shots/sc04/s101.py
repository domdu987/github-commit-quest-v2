"""S101 (B)  'แต่แบกไปได้ / แค่ 4 อย่าง'  -- INSERT, a slow truck right across the shelves, shutter up, the strip lamps
on: trauma bag, defibrillator, oxygen, rope, stretcher, helmets, extinguisher, the charger with its empty slot, and
standing proud of the wall the four things that can go: cutter, crowbar in its clips, chest radio, the red pouch."""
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

LOC = "CAB"; CLASS = "B"; CAST = []


def setup(F):
    L.prep_cab4(F, ext=False, shutter=1.0)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    x = -0.45 + 0.80 * smooth(u)
    F.camera(L.cw((x, -0.80, G.FL + 2.05)), L.cw((x + 0.05, cab.Y0 - 0.5, G.FL + 1.95)), F.pick(35, 30),
             focus=L.cw((x, cab.Y0 - 0.4, G.FL + 2.0)), k=6.0, kmax=18, clip=0.02, shake=hand_cam(t, 0.03, 0.7))
    return L.post_cab(1.8, rain=False)


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
