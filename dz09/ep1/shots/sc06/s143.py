"""S143 (B)  'เขาลดมือลง'  -- INSERT on the chain, S139's macro lens a little wider (40 mm, the same place): the jaws open
off the link (k 0-5), the modelled cutter draws back along its own length and sinks out of the bottom of the frame
(k 5-22, eased); the released loop's tail and the padlock swing and ring down (a damped pendulum) and settle.
v2 (review, with S139): S139's sodium key from the street-lamp side (sc06_s143_key, the same lamp direction, KEY_W,
KEY_CONE) on the link and the lock, and S139's post_macro exposure (EXPO): v1 was the flattest insert after S139 (p95 67)."""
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
LOC = "RIV"; CLASS = "B"; CAST = []
TOWARD = (-0.55, -0.83)                                     # as S139
T_REL = 0.22                                                # the jaws let the link go (s)
KEY_W, KEY_CONE, KEY_D, KEY_DZ = 1000.0, 30.0, 3.0, -0.10   # v2: S139's key (W, deg, m from the link), aimed this far under it
                                                            # (half S139's power: the post fills this frame; p95 136 vs 134)
KEY_COL = (1.0, 0.60, 0.30)                                 # as S139
EXPO = 1.45                                                 # v2: as S139 (sc06_lib's MACRO_EXPO is not changed)


def setup(F):
    L.prep6(F)


def _axis(F, tip):
    """unit vector from the jaw point back along the tool (toward its handles): the cutter's mesh centre - the jaw."""
    c = F.__dict__.setdefault("_s143", {})
    if "ax" not in c:
        L.L3.cutter_rig(F, tip, TOWARD)
        F.cutter3d(True, jaw=0.45, bars=3, hand=False)
        bpy.context.view_layer.update()
        cu = F.cutter
        pts = [o.matrix_world @ Vector(q) for o in [cu] + list(cu.children_recursive)
               if o.type == "MESH" and not o.hide_render for q in o.bound_box]
        cen = sum(pts, Vector()) / max(len(pts), 1)
        ax = cen - tip; ax.z = 0.0
        c["ax"] = ax.normalized() if ax.length > 1e-6 else Vector((-0.55, -0.83, 0.0))
    return c["ax"]


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    tip0 = L.CHAIN + Z(0.02)
    ax = _axis(F, tip0)
    R = L.L3.cutter_rig(F, tip0, TOWARD)
    loc = tip0 + R @ (F.fwd * 1.80 + F.right * 1.58) + Z(0.55)
    look = tip0 + R @ (F.right * 0.40) + Z(-0.12)
    F.camera(loc, look, F.pick(40, 32), focus=tip0, k=F.pick(24, 20), kmax=30, clip=0.03, shake=hand_cam(t, 0.08, 1.5))
    kp = tau * 24.0
    back = L.ease(kp, 5, 16); down = L.ease(kp, 9, 22)
    tip = tip0 + ax * (0.40 * back) + Z(-1.6 * down)
    L.L3.cutter_rig(F, tip, TOWARD)
    F.cutter3d(down < 0.999, jaw=0.45 + 0.55 * L.ease(kp, 0, 5), bars=3, hand=False)
    # the loop let go: the tail and the lock swing toward the street and back, ringing down (on ones: steel)
    x = max(0.0, tc - T_REL)
    sw = 0.0 if tc < T_REL else 15.0 * math.exp(-x / 0.55) * math.sin(2 * math.pi * x / 0.62)
    L.riv.chain(sw, 3.0 * math.exp(-x / 0.8) * math.sin(2 * math.pi * x / 0.9) if tc >= T_REL else 0.0)
    lamp = L.RL(2.0, -16.0, 14.6)                           # v2: S139's key, from the same street lamp
    src = tip0 + (lamp - tip0).normalized() * KEY_D
    L.spot6("sc06_s143_key", src, tip0 + Z(KEY_DZ), KEY_W, colour=KEY_COL, cone=KEY_CONE, blend=0.6, radius=0.15)
    return L.post_macro(exposure=EXPO)                      # S139's look


def late(F, g, t, u):
    if once(F):
        B.no_lamp(F)
