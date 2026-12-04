"""S144 (B)  'ข้างๆ กัน / มีตึกสร้างไม่เสร็จ'  -- W, 28 mm from the far side of the street (low, south-east of the gate): it
opens on the four small at the chained gate, turned east, and pans right (eased, k 8-66) past the pier lane to the next
lot along the river: the bare concrete frame of the unfinished building against the night sky, scaffold tubes in
silhouette, no light in it, and in front of it the corrugated hoarding with one panel bent open.  It holds there.
v2 (review): the pan was 75 deg (peak 17 px a frame at 360 with no motion blur: the window grid strobed; the plan
asks for about 20).  Now it opens on the pier lane, the hospital's east end at the left edge (LOOK0), pans about 34 deg
over K_PAN on ones and holds on the building under 'มีตึกสร้างไม่เสร็จ'; the camera and LOOK1 are v1's.
The cutter hangs from Kong's anatomical RIGHT hand by scene 05's rule (hand6.cutter_hang; sc06_lib.cutter_hang's
scene-02 keys put it in his left hand in the q / side / back drawings)."""
import os, sys, math, importlib.util
from epbase import *


def _lib():
    m = sys.modules.get("sc06_lib")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sc06_lib.py")
        sp = importlib.util.spec_from_file_location("sc06_lib", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_lib"] = m; sp.loader.exec_module(m)
    return m


def _hand6():
    m = sys.modules.get("sc06_hand6")
    if m is None:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand6.py")
        sp = importlib.util.spec_from_file_location("sc06_hand6", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc06_hand6"] = m; sp.loader.exec_module(m)
    return m


L = _lib(); B = L.B
H = _hand6()
DEPS = L.DEPS + [os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand6.py")]
LOC = "RIV"; CLASS = "B"; CAST = ["d_kong6", "d_praew", "d_james", "d_tost"]
K_PAN = (0, 62)                                             # v2: was (8, 66)
LOOK0, LOOK1 = (15.5, 4.0, 3.0), (33.0, 6.0, 5.0)          # v2: LOOK0 was (3.5, -0.8, 1.6), the four at the gate
# the four at the gate, turned toward the site (local x, y, facing degrees)
GROUP = dict(d_kong6=(3.6, -0.6, 100.0), d_praew=(2.6, -1.1, 96.0), d_james=(1.7, -0.8, 92.0), d_tost=(2.2, -2.1, 104.0))


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    w = L.ease(tc * 24.0, *K_PAN)                           # the lens moves on ones
    cam = L.stp(12.0, -15.2, 1.6)
    a0, a1 = L.gp(*LOOK0), L.gp(*LOOK1)
    d0 = (a0 - cam).normalized(); d1 = (a1 - cam).normalized()
    look = cam + d0.slerp(d1, w) * 12.0
    F.camera(cam, look, F.pick(28, 22), focus=cam + d0.slerp(d1, w) * (17.0 + 14.0 * w), k=3.0, kmax=10)
    for key, (x, y, fd) in GROUP.items():
        a = getattr(F, key)
        loc = L.gp(x, y)
        v, s = L.vs(F, loc, fd)
        pose = dict(expr="serious", blink=C.blink(key, t), arm_r="down", arm_l="down", arm_n="down", arm_f="down")
        if key == "d_kong6": pose.update(H.cutter_hang(v, s))
        elif key == "d_tost": pose.update(L.tos_pose(v, s, "evasive"))
        elif key == "d_james": pose["visor"] = "up"
        L.stand(a, loc, face=fd, view=v, s=s, **pose)
    L.crowd_put(F, lift=0.0)
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_lamp_0", (F.d_kong6, F.d_praew, F.d_james, F.d_tost), glow=0.18, col=L.WARM)
