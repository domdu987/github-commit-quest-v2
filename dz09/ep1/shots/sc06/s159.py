"""S159 (A)  'แต่เขาจะหวด / ใคร'  -- ECU Kong's eyes (40 mm, on S158's axis), the bar held up (bar6.raise_bar w 1, the
gloves at the top-left of frame), trembling.  The eyes: right to Tos (screen left), left to the gap (screen right), right
again (each dart 3 frames, eased, the head following a few degrees); then the bar starts down (k 35 on: the gloves tip
forward and drop, the head dips into it).  His eyes sit high in frame (y 0.30), the mouth above the caption band.
v2 (review): the bar was never in frame (the gloves behind the head and outside the ECU; the strike capped at 0.40 moved
the hands 0.09 arm units) and the face slid right with the strike's lean.  Now the held pose is S158's new end
(bar6b.raise_bar: the gloves at the back of his head, behind it), the lens further back (DIST, EYE_Y kept: a CU with
both eyes, the gloves and the steel just off the left edge), the strike runs to DN_MAX over K_DOWN with a longer travel
(DOWN_D; bar6b's is 0.10 / 0.22), so both gloves come in from the left edge at k 39 and drop to the left of his chin
with the steel by the black, and his lean is held (LEAN_HOLD) so the eye stays put.  The arms stay behind the head
(DOWN_FRONT None): the still tests that switched them in front at 0.25 / 0.30 of the strike put both sleeves across his
jaw in one frame; the far arm stays in front of the torso (FAR_IN_FRONT: raise_bar drops it behind once the far hand is
low, a one-frame layer flip).  The last caption 'ใคร' is on screen from k 33 into S160 (cut table 52.79-53.50 s), so
the travel is a compromise (wk6/sc06v2 still tests): a longer x travel (0.60) put the gloves behind the word at k 42-43,
a shorter y travel kept them above the band but they barely read; at (0.42, 0.40) they stay left of the word and dip
into the left of the band only at k 41-43."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc06_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc06_lib.py")
        sp = importlib.util.spec_from_file_location("sc06_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_lib"] = m; sp.loader.exec_module(m)
    return m


def _bar6b():
    m = sys.modules.get("sc06_bar6b")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bar6b.py")
        sp = importlib.util.spec_from_file_location("sc06_bar6b", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_bar6b"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
BB = _bar6b()
DEPS = L.DEPS + [os.path.join(os.path.dirname(os.path.abspath(__file__)), "bar6b.py")]
LOC = "SITE"; CLASS = "A"; CAST = ["d_kong6b"]
KM = L.SITE["kong"]
KFACE = 225.0                                               # as S158
CAM_B, DIST, LENS = 195.0, 1.35, 40                         # v2: DIST was 0.85
EYE_Y = 0.30
DN_MAX, K_DOWN = 1.0, (35, 44)                              # v2: DN_MAX was 0.40
LEAN_HOLD = -5.0                                            # v2: his lean through the strike (bar6b's w 1 lean)
UP_N, UP_ANG, FRONT_W = BB.UP_N, BB.UP_ANG, BB.FRONT_W     # v2: bar6b's raise end, as S158 (a still test can vary it)
DOWN_FRONT = None                                           # v2: the arms stay behind the head through the strike (bar6b's)
DOWN_D = (0.42, 0.40)                                       # v2: the gloves' travel (x, y arm units) over the strike (bar6b: 0.10, 0.22)
DOWN_ANG = BB.DOWN_ANG                                      # v2: the bar's turn (degrees) over the strike
FAR_IN_FRONT = True                                         # v2: no layer flip of the far arm during the strike
# gaze keys (frame, x): x < 0 = screen left (Tos), > 0 = screen right (the gap)
GAZE = ((0, 0.0), (5, 0.0), (8, -2.4), (15, -2.4), (18, 2.4), (26, 2.4), (29, -2.4), (44, -2.4))


def setup(F):
    L.prep6(F)


def _gaze(kp):
    for (k0, x0), (k1, x1) in zip(GAZE, GAZE[1:]):
        if kp <= k1:
            return x0 + (x1 - x0) * L.ease(kp, k0, k1)
    return GAZE[-1][1]


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tc * 24.0                                          # eye darts on ones
    a = F.d_kong6b
    loc = L.sp(*KM)
    gx = _gaze(kp)
    dn = DN_MAX * L.ease(kp, *K_DOWN)                       # the strike (on ones, as the darts: the face redraws every frame)
    tr = 0.010 * math.sin(tc * 31.0)
    pose = dict(expr="resolve", blink=0, legs="wide", head=(3.0 * gx / 2.4, -4.0 + 8.0 * dn, 0.0, 0.0), gaze=(gx, 0.25))
    c = F.__dict__.setdefault("_s159", {})
    key = (DIST, LENS, EYE_Y, UP_N, UP_ANG, FRONT_W)
    if c.get("key") != key:                                 # the lens: on his head in the held pose (fixed)
        p0 = BB.raise_bar(-1, 1.0, up_n=UP_N, up_ang=UP_ANG, front_w=FRONT_W); p0.update(pose); p0["head"] = (0.0, -4.0, 0.0, 0.0); p0["lean"] = LEAN_HOLD
        h, d, v, s = L.cu_place(F, a, loc, KFACE, CAM_B, DIST, LENS, est=2.55, view="q", **p0)
        c.update(key=key, head=h, d=d, v=v, s=s)
    h, d, v, s = c["head"], c["d"], c["v"], c["s"]
    half = DIST * 18.0 / LENS
    F.camera(h + d * DIST + Z(0.0), h + Z(-(0.5 - EYE_Y) * 2.0 * half), F.pick(LENS, 32), focus=h, k=3.0, kmax=10)
    pose.update(BB.raise_bar(s, 1.0, tremble=tr, down=dn, up_n=UP_N, up_ang=UP_ANG, front_w=FRONT_W, down_front=DOWN_FRONT,
                             down_d=DOWN_D, down_ang=DOWN_ANG))
    if FAR_IN_FRONT:                                        # both gloves stay on the bar: the far arm stays in front of the torso
        pose["z"]["arm_f"] = BB.B6.ARM_F_Z                  # (raise_bar puts it behind once the far hand is lower than -0.30)
    pose["head"] = (3.0 * gx / 2.4, -4.0 + 8.0 * dn, 0.0, 0.0)
    pose["lean"] = LEAN_HOLD
    L.stand(a, loc, face=KFACE, view=v, s=s, **pose)
    L.point6("sc06_key", L.sp(28.0, 5.2, 3.3), 80.0, colour=(1.0, 0.68, 0.40), radius=0.8)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_kong6b,), glow=0.24, col=L.WARM)
