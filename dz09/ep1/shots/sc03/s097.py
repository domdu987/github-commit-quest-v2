"""S097 (B, James off-screen)  'มีทางลง / ข้างรถคันนั้น!'  -- POV 50 mm, slow push, from the cab through the left of the
windscreen: the mesh gate in the barrier, the landing and handrail going down outside, the caged lamp, the way-out sign;
an infected crosses beyond the stopped car ahead, side-on, right to left."""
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

LOC = "CAB"; CLASS = "B"; CAST = ["d_inf7"]
# 12-04 fix pass: the infected crossed 5.6 D ahead, where the bonnet hides everything below the head, and mostly outside
# the frame.  Now the lens rises and turns a little right of the gate (the gate at the left edge), and he crosses 11 D
# ahead, right to left through the middle of the frame (centre at T_C), with the ground under him above the bonnet line.
CAM_DZ, AIM = 2.0, (-21.4, 208.0, 1.5)                     # v3: back toward the gate (the way out and its sign in frame), aim lower
Y_X, X_C, T_C = 207.0, -20.0, 1.40


def setup(F):
    L.prep_cab(F, ext=False, beacon=False, wip=0.0)
    hb = bpy.data.objects.get("cab_dash_helmet")            # 12-04: the pale "bonnet" low in the frame was the dash helmet;
    if hb is not None: hb.hide_render = True                # S097 is the last CAB shot rendered, so nothing after it misses it


def frame(F, g, t, u):
    import cab
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    A = G.x2
    cab.wipers(max(tc, 0.0) + (1753 - 1047) / 24.0 + 0.2)     # v3: one wiper clock from S081 (+0.2 s) to the end
    f = Vector(A["truck_fwd"]); gt = Vector(A["gate"]); n = Vector(A["truck_nose"])
    loc = n - f * (2.3 - 0.18 * smooth(u)) + Vector((-0.6, 0, CAM_DZ))
    F.camera(loc, Vector(AIM), F.pick(50, 40), focus=Vector(AIM), k=3.0, kmax=12, clip=0.02, shake=hand_cam(t, 0.04, 0.8))
    a = F.d_inf7
    cyc = B.take_cached(F, "x", lambda: L.gait9.Sprint(a.a.spec, phase=0.3, seed=5))
    v = cyc.v * a.a.sc
    t0 = T_C - 1.1                                          # he starts 1.1 s before the centre, off the right edge
    if tau >= t0:
        B.seq_put(F, a, cyc, tau - t0, Vector((X_C + v * 1.1, Y_X, 0.0)), Vector((-1.0, 0.0, 0.0)), view="side", upd=dict(blink=0))
    else:
        a.hide()
    return L.post_cab(1.7, flat=dict(AMB=0.85, GLOW=0.42))


def late(F, g, t, u):
    if once(F): B.no_lamp(F)
