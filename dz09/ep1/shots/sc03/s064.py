"""S064 (A)  'หมอแพรว / หมอห้องฉุกเฉิน'  -- MCU 35 mm handheld, from just inside the empty windscreen frame looking out at
her: Praew faces the opening (front drawing), soaked, eyes down on the man she is pulling, the heave in her shoulders."""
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

LOC = "X1s"; CLASS = "A"; CAST = ["d_praew"]
PPD = {"d_praew": 420}
LEAN = 0.0                                                  # v3: see frame()
L.D9.D.EXPR.setdefault("heave", dict(eyes="down", brows=(14, -0.005), mouth=("grit", 1.0)))     # v3: eyes down, teeth gritted


def setup(F):
    L.prep_x1s(F)


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    head = G.pm + Z(2.20)
    cam = G.ws + G.nws * 0.45 + Z(0.55)
    F.camera(cam, head + Z(-0.36), F.pick(35, 30), focus=head, k=8.0, kmax=22, clip=0.03, shake=hand_cam(t, 0.10, 1.1))
    hv = 0.5 - 0.5 * math.cos(2 * math.pi * tau / 0.75)
    # v3 (12-04 review): both fists low together on Tos's forearm (front-view hand x is outward from each shoulder: the
    # old -0.20 / +0.20 put one fist in and one out), the heave in the hips and head, head pitched down, teeth gritted.
    # LEAN stays 0: in the front drawing lean is a roll in the picture plane (a sideways tilt), not a lean back.
    grip = dict(hand=(-0.16, 0.88 - 0.08 * hv), elbow=None, hand_shape="grip")
    pose = dict(expr="heave", blink=0, legs="wide", lean=LEAN, hip=(0.0, 0.08 + 0.10 * hv), gaze=(0.0, 0.6),
                head=(0, 2.0 + 3.0 * hv, 0.0, 0.035 + 0.02 * hv), arm_r=dict(grip), arm_l=dict(grip))   # (head tilt is a roll)
    L.haul(F, tau, **pose)
    sleeve(F, pose, cam)
    return L.post_x()


def sleeve(F, pose, cam):
    """v3: Tos's forearm (navy sleeve, white cuff) rising from the bottom edge into her fists."""
    from mathutils import Matrix
    a = F.d_praew; G = F.d_geo
    an = L.B.anchors(a.a.spec, pose, "front", 1)
    ks = [k for k in ("hand_R", "hand_L") if k in an] or [k for k in ("wrist_R", "wrist_L") if k in an]
    fx = sum(an[k][0] for k in ks) / len(ks); fy = sum(an[k][1] for k in ks) / len(ks)
    p = L.B.fig_world(F, a, G.pm, (fx, fy))
    h = Vector(cam) - p; h.z = 0.0
    d = (h.normalized() + Z(-0.55)).normalized()
    q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    sl = L._mesh("sc03_s064_sleeve", "box", (0.12, 0.12, 1.10), L._mat("sc03_navy", "#2c4378", 0.7))
    cu = L._mesh("sc03_s064_cuff", "box", (0.13, 0.13, 0.06), L._mat("sc03_cuff_w", "#d9dde4", 0.6))
    sl.matrix_world = Matrix.Translation(p + d * 0.49) @ q
    cu.matrix_world = Matrix.Translation(p + d * 0.10) @ q
    sl.hide_render = cu.hide_render = False
    if not getattr(F, "_v3_said", False):
        F._v3_said = True; print("S064 v3 sleeve: fists", ks, "fig", (round(fx, 2), round(fy, 2)), "world", tuple(round(c, 2) for c in p), flush=True)


def late(F, g, t, u):
    L.fin(F, F.d_geo.pm + Z(1.0), (F.d_praew,), glow=0.28)
