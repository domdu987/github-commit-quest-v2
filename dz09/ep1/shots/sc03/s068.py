"""S068 (A)  'ก้องชะงัก / หนีตอนนี้ / ยังทัน'  -- CU 66 mm, slow push, from the shoulder south of him: Kong stopped between the
truck (behind him, beacons turning) and the wreck.  He stares past the lens at the horde (front), turns to look back at
the truck (profile), comes back toward the wreck and sets his jaw (`alarmed` -> `serious`)."""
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

LOC = "X1s"; CLASS = "A"; CAST = ["d_kong"]
PPD = {"d_kong": 420}
KL = (-19.6, 8.0, 0.0)


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    head = Vector(KL) + Z(2.50)
    F.camera(Vector((-19.95, 4.35 + 0.30 * smooth(u), 2.32)), head + Z(-0.12), F.pick(66, 50), focus=head, k=8.0, kmax=22, shake=hand_cam(t, 0.08, 0.9))
    if tau < 0.84: face, ex, gz = 0.0, "alarmed", (0.0, 0.0)
    elif tau < 0.96: face, ex, gz = 42.0, "alarmed", (0.6, 0.0)
    elif tau < 2.06: face, ex, gz = 116.0, "alarmed", (0.0, 0.0)
    elif tau < 2.20: face, ex, gz = 42.0, "serious", (-0.6, 0.0)
    else: face, ex, gz = -12.0, "serious", (0.0, 0.15)
    v, s, cut = L.kong_cut(F, KL, face)
    F.d_kong.set(loc=KL, face=face, view=v, s=s, expr=ex, gaze=gz, blink=C.blink("d_kong", t), legs="stand", lean=2.0, **cut)
    F.d_kong.a.walk_lock = None
    F.d_kong.breath = 0.014 * math.sin(t * 6.0)
    return L.post_x()


def late(F, g, t, u):
    L.fin(F, Vector(KL) + Z(1.2), (F.d_kong,), glow=0.26)
