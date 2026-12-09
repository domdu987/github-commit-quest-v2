"""S128 (C1)  'สัญญาณก็ขาด'  -- INSERT, drawn: the meter at zero, then สายหลุด / ไม่มีสัญญาณ; the screen dims to black and
Kong's own face shows in the dark glass (his S121 close-up, mirrored and dimmed, when that frame exists; a drawn head
and shoulders otherwise)."""
from ep2d import *
import os, sys, math, importlib.util
from PIL import Image
from common import smooth, ramp


def _cl():
    if "sc05_call2d" not in sys.modules:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "call2d.py")
        sp = importlib.util.spec_from_file_location("sc05_call2d", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc05_call2d"] = m; sp.loader.exec_module(m)
    return sys.modules["sc05_call2d"]


CL = _cl(); PH = CL.PH
DEPS = list(CL.DEPS) + [os.path.join(os.path.dirname(os.path.abspath(__file__)), "s121.py")]   # its reflection is S121's frame
CLASS = "C1"
CALL_T0 = (102 + 7) / 24.0
K_LOST = (3, 7); K_DIM = (17, 29); REFL_K = 30          # the S121 frame used for the reflection


def draw(ctx):
    k = ctx.k
    sec = (ctx.shot["f0"] + min(k, K_LOST[0])) / 24.0 - CALL_T0
    # v2 (review): a hard switch on the beat (any cross-fade overlaps two text states at phone size)
    lost = 0.0 if k < 5 else 1.0; dim = smooth(ramp(k, *K_DIM))
    refl = None
    if dim > 0:
        p = ctx.frame_path("S121", REFL_K)
        try:
            refl = Image.open(p).convert("RGB") if os.path.exists(p) else None
        except Exception:
            refl = None
        if refl is None: refl = CL.silhouette(180, 360)
    fn = CL.in_call(sec, 0.0, weak=1.0 - lost, lost=lost, dim=dim, refl=refl, refl_a=0.55 * dim)
    return PH.phone(ctx, fn, tilt=-1.0 + 0.6 * ctx.u, cx=0.50, cy=0.52, pw=0.72, hand=CL.hand_hold(k))
