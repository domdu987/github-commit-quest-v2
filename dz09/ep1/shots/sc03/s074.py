"""S074 (A)  'กระโดดลงจากหลังคารถ'  -- MW low 24 mm locked, side-on: James off the boot of the car to the road (anticipation
crouch, five frames of air, landing crouch, feet planted) and two running steps toward the group, left to right."""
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
A0 = Vector((-15.4, 4.55, 0.0))
DIR = Vector((-0.35, -0.94, 0.0)).normalized()
DIST, LENS = 4.5, 28                                        # 12-04: was 5.3 m / 24 mm (James small and dark)


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    a = F.d_james
    h = B.take_cached(F, "top", lambda: L.top(F, A0.x, A0.y))
    tk = B.take_cached(F, "jump", lambda: L.jump_take(a.a.spec, h / a.a.sc))
    n = Vector((DIR.y, -DIR.x, 0.0))
    mid = A0 + DIR * 1.3                                    # v3: the locked frame slid back toward the take-off (head whole at k0)
    F.camera(mid + n * DIST + Z(0.75), mid + Z(1.45), F.pick(LENS, LENS - 3), focus=mid + Z(1.5), k=4.0, kmax=14, shake=hand_cam(t, 0.05, 0.9))
    B.seq_put(F, a, tk, min(max(tau, 0.0), tk.dur), A0, DIR, view="side", upd=dict(blink=0, visor="up"))
    return L.post_x(flat=dict(AMB=0.78, GLOW=0.38))


def late(F, g, t, u):
    L.fin(F, A0 + DIR * 1.6 + Z(1.0), (F.d_james,))
