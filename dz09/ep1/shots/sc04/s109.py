"""S109 (A)  'เขารีบดึงแขนเสื้อ / ลงปิดแผล'  -- CU, Tos in the gap between the door and the taxi: he looks at the
torn forearm (`alarmed`), over his shoulder at the others still inside, pulls the torn cuff down and clamps his right
hand over it (the cast's tos_cross hold, `evasive`).
v2 (12-04, review): no more one-frame triple switch: the look over the shoulder eases in (0.25 s) and back while the
left arm comes across (0.25 s), the right hand takes the cuff on T_PULL, and the face changes to `evasive` on a blink
three frames later; the pull is slower (T_HOLD 1.45)."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_tost"]
T_LOOK, T_PULL, T_HOLD = 0.45, 0.88, 1.45
T_EXPR = 1.00                                               # v2: the face changes here, eyes shut


def setup(F):
    L.prep_cab4(F, ext=True)
    _m = bpy.data.objects.get("rescue_truck_mirror.001")       # v2: S107 hides it
    if _m is not None: _m.hide_render = False


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    A = G.x2; cd = Vector(A["crew_door_out"]); f = Vector(A["truck_fwd"])
    amax = B.take_cached(F, "amax", lambda: math.degrees(math.asin(0.30)))
    L.crew_door(F, amax, G.w0)
    a = F.d_tost
    p = cd + f * 1.35; p.z = 0.0
    F.camera(cd + f * (3.75 - 0.15 * smooth(u)) + Vector((-0.15, 0, 2.45)), p + Z(2.25), F.pick(50, 42), focus=p + Z(2.3), k=6.0, kmax=18,
             shake=hand_cam(t, 0.05, 0.9))
    bl = C.blink("d_tos", t)
    dt = tau - T_EXPR                                         # v2: the expression changes behind a blink (C.blink: 1 half, 2 shut;
    shut = 2 if -0.01 < dt < 0.10 else (1 if -0.10 < dt < 0.18 else 0)   # 1 alone left the eyes open): half k22, shut k24-27, half k28
    if tau < T_PULL:
        lk = smooth(ramp(tau, T_LOOK, T_LOOK + 0.25)); pre = smooth(ramp(tau, T_PULL - 0.25, T_PULL))
        hl0 = (0.30, 0.18 + 0.12 * lk)
        hl = (hl0[0] + (-0.50 - hl0[0]) * pre, hl0[1] + (0.50 - hl0[1]) * pre)
        if pre > 0.0:
            head = (-38.0 * (1.0 - pre), 2.0 + 4.0 * pre, -0.02 * (1.0 - pre), 0.0)
        else:
            head = (-38.0 * lk, 14.0 - 12.0 * lk, -0.02 * lk, 0.02 * (1.0 - lk))
        L.stand(a, p, face=facing(f), view="front", s=1, expr="alarmed", blink=0, legs="stand", lean=4.0 - 2.0 * lk, head=head,
                arm_l=dict(hand=hl, elbow=None, hand_shape="open"), arm_r=dict(hand=(0.30, 0.55), elbow=None))
    else:
        ps = L.D9.poses("tos_torn", "tos_cross", view="front", s=1, expr="evasive")
        ps.pop("view", None); ps.pop("s", None)
        k = smooth(ramp(tau, T_PULL, T_HOLD))
        if tau < T_EXPR: ps["expr"] = "alarmed"
        ps.update(blink=shut if shut else (0 if tau < T_EXPR + 0.3 else bl), legs="stand", lean=3.0, head=(12 * k, 6, 0, 0))
        if k < 1.0:
            ps["arm_r"] = dict(grab=dict(arm="L", t=0.40 + 0.46 * k), hand_shape="grip")
        L.stand(a, p, face=facing(f), view="front", s=1, **ps)
    return L.post_cab(1.7, lift_kind="x", flat=dict(AMB=0.80, GLOW=0.34))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, Vector(G.x2["crew_door_out"]) + Z(1.2), (F.d_tost,), glow=0.24)
