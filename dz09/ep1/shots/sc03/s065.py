"""S065 (A)  'กำลังดึงคุณทศ / ออกจากซากรถ'  -- M two-shot 35 mm, from the shoulder north of the nose into the tipped
cabin: Praew braced at the frame on the left, her back to the lens, hauling on his near arm; Tos half out of the empty
windscreen frame, lying on his side with his head to the barrier (the card is rolled about the hips, the legs stay in
the car), coming out a hand's width with every heave.
12-04 fix pass (director's review): reframed so his head sits inside the frame; Tos is posed first and Praew's two
hands are pinned on his real wrist / forearm (rolled_world + world_fig), his free hand braces on the frame."""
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

LOC = "X1s"; CLASS = "A"; CAST = ["d_praew", "d_tos"]
PPD = {"d_tos": 360}
ROLL = 68.0
CAM, LOOK, LENS = (-1.15, 5.2, 0.95), (-0.30, 0.0, 0.30), 39     # v3: 1.3x tighter (heads were below the 12 % gate), re-centred
TOS_F = (-0.12, 0.86)                                       # his hauled (far) arm, figure frame before the roll
PR_R, PR_N = 0.40, 0.35                                     # Praew: this far screen-left of his wrist and nearer the lens


def setup(F):
    L.prep_x1s(F)


def tos_pose(F, a, expr="panicked"):
    p = L.D9.poses(a.a.spec, "pulled", s=1, expr=expr)
    p.pop("view", None); p.pop("s", None); p["blink"] = 0
    p.update(head=(0, -8, 0, 0), arm_f=dict(hand=TOS_F, elbow=None, hand_shape="grip"),
             arm_n=dict(hand=(0.30, 0.16), elbow=None, hand_shape="press"))
    return p


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    ws = G.ws
    F.camera(ws + Vector(CAM), ws + Vector(LOOK), F.pick(LENS, 28), focus=ws, k=5.0, kmax=16, shake=hand_cam(t, 0.05, 0.8))
    a = F.d_tos
    h = 0.5 - 0.5 * math.cos(2 * math.pi * tau / 0.75)
    n = int(tau / 0.75)
    out = 0.07 * (n + smooth(h if (tau / 0.75 - n) < 0.5 else 1.0))
    r, nn = B.card_axes(F, ws)
    hips = ws + G.nws * 0.10 + r * (out - 0.10) + nn * 0.25 + Z(-0.10)
    p = tos_pose(F, a)
    L.tos_pulled(F, hips, **{k: v for k, v in p.items() if k not in ("expr",)}, expr="panicked")
    an = B.take_cached(F, "an", lambda: B.anchors(a.a.spec, p, "q", 1))
    # the hauled arm: the wrist / elbow anchor nearer screen-left (Praew's side)
    side = min(("R", "L"), key=lambda sd: an["wrist_" + sd][0])
    wr = L.rolled_world(F, a, hips, an["wrist_" + side], ROLL)
    el = L.rolled_world(F, a, hips, an["elbow_" + side], ROLL)
    fa = wr + (el - wr) * 0.45                              # her second hand further up his forearm
    pl = B.take_cached(F, "pl", lambda: Vector((wr.x, wr.y, 0.0)) - r * PR_R + nn * PR_N)
    pr = F.d_praew
    hw, hf = B.world_fig(F, pr, pl, wr), B.world_fig(F, pr, pl, fa)
    arms = dict(arm_n=dict(fig=hf, elbow=None, hand_shape="grip"), arm_f=dict(fig=hw, elbow=None, hand_shape="grip"),
                arm_r=dict(fig=hf, elbow=None, hand_shape="grip"), arm_l=dict(fig=hw, elbow=None, hand_shape="grip"))
    L.haul(F, tau, loc=pl, **arms)
    return L.post_x(exposure=1.7, flat=dict(AMB=0.62))


def late(F, g, t, u):
    L.fin(F, F.d_geo.pm + Z(1.0), (F.d_praew, F.d_tos), glow=0.26)
    L.tos_late(F, ROLL)
