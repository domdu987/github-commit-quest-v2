"""S146 (A)  (picture beat) 'แล้วก้องก็เห็น'  -- MCU inside the site, 35 mm from the north (3/4, Kong facing screen left):
bare columns, a puddle, the gap's sodium far behind him.  He has just stood the cutter against column A (the modelled
cutter, standing on its battery, jaws up, three LEDs); he bends forward, hands to his knees, getting his breath (k 6-20,
eased; the breath rises and falls); his eyes go down to the floor in front of him (k 18-28) and stay there.
v3 (v2 verify): no hand on the cutter.  In this drawing (q, facing screen left) the near arm is his anatomical LEFT (the
watch arm), and its hand let go of the handle over k 0-8, so across the S145 cut the cutter jumped from his right hand
to his left.  Now the cutter already stands when the shot opens (the release is off screen): both arms hang and go to
his knees (KNEE_N / KNEE_F) as he bends; the near one hangs straight down (HANG_N), clear of the standing cutter's grip
as the lens sees it (an open hand at (0.10, 0.95) sat on the grip in the first v3 stills; at x 0.03 and -0.04 the glove
still met the end of the cutter's front handle, cutter3d_fhandle, at k 0-12; at -0.12 a gap of about 13 px at 360 wide
shows between them).  The lens stays on twos, as in v2: a lens on ones that
follows the head while the drawing holds on twos makes Kong swing back and forth on screen by half a step every other
frame (measured 8-10 px at 360 wide over the bend, k 13-17), which reads worse than the background stepping on twos."""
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
LOC = "SITE"; CLASS = "A"; CAST = ["d_kong6"]
KM = L.SITE["kong_col"]
DIST, LENS = 2.25, 35
HANG_N = dict(hand=(-0.12, 1.05), elbow=None)                # v3: the near arm hangs in front of his thigh, clear of the cutter's front handle (glove shape)
HANG_F = dict(hand=(0.10, 0.95), elbow=None, hand_shape="open")  # the far arm's v2 start
KNEE_N, KNEE_F = (0.42, 1.02), (0.36, 1.04)                  # the hands on his knees, bent (v2's ends)


def setup(F):
    L.prep6(F)


def _pose(kp, tau):
    """Kong's pose at shot frame kp (tau: seconds, for the breath), drawn on the twos clock."""
    bend = L.ease(kp, 6, 20); eyes = L.ease(kp, 18, 28)
    br = math.sin(2 * math.pi * (tau / 0.95)) * (0.4 + 0.6 * bend)
    near = L.mix_hand(HANG_N, dict(hand=KNEE_N, elbow=None, hand_shape="grip"), bend)
    far = L.mix_hand(HANG_F, dict(hand=KNEE_F, elbow=None, hand_shape="grip"), bend)
    return dict(expr="tired", legs="wide", lean=4.0 + 18.0 * bend + 2.0 * br,
                head=(0.0, 6.0 + 10.0 * eyes - 2.0 * br, 0.0, 0.0), gaze=(-1.0 * eyes, 0.3 + 1.4 * eyes), arm_n=near, arm_f=far)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    a = F.d_kong6
    loc = L.sp(*KM)
    fd = L.toward(KM, L.SITE["tos0"])
    B.cutter_stand(F, L.sp(*L.SITE["cutter"]), yaw_deg=fd + 70.0)
    pose = _pose(kp, tau)
    pose["blink"] = 0 if kp >= 18 else C.blink("d_kong6", t)
    head, d, v, s = L.cu_place(F, a, loc, fd, fd + 35.0, DIST, LENS, est=2.3, dz=-0.3, view="q", s=-1, **pose)
    F.camera(head + d * DIST + Z(-0.3), head + Z(-0.55), F.pick(LENS, 28), focus=head, k=3.0, kmax=10)
    L.point6("sc06_key", L.sp(28.4, 5.0, 2.8), 60.0, colour=(1.0, 0.66, 0.36), radius=0.8)   # wk7 C: the approved draft's radius (asked 0.6; the reused light kept S147's 0.8)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_kong6,), glow=0.22, col=L.WARM)
