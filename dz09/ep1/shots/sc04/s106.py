"""S106 (B)  'เกือบทั้งฝูง / วิ่งตามแสงไป'  -- W, road level, side-on to the run: the horde peels off the truck and
sprints left to right across the frame after the red light lying on the road (planted sprint cycles, staggered),
their shadows thrown long toward the lens side by the low flare; three stay hammering at the truck's tailgate.
v2 (12-04, review): the flare lies where S105 now lands it (the same LAND_OFF + SKID, on the open asphalt of the cleared
lane just past the tailgate), its light 1000 W and its tip glow 15 (at 3200 W / 40 it bloomed white and read as a
headlight).  The run is now down the truck's median side toward the camera's side of the jam, so road-level side-on
is not possible inside the cleared lane: the camera stands over the jam behind the flare (z 3.8 D), the tailgate and
its three stayers frame left, the flare right, and the runners stop in an arc on their side of the light."""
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

LOC = "CAB"; CLASS = "B"; CAST = [k for k, *_ in L.BANG]
STAY = ("d_inf7", "d_inf8", "d_inf9")
LAND_OFF = (-6.96, -7.37, 0.0)                              # v2: = s105.LAND_OFF
SKID = (0.46, 0.42, 0.0)                                    # v2: = s105.SKID (the flare's rest = landing + skid)
FL_W, TIP_W, TIP_COL = 1000.0, 15.0, (1.0, 0.30, 0.16)
CAM_OFF, LOOK_OFF, LENS = (1.7, -9.1, 4.6), (1.8, -3.5, 0.5), 20.0      # v2: from behind the flare (inside the cleared lane): tailgate left, flare right
STAY_U = {"d_inf7": -0.40}                                  # v2: the left stayer a step in, so all three stay in frame


def setup(F):
    L.prep_cab4(F, ext=True)


def frame(F, g, t, u):
    import x2
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    x2.move_truck(F.A, x2.TRUCK["s"], x2.TRUCK["o"], x2.TRUCK["yaw"])
    A = G.x2
    p_fl = Vector(A["flare_land"]) + Vector(LAND_OFF) + Vector(SKID) + Vector((0.0, 0.0, 0.05))
    L.flare(p_fl, Vector((math.cos(5.6), math.sin(5.6), 0.06)), tc, watts=FL_W)
    L.K.set_emit("sc04_flare_tip_m", TIP_W, TIP_COL)
    spots = B.take_cached(F, "spots", lambda: [(k, sd, ph) + L.bang_spot(F, G, sd, STAY_U.get(k, uu), vv) for k, sd, uu, vv, ph in L.BANG])
    tr = Vector(A["truck"])                                # 12-04: behind the truck inside the cleared part of the jam
    F.camera(tr + Vector(CAM_OFF), tr + Vector(LOOK_OFF), F.pick(LENS, LENS - 2.0), focus=tr + Vector((2.3, -3.5, 1.0)), k=2.5, kmax=10,     # over the jam behind the cleared lane
             shake=hand_cam(t, 0.03, 0.6))
    n = 0
    for key, sd, ph, p, fc in spots:
        a = getattr(F, key)
        if key in STAY:
            L.bang(F, a, p, fc, tau, ph); continue
        t0 = 0.10 + 0.11 * n; n += 1
        bk = Vector((p.x - p_fl.x, p.y - p_fl.y, 0.0)).normalized(); sd_ = Vector((bk.y, -bk.x, 0.0))
        stop = p_fl + bk * (1.3 + 0.45 * (n % 3)) + sd_ * (-1.1 + 0.55 * (n % 5)) + Vector((0.0, 0.0, -0.05))   # v2: an arc on their side of the light
        d = stop - p; d.z = 0.0; dist = d.length; d.normalize()
        if tau < t0:
            L.bang(F, a, p, fc, tau, ph, expr="searching"); continue
        cyc = B.take_cached(F, "run_" + key, lambda a=a, key=key: L.gait9.Sprint(a.a.spec, phase=0.13 * len(key), seed=sum(ord(c) for c in key)))
        tr = min(tau - t0, dist / (cyc.v * a.a.sc))
        if tau - t0 < dist / (cyc.v * a.a.sc):
            B.seq_put(F, a, cyc, tr, Vector((p.x, p.y, 0.0)), d, view="side", upd=dict(blink=0))
        else:
            L.stand(a, stop, to=p_fl, expr="searching", blink=0, legs="wide", lean=12.0, arm_n="hang", arm_f="hang", arm_r="hang", arm_l="hang")
    return L.post_cab(1.6, lift_kind="x", flat=dict(AMB=0.78, GLOW=0.40))


def late(F, g, t, u):
    L.fin(F, Vector((-10.0, 195.0, 1.0)), ())
