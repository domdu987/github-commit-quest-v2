"""S123 (C1)  lead-in to 'พ่อ!'  -- INSERT, drawn: the incoming call on Kong's phone in his black glove: the daughter's
avatar (the wallpaper drawing of scene 04), น้ำเหนือ, ลูกสาว; the frame buzzes (3 px at 720); his gloved thumb drags the
answer knob across (k 12-17) and the call screen comes up with the timer at 00:00 as her voice starts (k 17).
v2 (review): the shot leads 'พ่อ!' by 0.70 s (was 0.30; 29 frames, S122 gives up 10), so the card holds clean for 0.3 s
and is read for 0.5 s before the swipe; the swipe still lands on 'พ่อ!' (scene f109, S126's CALL_T0).  The thumb is
S120's, from the lower right, its tip under the knob so the green knob and its glyph stay visible; the slider label is
translucent again (call2d's layer fix)."""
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
K_SW = (12, 17)                   # the answer drag; the call is live from K_SW[1] (= 'พ่อ!' at k 17, scene f109)
K_IN = (7, 12)                    # the thumb comes in from the lower right onto the knob
BUZZ = (0, 9)                     # the frame buzzes (the mix puts a 9-frame buzz at k 0)
TIP_DY = 0.034                    # the thumb tip this far under the knob's centre (screen fraction): the knob stays readable


def _thumb(k):
    f = smooth(ramp(k, K_SW[0], K_SW[1] - 1))
    y = 0.88 + TIP_DY
    if k < K_IN[0]:
        return None
    if k < K_SW[0]:
        a = smooth(ramp(k, K_IN[0], K_SW[0]))                   # coming onto the knob from the lower right
        return (0.186 + 0.30 * (1 - a), y + 0.22 * (1 - a))
    if k < K_SW[1] + 1:
        return (0.186 + 0.628 * f, y)
    up = smooth(ramp(k, K_SW[1] + 1, K_SW[1] + 6))              # and away, down off the glass
    return (0.814 + 0.12 * up, y + 0.30 * up) if up < 1 else None


def draw(ctx):
    k = ctx.k
    buzz = BUZZ[0] <= k < BUZZ[1]
    jx = (1 if k % 2 == 0 else -1) * (3.0 / 720.0) if buzz else 0.0
    jy = (-1 if k % 2 == 0 else 1) * (1.5 / 1280.0) if buzz else 0.0
    return PH.phone(ctx, CL.incoming(k, K_SW), tilt=2.5 - 1.5 * ctx.u, cx=0.50 + jx, cy=0.52 + jy, pw=0.72,
                    hand=CL.hand_hold(k, thumb=_thumb(k)))
