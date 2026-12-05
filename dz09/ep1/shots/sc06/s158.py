"""S158 (A)  'ก้องยกชะแลงขึ้น'  -- M low (22 mm, from the north-north-west, below his chest, looking up): Kong nearly
square to the lens (the 3/4 drawing) brings the crowbar off his shoulder and raises it over his head in both hands
(k 6-30, eased: bar6b.raise_bar, the far glove joining on the way up) to cocked up behind his head (the face stays
clear), then holds it there, trembling.  Tos against
column A on his right (screen left), frozen, eyes on the bar; the gap on his left (screen right, far), the street's
sodium light in it: the way out.  The cutter still stands against the column.  The bare slab overhead.
v2 (review): at the top the climax did not read as a raised crowbar (the gloves hidden behind the head, a hook of
steel above the hair).  Now the raise is bar6b.raise_bar (this shot's and S159's copy): the gloves end further back and
lower, outside the head's outline, so both show at the back of his head and the steel runs from them past the hair to
the hook against the slab; the arms stay behind the head (the review's arms-in-front end poses covered his mouth in
every still).  The lens a little closer (CAM_D) with its look point LOOK_TOS toward Tos, so the bar and the gloves are
bigger."""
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
LOC = "SITE"; CLASS = "A"; CAST = ["d_kong6b", "d_tosb"]
KM = L.SITE["kong"]
KFACE = 225.0                                               # 3/4 to the lens, turned a little toward the gap
CAM_B, CAM_D, CAM_H, LENS = 195.0, 2.65, 0.95, 22           # v2: CAM_D was 2.9
LOOK_TOS = 0.10                                             # v2: the look point this far toward Tos (m)
K_RAISE = (6, 30)
UP_N, UP_ANG, FRONT_W = BB.UP_N, BB.UP_ANG, BB.FRONT_W     # v2: bar6b's raise end (here so a still test can vary it)


def cam158(F):
    """(camera point, look point) of S158; S159 cuts in on the same axis (its CAM_B; its own distance)."""
    km = L.sp(*KM)
    tos = L.sp(*L.TOS_COL)
    lk = km + Z(2.3) + (tos - km).normalized() * LOOK_TOS
    return km + L.bdir(CAM_B) * CAM_D + Z(CAM_H), lk


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    cam, look = cam158(F)
    F.camera(cam + Z(-0.05 * smooth(u)), look, F.pick(LENS, 18), focus=look + Z(0.1), k=3.0, kmax=10)
    B.cutter_stand(F, L.sp(*L.SITE["cutter"]), yaw_deg=L.toward(L.SITE["kong_col"], L.SITE["tos0"]) + 70.0)
    # Tos: frozen against the column, eyes on Kong's bar
    a = F.d_tosb
    tl = L.sp(*L.TOS_COL)
    tf = L.toward(L.TOS_COL, KM)
    v, s = L.vs(F, tl, tf)
    tp = L.tos_pose(v, s, "panicked", spec="tos_bleed")
    up = L.ease(kp, 14, 30)
    tp.update(blink=0, lean=-6.0 - 3.0 * up, head=(0.0, -4.0 - 8.0 * up, 0.0, 0.0), gaze=(0.0, -0.8 * up))
    L.stand(a, tl, face=tf, view=v, s=s, **tp)
    # Kong: off the shoulder and up
    k = F.d_kong6b
    kl = L.sp(*KM)
    v, s = L.vs(F, kl, KFACE)
    w = L.ease(kp, *K_RAISE)
    tr = 0.010 * math.sin(tc * 31.0) * L.ease(kp, 28, 34)
    pose = BB.raise_bar(s, w, tremble=tr, up_n=UP_N, up_ang=UP_ANG, front_w=FRONT_W)
    pose.update(expr="resolve", blink=C.blink("d_kong6b", t) if kp < 4 else 0, legs="wide",
                head=(0.0, 2.0 - 6.0 * w, 0.0, 0.0), gaze=(0.0, 0.0))
    L.stand(k, kl, face=KFACE, view=v, s=s, **pose)
    L.point6("sc06_key", L.sp(28.0, 5.2, 3.3), 80.0, colour=(1.0, 0.68, 0.40), radius=0.8)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_kong6b, F.d_tosb), glow=0.24, col=L.WARM)
