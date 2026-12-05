"""S141 (B)  'จะเรียกพวกมัน / มาทั้งฝูง'  -- W long, 135 mm from the gate (Kong's height), back down the riverside street to
the west: under the far street lamp (x -118) three infected wander in its pool of light, slow, not yet aware: one shuffles
north across the street, one drifts south-west, one stands swaying.  The street lamps between stack up in the long
lens; the wet street (the caption band) is empty.
v2 (review): at 135 mm they were 48-52 px tall (7.5-8 % of the frame), bunched into one clump by k 63, and read as three
pedestrians.  Now LENS mm (about 12 % of the frame), the look point raised LOOK_DZ so the lamp head stays in the top of
the frame and their heads sit above the caption band; the walkers hunched (SHAMBLE lean), heads lolled, arms hanging
forward, the standing one swaying wider; marks spread so at least about 1 m stays between them all shot."""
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
LOC = "RIV"; CLASS = "B"; CAST = list(L.WANDER)
LENS = 210                                                   # v2: was 135
LOOK_DZ = 2.0                                                # v2: was 1.0
SHAMBLE = dict(T=1.5, step=0.38, lean=20.0)                  # v2: lean was 10
LOLL = (0.0, 24.0, 0.0, 0.03)                               # v2: the walkers' heads hang to one side and forward
ARMS = dict(arm_n=dict(hand=(0.34, 0.80), elbow=None, hand_shape="claw"),
            arm_f=dict(hand=(0.24, 0.88), elbow=None, hand_shape="claw"))
# (cast key, start (local x, y), heading (local), cycle phase s); None heading = standing, swaying
WALK = (("d_inf1", (-115.0, -9.6), (0.15, 1.0), 0.10),
        ("d_inf3", (-119.2, -6.9), (-0.60, -1.0), 0.85),     # v2: heading was (-0.30, -1.0)
        ("d_inf8", (-121.8, -11.0), None, 0.0))               # v2: y was -9.1
ZST = L.O.z + L.riv.ZS


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    cam = L.gp(2.6, -1.7, 2.3)
    look = L.gp(-118.2, -8.4, LOOK_DZ)
    F.camera(cam, look + Vector((0.0, 0.25 * smooth(u), 0.0)), F.pick(LENS, 100), focus=look, k=3.0, kmax=10)
    for key, (x, y), hd, ph in WALK:
        a = getattr(F, key)
        if hd is None:
            loc = Vector((L.gp(x, y).x, L.gp(x, y).y, ZST))
            sway = math.sin(2 * math.pi * (tau / 2.6 + 0.2))
            v, s = L.vs(F, loc, 30.0)
            L.stand(a, loc, face=30.0, view=v, s=s, expr="searching", lean=14.0 + 6.0 * sway,
                    head=(0.0, 22.0 + 8.0 * sway, 0.03 * sway, 0.03), arm_r="down", arm_l="down", **ARMS)
            continue
        cyc = B.take_cached(F, "w141_" + key, lambda a=a: L.walk_cyc(a.a.spec, **SHAMBLE))
        p0 = L.gp(x, y); p1 = p0 + Vector((hd[0], hd[1], 0.0)).normalized() * 4.0
        path = B.take_cached(F, "p141_" + key, lambda p0=p0, p1=p1: L.Path6([p0, p1], passes=0))
        L.path_put(F, a, cyc, tau + ph, path, ZST, s0=0.0, upd=dict(expr="searching", head=LOLL, **ARMS))
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_5", tuple(getattr(F, k) for k in L.WANDER), glow=0.16, col=L.WARM)
