"""S078 (A)  'หน้าที่แนบกระจก'  -- CU 50 mm from the passenger seat across the cab: the junior's face and claws against the
wet, breath-fogged driver's window (he faces in: front drawing); Kong's profile is the near edge of the frame."""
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

LOC = "CAB"; CLASS = "A"; CAST = ["d_kong", "d_jun", "d_tos"]
PPD = {"d_jun": 480}
# 12-04 fix pass: the camera rose above Kong's head and looks straight at the junior's face through the glass (it looked
# down at the door: the bottom half was black), less fog over the face, the puppets' floor lifted: the face leads.
CAM, LOOK, LENS, FOG = (-0.30, 0.42, 3.30), (1.97, 0.40, 2.33), 50, 0.16    # v3: aim lower (face above the caption), along the window


def setup(F):
    L.prep_cab(F, truck=L.HOME, ext=False, head=False, fog=FOG, fogwin="driver")


def frame(F, g, t, u):
    G = F.d_geo; L.always(F)
    tau, tc, tt = L.clock(F, t)
    wd = L.ca("win_driver"); right = L.cdir((1, 0, 0)); fwd = L.cdir((0, 1, 0))
    F.camera(L.cw(CAM), L.cw(LOOK), F.pick(LENS, LENS - 10), focus=L.cw(LOOK), k=5.0, kmax=18, clip=0.02, shake=hand_cam(t, 0.05, 0.9))
    od = L.cw((1.97, 0.40, 0.0)); od.z = 0.0                # v3: 0.22 m forward, clear of the seat back's edge
    k = int(max(tau, 0.0) * 12) % 4
    L.stand(F.d_jun, od, face=facing(-right), view="front", expr="z_snarl_o" if k == 0 else "z_snarl", blink=0, legs="stand", lean=0.0,
            head=(0, 0, 0.0, 0.02 if k < 2 else 0.0),
            arm_r=dict(hand=(0.45, -0.55 if k < 2 else -0.50), elbow=1, hand_shape="claw_glove"),        # v3: elbows down and out,
            arm_l=dict(hand=(0.45, -0.50 if k < 2 else -0.55), elbow=1, hand_shape="claw_glove"))        # claws beside the cheeks
    L.seat(F, F.d_kong, "drv", expr="guilty", gaze=(0.0, 0.2), **L.WHEEL)
    L.seat(F, F.d_tos, "rr", expr="panicked")
    return L.post_cab(1.8, flat=dict(AMB=0.85, GLOW=0.40))


def late(F, g, t, u):
    L.fin(F, L.ca("win_driver"), (F.d_jun,), glow=0.30)
