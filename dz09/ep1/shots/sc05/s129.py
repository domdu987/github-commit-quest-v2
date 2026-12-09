"""S129 (A)  'ก้องหันหลัง / จะไปหาลูกเดี๋ยวนั้น'  -- MW from the street side (east), +s (the way out) screen right: Kong turns
from Praew (k 0-12, eased, through the 3/4 drawing), the dark phone in his left fist, and strides away right, alone
(walk, long step); Praew comes in from the left after him in quick steps, reaches (k 34-42) and takes his pack strap:
both stop in a held stride (the walk clocks ease to a halt on a double support), he leans into it, she leans back.
The lens pans a little with him."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc05_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc05_lib.py")
        sp = importlib.util.spec_from_file_location("sc05_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc05_lib"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
DEPS = L.DEPS
LOC = "UND"; CLASS = "A"; CAST = ["d_kong5", "d_praew"]
K_TURN = (0, 12); K_REACH = (30, 40)


def setup(F):
    L.prep(F)


def _arm_mix(walk_arm, reach, w):
    if w <= 0: return walk_arm
    ha = walk_arm.get("hand", (0.0, 1.0)) if isinstance(walk_arm, dict) else (0.0, 1.0)
    hb = reach["hand"]
    d = dict(reach); d["hand"] = (ha[0] + (hb[0] - ha[0]) * w, ha[1] + (hb[1] - ha[1]) * w)
    if w < 0.5: d["hand_shape"] = "open"
    return d


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    kp = int(round(tau * 24))
    k_stop, p_goal, tk, tp, p_start, pd = L.catch_marks(F)
    lx = 4.5; ly = 199.0 + 1.6 * smooth(min(1.0, max(0.0, (tc - 0.4) / 1.6)))
    F.camera(Vector((14.0, 200.4, L.ZG + 1.7)), Vector((lx, ly, L.ZG + 1.6)), F.pick(28, 22), focus=L.KM + Z(1.4), k=3.0, kmax=10)
    L.soft_key(Vector((10.5, 203.5, L.ZG + 3.4)), 120.0)
    # ---- Kong: the turn, then the walk north, caught
    a = F.d_kong5; ka = a.a
    kc = B.take_cached(F, "w129_k", lambda: L.walk_cyc(ka.spec))
    pull = smooth(ramp(tau, tk + L.T_KWALK - 0.20, tk + L.T_KWALK + 0.25))
    kw = dict(expr="resolve", blink=C.blink("d_kong5", t))
    if tau < L.T_KWALK:
        w = smooth(ramp(kp, *K_TURN))
        fdv = L.turn(L.kfd(), L.NORTH_V, w)
        v, s = L.vs(F, L.KM, facing(fdv))
        pose = dict(kw, legs="stand", head=(0.0, 3.0, 0.0, 0.0))
        pose.update(L.kong_hands(v, s, "fist", glow=0.0))
        L.stand(a, L.KM, face=facing(fdv), view=v, s=s, **pose)
    else:
        tw = L.walk_clock(tau - L.T_KWALK, tk)
        loc, s, p = B.seq_put(F, a, kc, tw, L.KM, L.NORTH_V, view="side", upd=kw)
        p.update(L.kong_hands("side", s, "fist", glow=0.0))
        p["lean"] = p.get("lean", 4.0) + 7.0 * pull
        p["head"] = (0.0, 2.0 - 4.0 * pull, 0.0, 0.0)
        a.set(**p)
    # ---- Praew: from just south of her mark, quick steps to his back, the strap
    b = F.d_praew; pa = b.a
    pc = B.take_cached(F, "w129_p", lambda: L.walk_cyc(pa.spec, **L.P_GAIT))
    reach = smooth(ramp(kp, *K_REACH))
    pw = dict(expr="stern", blink=C.blink("d_praew", t))
    if tau < L.T_PGO:
        to = L.KM - p_start; to.z = 0.0
        L.stand(b, p_start, face=facing(to.normalized()), arm_n="down", arm_f="down", arm_r="down", arm_l="down", **pw)
    else:
        tw = L.walk_clock(tau - L.T_PGO, tp, ease=0.16)
        loc, s, p = B.seq_put(F, b, pc, tw, p_start, pd, view="side", upd=pw)
        grip = dict(hand=(0.74, 0.02), elbow=None, hand_shape="grip")
        p["arm_n"] = _arm_mix(p.get("arm_n"), grip, reach)
        p["lean"] = p.get("lean", 8.0) * (1.0 - pull) - 6.0 * pull
        b.set(**p)
    return L.post(2.05, flat=dict(AMB=0.55, GLOW=0.24))


def late(F, g, t, u):
    L.fin(F, L.KM + Z(1.2), (F.d_kong5, F.d_praew), glow=0.24)
