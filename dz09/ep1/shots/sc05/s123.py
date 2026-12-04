"""S123 (C1)  lead-in to 'พ่อ!'  -- INSERT, drawn: the incoming call on Kong's phone in his black glove: the daughter's
avatar (the wallpaper drawing of scene 04), น้ำเหนือ, ลูกสาว; the frame buzzes (3 px at 720); his gloved thumb drags the
answer knob across (k 2-7) and the call screen comes up with the timer at 00:00 as her voice starts (k 7)."""
from ep2d import *
import os, sys, math, importlib.util
from common import smooth, ramp


def _cl():
    if "sc05_call2d" not in sys.modules:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "call2d.py")
        sp = importlib.util.spec_from_file_location("sc05_call2d", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc05_call2d"] = m; sp.loader.exec_module(m)
    return sys.modules["sc05_call2d"]


CL = _cl(); PH = CL.PH
DEPS = list(CL.DEPS)
CLASS = "C1"
K_SW = (2, 7)                     # the answer drag; the call is live from K_SW[1] (= 'พ่อ!' at k 7)


def _thumb(k):
    f = smooth(ramp(k, K_SW[0], K_SW[1] - 1))
    if k < K_SW[0]:
        a = smooth(ramp(k, -2, K_SW[0]))                        # coming onto the knob
        return (0.186 - 0.10 * (1 - a), 0.88 + 0.16 * (1 - a))
    if k < K_SW[1] + 1:
        return (0.186 + 0.628 * f, 0.88)
    up = smooth(ramp(k, K_SW[1] + 1, K_SW[1] + 6))              # and away, down off the glass
    return (0.814 - 0.20 * up, 0.88 + 0.30 * up) if up < 1 else None


def draw(ctx):
    k = ctx.k
    buzz = k < K_SW[0] + 2
    jx = (1 if k % 2 == 0 else -1) * (3.0 / 720.0) if buzz else 0.0
    jy = (-1 if k % 2 == 0 else 1) * (1.5 / 1280.0) if buzz else 0.0
    return PH.phone(ctx, CL.incoming(k, K_SW), tilt=2.5 - 1.5 * ctx.u, cx=0.50 + jx, cy=0.52 + jy, pw=0.72,
                    hand=CL.hand_hold(k, thumb=_thumb(k)))
