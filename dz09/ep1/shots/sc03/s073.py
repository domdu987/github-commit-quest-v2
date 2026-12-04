"""S073 (A)  'เจมส์ / ไรเดอร์ส่งอาหาร'  -- CU profile 55 mm tracking right: James running along the car roof toward the
group, white helmet, visor up, green jacket, `terrified`; chest up (the roof is below the frame)."""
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

LOC = "X1s"; CLASS = "A"; CAST = ["d_james"]
PPD = {"d_james": 480}
JX, Y0 = -15.3, 9.7
Z_ROOF = 2.48


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    a = F.d_james
    z = Z_ROOF                                              # 12-04: measured once (top() on the static set at JX, 7.6)
    cyc = B.take_cached(F, "j", lambda: L.gait9.Run(a.a.spec, "james", phase=0.3))
    y = Y0 - cyc.v * a.a.sc * max(tc, 0.0)
    F.camera(Vector((-18.6, y - 0.10, z + 2.22)), Vector((JX, y - 0.30, z + 1.98)), F.pick(55, 45), focus=Vector((JX, y, z + 2.2)), k=8.0, kmax=22,
             shake=hand_cam(t, 0.15, 1.6))
    B.seq_put(F, a, cyc, max(tau, 0.0), Vector((JX, Y0, z)), L.SOUTH, view="side", upd=dict(expr="terrified", blink=0, visor="up", gaze=(-0.8, 0.0)))
    return L.post_x(flat=dict(AMB=0.72, GLOW=0.36))


def late(F, g, t, u):
    L.fin(F, Vector((JX, 6.0, 3.0)), (F.d_james,), glow=0.28)
