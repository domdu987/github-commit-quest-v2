"""S107 (A)  'คุณทศเบียดออกไป / เป็นคนแรก'  -- M from ahead, along the barrier side of the truck: the crew door swings
out until it bumps the taxi, a hand-span open; Tos forces himself out of the gap first, sideways, along the taxi's
smashed window, past Praew's reaching hand, and comes toward the lens.
v2 (12-04, review): the two are hidden until the door is open (they showed through the closed door); the camera is
higher so the truck's wing mirror sits below Tos's face; he turns over 0.25 s instead of in one frame and walks
(gait9 walk, planted feet) only as far as the taxi's broken window; Praew's reaching hand comes out into the light."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_tos", "d_praew"]
T_DOOR, T_HIT = 0.08, 0.30
CAM_Z, LOOK_Z = 2.15, 1.70                                  # v2: was 1.80 / 1.60 (the wing mirror sat on his mouth)
T_TURN0, T_TURN1, T_WALK = 1.05, 1.32, 1.30
WALK_MAX = 1.20                                             # D he walks forward at most (to the taxi's window)


def setup(F):
    L.prep_cab4(F, ext=True)


def door_max(F, G):
    """degrees the crew door opens before its front edge meets the taxi's side."""
    tx = Vector(G.x2["taxi_window"])
    side = -20.45 + (tx.x + 20.45) / 0.93
    xl = (L.truck_root(F).matrix_world.inverted() @ Vector((side, tx.y, 1.0))).x
    gap = -(G.w0 + 0.045) - xl
    return math.degrees(math.asin(max(0.05, min(0.9, (gap - 0.05) / (L.CREW_Y[1] - L.CREW_Y[0])))))


def door_ang(F, G, tc):
    amax = B.take_cached(F, "amax", lambda: door_max(F, G))
    a = amax * smooth(ramp(tc, T_DOOR, T_HIT))
    if tc > T_HIT: a -= 0.10 * amax * math.exp(-(tc - T_HIT) / 0.09) * abs(math.sin((tc - T_HIT) * 30.0))
    return a


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    A = G.x2; cd = Vector(A["crew_door_out"]); f = Vector(A["truck_fwd"])
    ang = door_ang(F, G, tc)
    _m = bpy.data.objects.get("rescue_truck_mirror.001")    # v2: the wing mirror sat on Tos's mouth (0.5 D in front of him,
    if _m is not None: _m.hide_render = True                 # no camera move clears it); S108-S110 show it again in setup()
    L.crew_door(F, ang, G.w0)
    hit = max(0.0, 1.0 - (tc - T_HIT) / 0.15) if tc >= T_HIT else 0.0
    F.camera(cd + f * (6.4 - 0.25 * smooth(u)) + Vector((-0.25, 0, CAM_Z)), cd - f * 0.4 + Z(LOOK_Z), F.pick(35, 30), focus=cd + Z(1.6), k=4.0, kmax=14,
             shake=tuple(a + b for a, b in zip(hand_cam(t, 0.05, 0.9), hand_cam(t, 0.5 * hit, 9.0))))
    out = -L.tdir(F, (1.0, 0.0, 0.0))
    # Tos: inside the wedge -> out of the front of the gap, sideways (toward the taxi) -> turns and comes forward
    a = F.d_tos
    p_in = L.crew_gap(F, G.w0, ang, 0.55, 0.45); p_gap = L.crew_gap(F, G.w0, ang, 1.0, 0.55) + f * 0.15
    s1 = smooth(ramp(tau, 0.38, 1.20))
    p = p_in.lerp(p_gap, s1); p.z = 0.0
    if tc < T_HIT:                                         # v2: nobody before the door is open
        a.hide()
    elif tau < T_WALK:
        tw_ = smooth(ramp(tau, T_TURN0, T_TURN1))           # v2: the turn toward the lens over 0.25 s
        fd = (out * (1.0 - tw_) + f * tw_).normalized()
        L.stand(a, p, face=facing(fd), expr="panicked" if tw_ < 0.5 else "evasive", blink=0, legs="stand", lean=-4.0 + 9.0 * tw_,
                head=(25 * (1.0 - tw_), -4, 0, 0),
                arm_n=dict(hand=(0.10 + 0.20 * tw_, 0.55), elbow=None), arm_f=dict(hand=(0.05 + 0.25 * tw_, 0.62 - 0.12 * tw_), elbow=None))
    else:                                                  # v2: a real walk (planted feet), up to the taxi's window
        cyc = B.take_cached(F, "walk", lambda: L.walk_cyc(a.a.spec))
        st = p_gap.copy(); st.z = 0.0
        tw2 = min(tau - T_WALK, WALK_MAX / max(cyc.v * a.a.sc, 1e-3))
        if tau - T_WALK < WALK_MAX / max(cyc.v * a.a.sc, 1e-3):
            B.seq_put(F, a, cyc, tw2, st, f, view="q", upd=dict(expr="evasive", blink=C.blink("d_tos", t)), lock=False)
        else:
            L.stand(a, st + f * WALK_MAX, face=facing(f), expr="evasive", blink=C.blink("d_tos", t), legs="stand", lean=5.0,
                    arm_r=dict(hand=(0.30, 0.55), elbow=None), arm_l=dict(hand=(0.30, 0.50), elbow=None))
    # Praew: in the dark gap behind him, a hand after him, then back
    pr = F.d_praew
    rch = smooth(ramp(tau, 0.50, 0.85)) * (1.0 - smooth(ramp(tau, 1.45, 1.85)))
    pp = L.crew_gap(F, G.w0, ang, 0.40 + 0.25 * rch, 0.25 + 0.30 * rch); pp.z = 0.0     # v2: the hand out into the light
    if tc < T_HIT: pr.hide()
    else: L.stand(pr, pp, face=facing(f + out * 0.3), expr="alarmed", blink=C.blink("d_praew", t), legs="stand", lean=6.0 + 8.0 * rch,
            arm_n=dict(hand=(0.30 + 0.45 * rch, 0.40 - 0.35 * rch), elbow=None, hand_shape="open"), arm_f="down",
            arm_r=dict(hand=(0.30 + 0.25 * rch, 0.40 - 0.35 * rch), elbow=None, hand_shape="open"), arm_l="down")
    return L.post_cab(1.7, lift_kind="x", flat=dict(AMB=0.72, GLOW=0.36))


def late(F, g, t, u):
    G = F.d_geo
    L.fin(F, Vector(G.x2["crew_door_out"]) + Z(1.2), (F.d_tos, F.d_praew), glow=0.26)
