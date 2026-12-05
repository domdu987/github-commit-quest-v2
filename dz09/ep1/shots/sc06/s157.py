"""S157 (A)  'วิ่งเข้ามา'  -- CU James (40 mm, from the south-south-west, the gap's side), where he backed off to: still
on the argument (head turned to Tos, screen left), then the footsteps: his head WHIPS round toward the gap (k 6-10, a
head turn within the 3/4 drawing, no view change), eyes wide, visor up; his mouth shapes 'พี่' (k 14-27: shut, then the
round "o" lip shape, then half open) -- calling Kong, no sound of it in the mix.  Lit from the gap's side."""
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
LOC = "SITE"; CLASS = "A"; CAST = ["d_james"]
JM = L.JAMES_OFF[1]
FACE = 300.0                                                # his body: between Tos and the gap
BEAR, DIST, LENS = 340.0, 1.75, 40                          # helmet ~0.8 of the frame width
K_WHIP = (6, 10)


def setup(F):
    L.prep6(F)


def _mouth(kp):
    if kp < 14.0:
        return {}
    if kp < 16.0:                                           # 'p': lips together (the face's own shut mouth)
        return {}
    lvl = 0.42 * L.ease(kp, 16, 18) - 0.20 * L.ease(kp, 22, 27)
    # the round "o", not the spread "e": with the wide alarm eyes the spread lips read as a grin on the stills
    return {"mouth": ("o", max(lvl, 0.0))} if lvl > 0.07 else {}


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    kp = tc * 24.0                                          # the whip on ones
    a = F.d_james
    loc = L.sp(*JM)
    w = L.ease(kp, *K_WHIP)
    over = 0.10 * math.sin(math.pi * min(1.0, max(0.0, (kp - 10.0) / 4.0)))      # a small overshoot as it stops
    yaw = 16.0 - 38.0 * w - 6.0 * over
    expr = "serious" if kp < 8.0 else "sc06_alarm"
    pose = dict(expr=expr, blink=C.blink("d_james", t) if kp < 4.0 else 0, visor="up", lean=-2.0 * w,
                head=(yaw, -2.0 + 3.0 * w, 0.0, 0.0), gaze=(-1.4 + 1.2 * w, 0.2), arm_n="down", arm_f="down")
    pose.update(_mouth(kp))
    c = F.__dict__.setdefault("_s157", {})
    if "head" not in c:                                     # the lens: on his head at the end of the whip
        h, d, v, s = L.cu_place(F, a, loc, FACE, BEAR, DIST, LENS, est=2.35, view="q", **dict(pose, head=(-22.0, 1.0, 0.0, 0.0)))
        c.update(head=h, d=d, v=v, s=s)
    h, d, v, s = c["head"], c["d"], c["v"], c["s"]
    F.camera(h + d * DIST + Z(0.02), h + Z(-0.16), F.pick(LENS, 32), focus=h, k=3.0, kmax=10)
    L.stand(a, loc, face=FACE, view=v, s=s, **pose)
    L.point6("sc06_key", L.sp(31.0, 5.4, 2.9), 60.0, colour=(1.0, 0.68, 0.40), radius=0.7)
    return L.post6("SITE")


def late(F, g, t, u):
    L.fin6(F, "sc06_key", (F.d_james,), glow=0.24, col=L.WARM)
