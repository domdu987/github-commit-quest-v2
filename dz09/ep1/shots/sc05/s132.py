"""S132 (C1)  'ก้องกำโทรศัพท์แน่น'  -- INSERT, drawn (the plan's B insert, drawn like S120 / S123 so the glove matches):
the dark phone in Kong's black glove; the four fingers close over the glass from the left edge (k 2-13, eased), the
thumb presses in from the right, then the grip tightens: knuckles whiten a little and the hand shakes (slow sines, no
frame jitter).  The screen is dead black with the street's reflection.
v2 (review): the hand mirrored -- the cuff low LEFT as in S120 / S123 / S126 / S128 (his left hand; v1 had it low right);
the four fingers differ a little in length and close one after another from slightly curled."""
from ep2d import *
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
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
K_CLOSE = (2, 13); K_SQZ = (13, 19)
FING = ((0.30, 0.50), (0.43, 0.56), (0.56, 0.53), (0.68, 0.42))     # (y on the phone, reach over the glass when closed)


def dead_screen(sw, sh):
    """black glass: a faint cool gradient and one soft diagonal of the street light."""
    g = np.linspace(0.0, 1.0, sh)[:, None]
    base = np.zeros((sh, sw, 3), np.float32)
    base[...] = np.array([8, 9, 12], np.float32)
    base += (1.0 - g)[..., None] * np.array([14, 16, 22], np.float32)
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", (sw, sh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(sw * 0.55, 0), (sw * 0.80, 0), (sw * 0.15, sh), (-sw * 0.10, sh)], fill=(200, 160, 120, 16))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(sw * 0.04)))
    return im


FING_L = (0.96, 1.08, 1.0, 0.88)          # finger lengths (v2: not four identical capsules)


def _hand(k):
    c = smooth(ramp(k, *K_CLOSE)); q = smooth(ramp(k, *K_SQZ))
    sh_x = (0.006 * math.sin(k * 1.9) + 0.003 * math.sin(k * 3.1 + 0.5)) * q
    sh_y = 0.004 * math.sin(k * 1.4 + 0.2) * q

    def fn(d, pad, pw, ph, img):
        ox, oy = sh_x * pw, sh_y * pw
        M = lambda x: 2 * pad + pw - x                     # v2: mirrored about the phone's centre line (the cuff low left)
        def rr(x0, y0, x1, y1, *a, **kw):
            d.rounded_rectangle((min(M(x0), M(x1)), y0, max(M(x0), M(x1)), y1), *a, **kw)
        # the palm behind the phone shows at the left edge; the wrist and cuff low left
        rr(pad + pw * 0.80 + ox, pad + ph * 0.22 + oy, pad + pw * 1.18 + ox, pad + ph * 0.86 + oy, int(pw * 0.14),
           fill=PH_GLOVE + (255,), outline=CL.INK_ + (255,), width=3)
        rr(pad + pw * 0.70 + ox, pad + ph * 0.82 + oy, pad + pw * 1.30 + ox, pad + ph * 1.10 + oy, int(pw * 0.06),
           fill=CL.CUFF + (255,), outline=CL.INK_ + (255,), width=3)
        d.rectangle((M(pad + pw * 1.30 + ox), pad + ph * 0.88 + oy, M(pad + pw * 0.70 + ox), pad + ph * 0.915 + oy), fill=CL.BAND + (255,))
        # the thumb on the right edge, pressing in
        ty = pad + ph * 0.50 + oy; tx = pad - pw * 0.10 + ox + pw * 0.10 * c
        rr(tx - pw * 0.10, ty - ph * 0.045, tx + pw * (0.10 + 0.10 * c), ty + ph * 0.045, int(pw * 0.06),
           fill=PH_GLOVE + (255,), outline=CL.INK_ + (255,), width=3)
        # four fingers over the glass from the left edge; each closes a little after the one above, from slightly curled
        fh = ph * 0.105
        for i, (fy, reach) in enumerate(FING):
            ci = 0.15 + 0.85 * smooth(ramp(k, K_CLOSE[0] + i, K_CLOSE[1] + i))
            y = pad + ph * fy + oy + (i - 1.5) * ph * 0.004 * q
            x1 = pad + pw * 1.02 + ox
            x0 = x1 - pw * (0.16 + reach * ci) * FING_L[i]
            col = tuple(int(v + 14 * q) for v in PH_GLOVE)
            rr(x0, y - fh * 0.5, x1, y + fh * 0.5, int(fh * 0.48), fill=col + (255,), outline=CL.INK_ + (255,), width=3)
            # knuckle crease and the fingertip seam
            kx = M(x0 + (x1 - x0) * 0.45)
            d.line([(kx, y - fh * 0.30), (kx, y + fh * 0.30)], fill=CL.SEAM + (255,), width=2)
            d.arc((M(x0 + fh * 0.70), y - fh * 0.32, M(x0 + fh * 0.10), y + fh * 0.32), 280, 80, fill=(120, 124, 134, 255), width=2)
    return fn


PH_GLOVE = CL.GLOVE


def draw(ctx):
    k = ctx.k
    q = smooth(ramp(k, *K_SQZ))
    return PH.phone(ctx, dead_screen, tilt=7.0 - 1.5 * ctx.u - 0.4 * math.sin(k * 1.7) * q, cx=0.54, cy=0.45, pw=0.56,
                    hand=_hand(k))
