"""S081 (B)  'แต่ข้างหน้า / รถบรรทุกขวาง'  -- POV 24 mm locked to the cab, through the windscreen, wipers beating: Kong's
and James's backs at the edges; the truck runs up the gap and brakes as the box truck slewed across every lane comes
up in the headlights."""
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

LOC = "CAB"; CLASS = "B"; CAST = ["d_kong", "d_james"]
S_A, S_B, DUR = 172.0, 192.9, 2.33


def setup(F):
    L.prep_cab(F, truck=(S_A, -16.9, math.radians(-2.0)), ext=False, wip=0.0)


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    q = min(max(tc, 0.0) / DUR, 1.0)
    cab.drive(F.A, S_A + (S_B - S_A) * (1 - (1 - q) ** 2), -16.9, math.radians(-2.0))
    bpy.context.view_layer.update()
    cab.wipers(max(tc, 0.0) + 0.2)
    dip = 0.05 * smooth(ramp(q, 0.55, 1.0))
    F.camera(L.cw((0.05, -0.75, G.FL + 2.42)), L.cw((0.0, 6.0, G.FL + 1.85 - dip)), F.pick(24, 22), focus=L.cw((0, 14, 1.5)), k=2.0, kmax=10, clip=0.02,
             shake=hand_cam(t, 0.10 * (1 - q) + 0.02, 3.0))
    L.seat(F, F.d_kong, "drv", expr="alarmed", **L.WHEEL)
    L.seat(F, F.d_james, "pas", expr="terrified", visor="up")
    return L.post_cab(1.7)


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
