"""S126 (C1)  'ครั้งนี้ / พ่ออย่าผิดสัญญานะ'  -- INSERT, drawn: the call screen in his trembling glove: the timer runs
(counted from the real answer in S123: 00:05 .. 00:08), the signal meter falls 2, 1, 0 and 'สัญญาณอ่อน' comes up."""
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
CALL_T0 = (92 + 17) / 24.0        # scene seconds of the answer (S123 f0 + K_SW[1]; v2 cut: still scene f109)
BAR_1, BAR_0 = (16, 22), (40, 46) # the meter loses its 2nd bar, then its last
K_WEAK = (20, 28)


def draw(ctx):
    k = ctx.k
    sec = (ctx.scene.g_base + ctx.shot["f0"] + k - ctx.scene.g_base) / 24.0 - CALL_T0
    n = 2.0 - smooth(ramp(k, *BAR_1)) - smooth(ramp(k, *BAR_0))
    weak = smooth(ramp(k, *K_WEAK))
    # the tremor: two slow sines (no frame-to-frame jitter), growing as the signal goes
    a = 0.4 + 0.6 * weak
    tr = (a * 0.004 * math.sin(k * 0.9) + a * 0.002 * math.sin(k * 2.3 + 1.0), a * 0.003 * math.sin(k * 1.3 + 0.4))
    return PH.phone(ctx, CL.in_call(sec, n, weak=weak), tilt=-1.5 + 0.8 * math.sin(k * 0.7) * a, cx=0.50 + tr[0], cy=0.52 + tr[1],
                    pw=0.72, hand=CL.hand_hold(k, tremor=(tr[0] * 0.5, tr[1] * 0.5)))
