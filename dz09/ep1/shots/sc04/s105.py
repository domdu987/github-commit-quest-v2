"""S105 (B)  'ขว้างไปอีกฝั่งถนน'  -- low W from inside the cleared lane behind the truck's median-side flank: the infected
crowd the flank (left), the driver's window drops a hand-width, a lit flare comes out of the slot and arcs over their
heads against the sky, tumbling, a short spark trail behind it, and drops beyond the cars on the right (where S106 finds
it); its red light swings across the bodies as it flies.  (12-04 round 3: the camera was 4 D up behind a parked
pickup, which hid the landing; the flare was a dot.)
v2 (12-04, review): it lands inside the frame (LAND_OFF from x2's flare_land, toward the lens; S106 uses the same
offset) and skitters in three hops; a redder, larger spark trail; three of the bodies turn toward it at the end; the
tip glow is set every frame (S106 lowers it)."""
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
T_WIN, T_OUT, T_LAND, T_STOP = 0.12, 0.50, 1.18, 1.62
LAND_OFF = (-6.96, -7.37, 0.0)                              # v2: world offset of the landing from x2's flare_land (S106 the same):
SKID = (0.46, 0.42, 0.0)                                    #     lands at screen (0.64, 0.84), skids to (0.76, 0.81): lower right, under the caption band
FL_W = (1700.0, 1200.0)                                     # v2: the flare light in flight / on the road (2600 W 2.9 m from the lens washed out)
TURN = ("d_inf0", "d_inf1", "d_inf3")                       # v2: these turn toward the flare at the end
TIP_W, TIP_COL = 18.0, (1.0, 0.32, 0.20)


def setup(F):
    L.prep_cab4(F, ext=True)


def slot(F, G, h):
    """the dropped window: a dark slot along the top of the driver's window."""
    from mathutils import Matrix
    ob = L.L3._mesh("sc04_winslot", "box", (0.03, 0.95, 1.0), L.L3._mat("sc04_black", "#020203", 0.9))
    M = L.truck_root(F).matrix_world
    ob.matrix_world = M @ Matrix.Translation((G.w0 + 0.02, 1.15, 2.62 - h / 2)) @ Matrix.Scale(max(h, 0.001), 4, (0, 0, 1))
    ob.hide_render = h <= 0.002


def fpos(w, p1, p2, tc):
    """the flare's place and burning-end axis at shot clock tc; (None, None) before it leaves the window."""
    if tc < T_OUT:
        return None, None
    if tc < T_LAND:
        s_ = (tc - T_OUT) / (T_LAND - T_OUT)
        a = 2 * math.pi * 1.8 * (tc - T_OUT)
        return w.lerp(p1, s_) + Z(4.0 * s_ * (1 - s_) * 2.6), Vector((math.cos(a), 0.3, math.sin(a)))
    u_ = min(1.0, (tc - T_LAND) / (T_STOP - T_LAND))
    s_ = 1.0 - (1.0 - u_) ** 2
    a = 0.6 + 5.0 * s_
    hop = 0.34 * (1.0 - u_) ** 1.5 * abs(math.sin(3.0 * math.pi * u_))          # v2: three hops, each lower
    return p1.lerp(p2, s_) + Z(hop), Vector((math.cos(a), math.sin(a), 0.06 + 0.8 * hop))


NTR, DT = 10, 0.018


def trail(pts):
    """glowing sparks on the flare's recent path (newest first), so the arc reads at phone size; None hides one."""
    for i in range(NTR):
        nm = "sc04_trail_%d" % i
        ob = bpy.data.objects.get(nm)
        if ob is None:
            d = 0.22 * (1.0 - 0.8 * i / NTR)                    # v2: 1.5 x larger, redder
            ob = L.L3._mesh(nm, "ball", (d, d, d), L.K.emit("sc04_trail_m%d" % i, (1.0, 0.20, 0.10), 24.0 * (1.0 - 0.9 * i / NTR)))
            ob.visible_shadow = False
        q = pts[i] if i < len(pts) else None
        ob.hide_render = q is None
        if q is not None:
            ob.location = q


def frame(F, g, t, u):
    import x2
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t); tau = max(tau, 0.0)
    x2.move_truck(F.A, x2.TRUCK["s"], x2.TRUCK["o"], x2.TRUCK["yaw"])
    A = G.x2
    spots = B.take_cached(F, "spots", lambda: [(k, ph) + L.bang_spot(F, G, sd, uu, vv) for k, sd, uu, vv, ph in L.BANG if sd == "side"])
    for key in [k for k, sd, *_ in L.BANG if sd != "side"]: getattr(F, key).hide()
    tr = Vector(A["truck"])                                # inside the cleared part of the jam (x < -12, |s - 194| < 9.5), low
    F.camera(tr + Vector((3.0, -7.5, 1.6)), tr + Vector((2.6, 3.0, 2.9)), F.pick(18, 16), focus=tr + Vector((1.3, 0.5, 2.0)), k=3.0, kmax=12,
             shake=hand_cam(t, 0.04, 0.8))
    p1 = Vector(A["flare_land"]) + Vector(LAND_OFF) + Vector((0.0, 0.0, 0.05))
    for i, (key, ph, p, fc) in enumerate(spots):
        if key in TURN and tc > T_STOP - 0.30 + 0.06 * TURN.index(key):          # v2: they turn toward the light
            L.stand(getattr(F, key), p, to=p1, expr="searching", blink=0, legs="wide", lean=8.0,
                    arm_n="hang", arm_f="hang", arm_r="hang", arm_l="hang")
        else:
            L.bang(F, getattr(F, key), p, fc, tau, ph, expr="searching" if tc > T_LAND + 0.1 else "lunging")
    slot(F, G, 0.17 * smooth(ramp(tc, T_WIN, T_WIN + 0.25)))
    w = Vector(A["driver_window"]) + Vector(A["truck_right"]) * 0.25 + Z(0.25)
    p2 = p1 + Vector(SKID)
    p, ax = fpos(w, p1, p2, tc)
    if p is not None:
        L.flare(p, ax, tc, watts=FL_W[0] if tc < T_LAND else FL_W[1])
        L.K.set_emit("sc04_flare_tip_m", TIP_W, TIP_COL)
    else:
        for o in L._flare_objs(): o.hide_render = True
    trail([fpos(w, p1, p2, tc - DT * (i + 1))[0] if T_OUT <= tc - DT * (i + 1) < T_LAND else None for i in range(NTR)])
    return L.post_cab(1.6, lift_kind="x", flat=dict(AMB=0.80, GLOW=0.40))


def late(F, g, t, u):
    L.fin(F, Vector((-13.0, 195.6, 1.2)), ())
