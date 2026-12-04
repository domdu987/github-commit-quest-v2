"""S154 (B)  'ใช้เวลาแค่ 60 วินาที'  -- INSERT, 35 mm, from S152's side: the crowbar is out of the pack now (d_kong6b) and
rests on his shoulder: held across his chest by the near glove, its hook end over the far shoulder behind his head.  The
open glove lies on the bar; on the line it closes on it (k 14-19, the grip drawing) and tightens: a squeeze (the
knuckles push up, the bar's angle gives a few degrees), then it holds, trembling with the strain.  The glove sits at the
frame's upper middle, above the caption band; his jaw at the top edge."""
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
LOC = "SITE"; CLASS = "B"; CAST = ["d_kong6b"]
KM = L.SITE["kong"]
DIST, LENS = 1.60, 35
V0, S0 = "q", -1


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tau * 24.0
    a = F.d_kong6b
    loc = L.sp(*KM)
    fd = L.toward(KM, L.TOS_COL)
    shut = L.ease(kp, 14, 19)
    sq = L.ease(kp, 19, 27) - 0.45 * L.ease(kp, 34, 50)
    tr = 0.005 * math.sin(tc * 41.0) * L.ease(kp, 24, 32)
    pose = L.shoulder_bar(S0, hand_shape="grip" if shut > 0.5 else "open", squeeze=sq, tremble=tr)
    pose.update(expr="serious", blink=C.blink("d_kong6b", t), legs="stand", head=(4.0, 6.0, 0.0, 0.0), gaze=(-0.5, 0.7))
    c = F.__dict__.setdefault("_s154", {})
    if "tgt" not in c:                                      # the lens: on the glove where it closes (fixed for the shot)
        h, d, v, s = L.cu_place(F, a, loc, fd, fd + 35.0, DIST, LENS, est=2.0, view=V0, s=S0, **pose)
        an = B.anchors(a.a.spec, dict(pose), V0, S0)
        c["tgt"] = L.fig_world6(F, a, loc, an.get("hand_R") or an.get("wrist_R"))
        c["d"] = d
    tgt, d = c["tgt"], c["d"]
    F.camera(tgt + d * (DIST - 0.05 * smooth(u)) + Z(0.06), tgt + Vector((0.0, 0.0, 0.02)), F.pick(LENS, 28), focus=tgt, k=3.0, kmax=10)
    L.stand(a, loc, face=fd, view=V0, s=S0, **pose)
    L.point6("sc06_key", L.sp(30.0, 7.9, 3.1), 55.0, colour=(1.0, 0.70, 0.44), radius=0.7)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_kong6b,), glow=0.22, col=L.WARM)
