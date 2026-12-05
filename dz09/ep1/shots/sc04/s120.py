"""S120 (C1)  'ยังไม่มีสาย / จากลูก'  -- INSERT, drawn: Kong's lock screen in his black glove: 22:54 over the avatar wallpaper
(the daughter's drawing, v10/film/tex/avatar.png), no notification.  Two rain drops land on the glass; his gloved thumb
wipes one off (a smear that fades), then drags the brightness down: a slim slider appears at the right edge and the
whole screen dims."""
from ep2d import *
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import epcommon as E
from common import smooth, ramp


def _ph():
    if "sc04_phone2d" not in sys.modules:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phone2d.py")
        sp = importlib.util.spec_from_file_location("sc04_phone2d", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc04_phone2d"] = m; sp.loader.exec_module(m)
    return sys.modules["sc04_phone2d"]


PH = _ph()
AVATAR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "v10", "film", "tex", "avatar.png"))
DEPS = [PH.__file__, AVATAR]
CLASS = "C1"
K_A, K_B = 5, 11                  # the two drops land
K_W0, K_W1 = 17, 27               # the thumb wipes drop B
K_B0, K_B1 = 30, 45               # the brightness drag
# v2 (review): the thumb is a tapered gloved thumb entering at 35 deg from the lower right (it was a horizontal pill that
# crossed the avatar's mouth at k21-30); drop B sits on the outer left cheek and the wipe runs along the thumb's own axis,
# so the path stays below the mouth and away from the eyes.
DROP_B = (0.27, 0.74, 0.080)                                # fractions of the screen (x, y, r / width)
W_P0, W_P1, W_HIT = (0.49, 0.94), (0.17, 0.66), 0.71        # the wipe's tip path (screen fractions) and where it meets B
TH_ANG = 50.0                                              # the thumb's axis, degrees below horizontal, base toward the lower right
# (v2 check: at 35 deg with the path 0.03 higher the thumb's upper edge still clipped the smile's left corner at k24-27)
GLOVE = (50, 53, 60); CUFF = (194, 85, 28); BAND = (205, 210, 214); INK_ = (12, 12, 14)


def lock_screen(k, n):
    av = Image.open(AVATAR).convert("RGB")
    def fn(sw, sh):
        sc = sh / av.size[1] * 1.0
        a2 = av.resize((int(av.size[0] * sc), int(av.size[1] * sc)), Image.LANCZOS)
        x0 = (a2.size[0] - sw) // 2
        im = a2.crop((x0, 0, x0 + sw, sh)).convert("RGBA")
        # dark top gradient for the clock
        g = Image.new("L", (1, sh)); g.putdata([int(150 * max(0.0, 1 - y / (0.38 * sh))) for y in range(sh)])
        im.alpha_composite(Image.merge("RGBA", [Image.new("L", (sw, sh), 8)] * 3 + [g.resize((sw, sh))]))
        d = ImageDraw.Draw(im, "RGBA")
        # lock glyph and the time
        lx, ly, ls = sw * 0.5, sh * 0.055, sw * 0.045
        d.arc((lx - ls * 0.55, ly - ls * 1.05, lx + ls * 0.55, ly + ls * 0.05), 180, 360, fill=(240, 242, 248, 255), width=max(2, sw // 140))
        d.rounded_rectangle((lx - ls * 0.75, ly - ls * 0.45, lx + ls * 0.75, ly + ls * 0.65), int(ls * 0.2), fill=(240, 242, 248, 255))
        d.text((sw * 0.5, sh * 0.15), "22:54", font=font(int(0.25 * sw)), fill=(244, 246, 252, 255), anchor="mm")
        d.rounded_rectangle((sw * 0.36, sh * 0.965, sw * 0.64, sh * 0.975), int(sh * 0.006), fill=(255, 255, 255, 200))
        # drops
        A = (0.66 * sw, 0.42 * sh, 0.070 * sw); Bd = (DROP_B[0] * sw, DROP_B[1] * sh, DROP_B[2] * sw)
        if k >= K_A:
            f = (k - K_A) / 3.0
            if f < 1: PH.splash(im, A[0], A[1], A[2], f)
            PH.drop(im, *A, alpha=min(1.0, 0.4 + f))
        wipe = smooth(ramp(k, K_W0, K_W1))
        if k >= K_B:
            f = (k - K_B) / 3.0
            if f < 1: PH.splash(im, Bd[0], Bd[1], Bd[2], f)
            if wipe < W_HIT or k < K_W0:
                PH.drop(im, *Bd, alpha=min(1.0, 0.4 + f))
            else:
                fade = 1.0 - smooth(ramp(k, K_W1, K_W1 + 12))
                if fade > 0: PH.drop(im, Bd[0], Bd[1], Bd[2], alpha=fade, smear=min(1.0, 0.4 + wipe))
        # the brightness slider
        b = smooth(ramp(k, K_B0, K_B1)); show = smooth(ramp(k, K_B0 - 3, K_B0 + 2))
        level = 0.88 - 0.62 * b
        out = im
        if show > 0:
            x0_, x1_, y0_, y1_ = sw * 0.76, sw * 0.92, sh * 0.24, sh * 0.62
            d.rounded_rectangle((x0_, y0_, x1_, y1_), int(sw * 0.06), fill=(40, 42, 50, int(170 * show)))
            d.rounded_rectangle((x0_, y1_ - (y1_ - y0_) * level, x1_, y1_), int(sw * 0.06), fill=(250, 250, 252, int(235 * show)))
            cx_, cy_, r_ = (x0_ + x1_) / 2, y1_ - sh * 0.04, sw * 0.022
            d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(120, 124, 134, int(255 * show)))
            for i in range(8):
                a = i * math.pi / 4
                d.line([(cx_ + 1.5 * r_ * math.cos(a), cy_ + 1.5 * r_ * math.sin(a)), (cx_ + 2.1 * r_ * math.cos(a), cy_ + 2.1 * r_ * math.sin(a))], fill=(120, 124, 134, int(255 * show)), width=max(1, sw // 200))
        dim = 1.0 - 0.62 * b
        out = ImageEnhance.Brightness(out.convert("RGB")).enhance(dim)
        return out
    return fn


def _thumb(d, tip, pw):
    """a tapered gloved thumb: rounded tip at `tip`, its base off toward the lower right at TH_ANG, inked like the fingers."""
    a = math.radians(TH_ANG); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    L_, rt, rb = 0.62 * pw, 0.070 * pw, 0.098 * pw
    cx, cy = tip[0] + ux * rt, tip[1] + uy * rt
    pts = [(cx + rt * math.cos(a + math.pi / 2 + math.pi * i / 10), cy + rt * math.sin(a + math.pi / 2 + math.pi * i / 10)) for i in range(11)]
    bx, by = tip[0] + ux * L_, tip[1] + uy * L_
    pts += [(bx - nx * rb, by - ny * rb), (bx + nx * rb, by + ny * rb)]
    d.polygon(pts, fill=GLOVE + (255,), outline=INK_ + (255,))
    d.line(pts + [pts[0]], fill=INK_ + (255,), width=2)
    kx, ky = tip[0] + ux * 0.30 * pw, tip[1] + uy * 0.30 * pw                     # the knuckle crease and a seam highlight
    d.line([(kx - nx * rt * 0.8, ky - ny * rt * 0.8), (kx + nx * rt * 0.5, ky + ny * rt * 0.5)], fill=(30, 32, 38, 255), width=2)
    d.line([(cx + ux * rt * 0.4 - nx * rt * 0.45, cy + uy * rt * 0.4 - ny * rt * 0.45), (cx + ux * rt * 2.4 - nx * rt * 0.55, cy + uy * rt * 2.4 - ny * rt * 0.55)],
           fill=(110, 114, 124, 255), width=2)


def _hand(k):
    def fn(d, pad, pw, ph, img):
        # glove fingers round the left edge, the cuff at the bottom left
        for i in range(3):
            y = pad + ph * (0.52 + 0.09 * i); x = pad + pw * 0.005
            d.rounded_rectangle((x - pw * 0.07, y, x + pw * 0.06, y + ph * 0.065), int(pw * 0.03), fill=GLOVE + (255,), outline=INK_ + (255,), width=2)
            d.line([(x - pw * 0.04, y + ph * 0.02), (x + pw * 0.02, y + ph * 0.02)], fill=(96, 100, 110, 255), width=2)
        d.rounded_rectangle((pad - pw * 0.30, pad + ph * 0.80, pad + pw * 0.10, pad + ph * 1.06), int(pw * 0.05), fill=CUFF + (255,), outline=INK_ + (255,), width=2)
        d.rectangle((pad - pw * 0.30, pad + ph * 0.86, pad + pw * 0.10, pad + ph * 0.89), fill=BAND + (255,))
        # the thumb: wipe across drop B, then the brightness drag at the right edge
        m = 0.035 * pw; sw, sh = pw - 2 * m, ph - 2 * m
        X = lambda fx: pad + m + fx * sw; Y = lambda fy: pad + m + fy * sh
        wipe = smooth(ramp(k, K_W0 - 2, K_W1 + 2)); drag = smooth(ramp(k, K_B0, K_B1))
        th = None
        if K_W0 - 3 <= k <= K_W1 + 3:
            w = smooth(ramp(k, K_W0, K_W1)); back = smooth(ramp(k, K_W1 - 1, K_W1 + 3))
            w = w * (1.0 - 0.55 * back)                                       # in along its axis over the drop, then off again
            enter = smooth(ramp(k, K_W0 - 3, K_W0 + 1)) * (1.0 - smooth(ramp(k, K_W1 + 1, K_W1 + 3)))
            fx = W_P0[0] + (W_P1[0] - W_P0[0]) * w + 0.30 * (1.0 - enter); fy = W_P0[1] + (W_P1[1] - W_P0[1]) * w + 0.21 * (1.0 - enter)
            th = (X(fx), Y(fy))
        elif K_B0 - 4 <= k:
            enter = smooth(ramp(k, K_B0 - 4, K_B0))
            th = (X(0.90 + 0.30 * (1 - enter)), Y(0.62 - 0.38 * (0.88 - 0.62 * drag)))
        if th is not None:
            _thumb(d, th, pw)
    return fn


def draw(ctx):
    return PH.phone(ctx, lock_screen(ctx.k, ctx.n), tilt=3.0 - 2.0 * ctx.u, cx=0.50, cy=0.50, pw=0.72, hand=_hand(ctx.k))
