"""S137 (A)  'ใครโดนกัดมาบ้าง / ก็ไม่รู้!'  -- the reverse from inside (the guard's side), 26 mm, bars across the frame: Kong at
the leaf by the chained post (screen left edge); Praew and James along the bars; Tos half a step behind them on James's
far side (screen right), arms crossed over the torn sleeve.  On 'โดนกัด' Tos's eyes (and a little of his head)
drop to his arm, eased, and come back up before 'ก็ไม่รู้!'.  The forecourt lamp behind the lens keys them through the
bars; the street lamp behind them rims them.
v2 (review, Tos only): the beat read as 2 px of eye travel and an in-plane roll.  Now his face changes to 'guilty'
(eyes down, brows knit, sweat) under a forced blink (K_BLINK_IN), his head turns toward the clamped arm and drops (yaw
TOS_YAW, roll, chin dy), eased over K_DOWN, held, and comes back up on 'ก็ไม่รู้!' (K_UP) under a second blink that
gives him his 'evasive' face back."""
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
LOC = "RIV"; CLASS = "A"; CAST = ["d_kong6", "d_praew", "d_james", "d_tost"]
# the four at the leaf as this lens sees them (local x, y): staggered in depth so all four faces read in a 9:16 frame
# (Kong at the left edge, half in; Tos to James's right and behind, clear of the others' heads: the frame is 9:16)
MK = dict(d_kong6=(3.05, -0.30), d_praew=(2.45, -0.80), d_james=(1.35, -0.65), d_tost=(0.55, -1.55))
# v2: Tos's beat on the twos clock (shot frames): the eyes shut over [a, b), the guilty face over K_FACE (it starts and
# ends inside a shut-eye span, so the eye drawing never snaps open-to-open); the head down over K_DOWN, back up over K_UP
K_BLINK_IN, K_FACE, K_BLINK_OUT = (6, 10), (8, 30), (28, 32)
K_DOWN, K_UP = (7, 12), (29, 35)
TOS_YAW, TOS_ROLL, TOS_DY = 20.0, 10.0, 0.05


def setup(F):
    L.prep6(F)


def frame(F, g, t, u):
    L.always6(F, g)
    tau, tc, tt = L.clock(F, t)
    cam = L.gp(1.85, 3.0 - 0.12 * smooth(u), 1.75)
    F.camera(cam, L.gp(1.85, -1.0, 1.65), F.pick(26, 22), focus=L.gp(1.8, -0.9, 2.0), k=3.0, kmax=10)
    # Tos's eyes drop on the word and come back (eased; the head follows a little behind the eyes).  v2: on the frame
    # keys above ('ใครโดนกัดมาบ้าง' starts at k 0, 'ก็ไม่รู้!' at k 28), a real turn and dip under the guilty face
    kp = tau * 24.0
    down = L.ease(kp, K_DOWN[0] - 1, K_DOWN[1] - 2) * (1.0 - L.ease(kp, K_UP[0] - 1, K_UP[1] - 2))
    hd = L.ease(kp, *K_DOWN) * (1.0 - L.ease(kp, *K_UP))
    guilty = K_FACE[0] <= kp < K_FACE[1]                     # the face drawing changes only inside the two blinks
    blink_t = K_BLINK_IN[0] <= kp < K_BLINK_IN[1] or K_BLINK_OUT[0] <= kp < K_BLINK_OUT[1]
    for key, (x, y) in MK.items():
        a = getattr(F, key)
        loc = L.gp(x, y)
        # Kong turned in toward the guard (228, not 180): his 3/4 then faces screen right with the pack's crowbar hook on
        # his far side, off the frame's left edge (at 180 the hook landed on Praew's face, and his rel angle sat on the
        # front / q edge, so the dolly flipped his drawing at k 5)
        fc = 228.0 if key == "d_kong6" else 180.0
        v, s = L.vs(F, loc, fc)
        pose = dict(blink=C.blink(key, t))
        if key == "d_kong6":
            pose.update(expr="serious", lean=-2.0, arm_r="down", arm_l="down", arm_n="down", arm_f="down")
        elif key == "d_praew":
            pose.update(expr="worried", arm_r="down", arm_l="down", arm_n="down", arm_f="down")
        elif key == "d_james":
            pose.update(expr="serious", visor="up", arm_r="down", arm_l="down", arm_n="down", arm_f="down")
        else:
            pose.update(L.tos_pose(v, s, "guilty" if guilty else "evasive"))
            pose["head"] = (TOS_YAW * hd, TOS_ROLL * hd, 0.0, TOS_DY * hd)
            pose["gaze"] = (-0.4 * down, 0.55 + 1.2 * down)
            pose["blink"] = 2 if blink_t else (0 if down > 0.15 else pose["blink"])
        L.stand(a, loc, face=fc, view=v, s=s, **pose)
    return L.post6("RIV")


def late(F, g, t, u):
    L.fin6(F, "riv_fore_2", (F.d_kong6, F.d_praew, F.d_james, F.d_tost), glow=0.22, col=L.WARM)
