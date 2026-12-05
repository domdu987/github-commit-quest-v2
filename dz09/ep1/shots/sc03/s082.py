"""S082 (B)  'เต็มถนน'  -- W low 35 mm locked, behind the rescue truck as it rolls the last half metre and stops, brake
lamps flaring: in its headlights the box truck across every lane, the gate and the stair lamp at the barrier."""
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

LOC = "CAB"; CLASS = "B"; CAST = []


def setup(F):
    L.prep_cab(F, ext=True, brake=1.0)


def frame(F, g, t, u):
    import x2
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    A = G.x2
    q = ease_out(ramp(tc, 0.0, 0.55), 2.2)
    x2.move_truck(F.A, x2.TRUCK["s"] - 0.45 * (1 - q), x2.TRUCK["o"], x2.TRUCK["yaw"])
    x2.brake(1.0 if tc < 0.95 else 0.55)
    tr = Vector(A["truck_rear"]); f = Vector(A["truck_fwd"]); r = Vector(A["truck_right"])
    F.camera(tr - f * 0.6 + r * 4.3 + Z(0.9), Vector(A["lorry_side_mid"]) + Vector((-2.5, 0, -1.2)), F.pick(35, 30), focus=Vector(A["lorry_side_mid"]),
             k=2.0, kmax=10, shake=hand_cam(t, 0.03, 0.6))
    return L.post_cab(1.6, lift_kind="x")


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
