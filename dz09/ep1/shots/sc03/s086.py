"""S086 (B)  'ทุกตัวบนทางด่วน / หยุดวิ่ง'  -- EW 24 mm locked, high on the median side looking back down the jam behind the
truck: the infected sprint north between the cars, and on 'หยุดวิ่ง' every one of them stops where it is and stands,
head twitching (on twos), while three living people keep running past them."""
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

LOC = "CAB"; CLASS = "B"; CAST = L.INF[:11] + ["c_x1", "c_x4", "c_x6"]
CAM, LOOK, LENS = (-3.0, 190.0, 8.0), (-13.0, 172.5, 0.6), 42     # 12-04: was (3, 186, 9.5) 24 mm: tiny figures
ROWS = [("d_inf0", -12.35, 163.5, 0.10), ("d_inf1", -19.5, 160.0, 0.55), ("d_inf2", -17.6, 168.0, 0.30), ("d_inf3", -12.35, 170.0, 0.80),
        ("d_inf4", -6.55, 158.0, 0.20), ("d_inf5", -19.5, 167.0, 0.65), ("d_inf6", -6.55, 165.0, 0.40), ("d_inf7", -12.9, 176.0, 0.90),
        ("d_inf8", -19.5, 173.5, 0.05), ("d_inf9", -17.6, 174.0, 0.50), ("d_inf10", -6.55, 171.0, 0.75)]
RUN = [("c_x1", "praew", -12.35, 181.5, 0.10, "terrified"), ("c_x4", "tos", -19.5, 178.0, 0.55, "scared"), ("c_x6", "james", -6.55, 178.5, 0.30, "terrified")]
T_STOP = 1.20


def setup(F):
    L.prep_cab(F, ext=True, siren=True)


def frame(F, g, t, u):
    L.always(F)
    tau, tc, tt = L.clock(F, t)
    tau = max(tau, 0.0)
    F.camera(Vector(CAM), Vector(LOOK), F.pick(LENS, LENS - 3), focus=Vector(LOOK) + Z(0.2), k=4.0, kmax=12, shake=hand_cam(t, 0.02, 0.5))
    for i, (key, x, y0, ph) in enumerate(ROWS):
        a = getattr(F, key)
        ts = T_STOP - 0.16 + 0.083 * (i % 4)
        ok = B.take_cached(F, "ok_" + key, lambda x=x, y0=y0: L.path_clear(F, x, y0, y0 + 11.0))
        if not ok:
            a.hide(); continue
        cyc = B.take_cached(F, key, lambda a=a, ph=ph, key=key: L.gait9.Sprint(a.a.spec, phase=ph, seed=sum(ord(c) for c in key)))
        if tau < ts + 0.084:
            B.seq_put(F, a, cyc, min(tau, ts), Vector((x, y0, 0.0)), L.NORTH, view="side", upd=dict(blink=0))
        else:
            loc = (x, y0 + cyc.v * a.a.sc * ts, 0.0)
            rel = B.rel_side(F, loc, facing(L.NORTH)); s = -1 if rel > 0 else 1
            tw = int((tau + 0.13 * i) * 6) % 3
            a.set(loc=loc, face=facing(L.NORTH), view="side", s=s, expr="searching", blink=0, legs="wide" if i % 2 else "stand", lean=6.0,
                  head=(0, (-8, 0, 7)[tw], 0.02, 0.0), arm_n="hang", arm_f="hang")
            a.a.walk_lock = 90.0 if rel >= 0 else -90.0
    for key, who, x, y0, ph, ex in RUN:
        a = getattr(F, key)
        L.run(F, a, who, tau, (x, y0, 0.0), L.NORTH, phase=ph, upd=dict(expr=ex, blink=0))
    return L.post_cab(1.6, lift_kind="x", flat=dict(AMB=0.85, GLOW=0.42))


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F); F.shadows(Vector((-11.0, 175.0, 1.0)))
