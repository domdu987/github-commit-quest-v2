"""S110 (A)  'ไม่บอกใครสักคำ'  -- M, higher, from ahead: behind him Praew, James and Kong squeeze out of the gap one at
a time (Kong last, the cutter in his hand, the crowbar through his pack loops); Tos has already turned away, arms
crossed over the cuff, and walks past toward the gate."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_tost", "d_praew", "d_james", "d_kong4"]


def setup(F):
    L.prep_cab4(F, ext=True)
    _m = bpy.data.objects.get("rescue_truck_mirror.001")       # v2 (review): the right wing mirror sat on Praew's face; hidden for
    if _m is not None: _m.hide_render = True                    # this shot (prep_cab's cab.exterior(True) shows it again per shot)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    A = G.x2; cd = Vector(A["crew_door_out"]); f = Vector(A["truck_fwd"])
    amax = math.degrees(math.asin(0.30))
    L.crew_door(F, amax, G.w0)
    out = -L.tdir(F, (1.0, 0.0, 0.0))
    F.camera(cd + f * 5.6 + Vector((-0.55, 0, 3.0)), cd + f * 0.9 + Z(1.35), F.pick(30, 26), focus=cd + f * 1.5 + Z(1.5), k=4.0, kmax=14,
             shake=hand_cam(t, 0.04, 0.8))
    # Tos walking to the gate, arms crossed
    a = F.d_tost
    cyc = B.take_cached(F, "walk", lambda: L.walk_cyc(a.a.spec))
    st = cd + f * 1.6 + out * 0.45; st.z = 0.0
    loc, s, p = B.seq_put(F, a, cyc, tau, st, f + out * 0.15, view="q", upd=dict(expr="evasive", blink=C.blink("d_tos", t)), lock=False)
    hp = L.D9.poses("tos_torn", "tos_cross", view="q", s=s); hp.pop("view", None); hp.pop("s", None); hp.pop("expr", None)
    p.update(hp); a.set(**p)
    # the others out of the gap, one at a time
    for i, (key, ex, t0) in enumerate((("d_praew", "alarmed", -0.25), ("d_james", "terrified", 0.40), ("d_kong4", "serious", 1.05))):
        b = getattr(F, key)
        k1 = smooth(ramp(tau, t0, t0 + 0.55)); k2 = smooth(ramp(tau, t0 + 0.55, t0 + 1.3))
        if tau < t0:
            b.hide(); continue
        p0 = L.crew_gap(F, G.w0, amax, 0.70, 0.40); p1 = L.crew_gap(F, G.w0, amax, 1.0, 0.55) + f * 0.25
        pos = p0.lerp(p1, k1).lerp(p1 + f * (0.9 - 0.25 * i) + out * (0.25 * i - 0.2), k2); pos.z = 0.0
        fd = out if k1 < 0.9 else f
        kw = dict(expr=ex, blink=C.blink(key, t), legs="stand", lean=4.0)
        if key == "d_kong4":
            v, s_, d = L.kong_cut(F, pos, facing(fd)); kw.update(d); L.stand(b, pos, face=facing(fd), view=v, s=s_, **kw)
        else:
            if key == "d_james": kw["visor"] = "up"
            L.stand(b, pos, face=facing(fd), arm_n="down", arm_f="down", **kw)
    return L.post_cab(1.7, lift_kind="x", flat=dict(AMB=0.75, GLOW=0.36))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, Vector(G.x2["crew_door_out"]) + Z(1.2), (F.d_tost, F.d_praew, F.d_james, F.d_kong4), glow=0.24)
