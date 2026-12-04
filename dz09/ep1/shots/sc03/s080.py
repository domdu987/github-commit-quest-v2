"""S080 (B)  'ก้องออกรถ / แทรกไปตามช่องว่าง'  -- W 40 mm, high over the parked hatchback, panning with him: the truck pulls
away up the shoulder; the junior runs with the driver's door for three strides, loses it, stumbles and goes down behind
the car (side-on, left to right; his legs are behind the hatchback all the way)."""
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

LOC = "CAB"; CLASS = "B"; CAST = ["d_jun"]
V_J = 5.5


def setup(F):
    L.prep_cab(F, truck=L.HOME, ext=True, head=True)
    L.hide_car(F, "l3_a")                         # the hatchback beside the truck stands between this camera and the junior
    F._d_home = L.home_pose(F)
    F.hide_roots(["unipole_panel_0"])             # v3: the amber disc and the magenta band on the road behind him were the wet
                                                  # road's mirror image of this billboard (magenta face, amber sun), which the
                                                  # hatchback hid in v1/v2 only where it stood (ray traced at f1041); the panel
                                                  # itself is above the top of this frame


def _d(t):
    return 1.5 * t + 2.5 * t * t


def frame(F, g, t, u):
    import x2
    L.always(F)
    tau, tc, tt = L.clock(F, t)
    tau, tc = max(tau, 0.0), max(tc, 0.0)
    s0, o0, y0 = F._d_home
    k = smooth(ramp(tc, 0.0, 1.2))
    x2.move_truck(F.A, s0 + _d(tc), o0 - 0.25 * k, y0 * (1 - k))
    jn = F.d_jun
    jx = o0 + 1.52 + 0.50
    ya = s0 + 0.35

    def where(q_):
        if q_ < 0.8: return ya + _d(q_)
        if q_ < 1.4: return ya + _d(0.8) + V_J * (q_ - 0.8)
        q = min(q_ - 1.4, 0.5)
        return ya + _d(0.8) + V_J * 0.6 + V_J * q - 0.5 * (V_J / 0.5) * q * q
    jy = where(tau); fall = smooth(ramp(tau, 1.4, 1.9))
    F.camera(Vector((-12.2, 23.5, 5.6)), Vector((jx, where(tc) + 0.9, 1.55)), F.pick(40, 35), focus=Vector((jx, jy, 2.0)), k=3.0, kmax=12,
             shake=hand_cam(t, 0.04, 0.8))
    cyc = B.take_cached(F, "spr", lambda: L.gait9.Sprint(jn.a.spec, phase=0.1, style="reach", seed=7))
    loc = (jx, jy, 0.0)
    rel = B.rel_side(F, loc, facing(L.NORTH)); s = -1 if rel > 0 else 1
    if fall < 1.0:
        p = cyc.pose((jy - ya) / (cyc.v * jn.a.sc), s=s, view="side")
        p.pop("_planted", None); p.pop("view", None); p.pop("s", None)
        p["expr"] = "z_snarl"; p["blink"] = 0
        p["lean"] = p.get("lean", 30.0) + 28.0 * fall
        hp = p.get("hip", (0.0, 0.0)); p["hip"] = (hp[0], hp[1] + 0.85 * fall)
    else:
        up = smooth(ramp(tau, 2.05, 2.6))
        p = dict(expr="z_snarl_o" if up > 0.5 else "z_snarl", blink=0, legs="crouch", hip=(0.0, 0.95), lean=44.0 - 14.0 * up, head=(0, -10 - 12 * up, 0.06, 0.0),
                 arm_n=dict(hand=(0.80, 0.10 - 0.25 * up), elbow=None, hand_shape="claw_glove"), arm_f=dict(hand=(0.45, 0.75), elbow=None, hand_shape="claw_glove"))
    jn.set(loc=loc, face=facing(L.NORTH), view="side", s=s, **p); jn.a.walk_lock = 90.0 if rel >= 0 else -90.0
    return L.post_cab(1.6, lift_kind="x")


def late(F, g, t, u):
    L.fin(F, Vector((-17.3, 24.0, 1.0)), (F.d_jun,))
