"""S118 (C1)  'ผมเคยไปส่งอาหาร'  -- INSERT, drawn: James's phone, a delivery map drawn for this film (no brand, no real
app): a blue dot under a grey road band (they are under the expressway), a walking route growing up the streets to a
building marked with a plain green cross beside a blue river band, the card 'เดิน 9 นาที' on top; further along the
river a small pier symbol.  Night bokeh and rain around the phone; one drop on the glass."""
from ep2d import *
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import epcommon as E
from common import smooth, ramp


def _ph():
    if "sc04_phone2d" not in sys.modules:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "phone2d.py")
        sp = importlib.util.spec_from_file_location("sc04_phone2d", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc04_phone2d"] = m; sp.loader.exec_module(m)
    return sys.modules["sc04_phone2d"]


PH = _ph()
DEPS = [PH.__file__]
CLASS = "C1"
ROUTE = [(0.30, 0.735), (0.345, 0.735), (0.345, 0.452), (0.345, 0.27), (0.50, 0.27), (0.585, 0.27), (0.585, 0.325)]


def _poly_part(pts, f):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L); want = tot * f; out = [pts[0]]
    for i, l in enumerate(L):
        if want <= l:
            a = want / l if l else 0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * a, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * a)); break
        out.append(pts[i + 1]); want -= l
    return out


def map_screen(k, n):
    def fn(sw, sh):
        im = Image.new("RGB", (sw, sh), (236, 232, 224)); d = ImageDraw.Draw(im, "RGBA")
        P = lambda x, y: (x * sw, y * sh)
        d.polygon([P(0.05, 0.50), P(0.24, 0.48), P(0.26, 0.60), P(0.06, 0.62)], fill=(204, 226, 192))          # a park
        for x in (0.12, 0.345, 0.585, 0.80):
            d.rectangle((x * sw - 0.016 * sw, 0, x * sw + 0.016 * sw, sh), fill=(250, 249, 245))
        for y in (0.10, 0.27, 0.452, 0.62, 0.86):
            d.rectangle((0, y * sh - 0.010 * sh, sw, y * sh + 0.010 * sh), fill=(250, 249, 245))
        for (x0, y0, x1, y1) in ((0.40, 0.12, 0.56, 0.25), (0.15, 0.29, 0.32, 0.43), (0.40, 0.47, 0.56, 0.60), (0.62, 0.47, 0.76, 0.60), (0.15, 0.64, 0.32, 0.84)):
            d.rectangle((x0 * sw, y0 * sh, x1 * sw, y1 * sh), fill=(224, 219, 209))
        # the river
        river = [P(0.78, 0.0), P(0.98, 0.0), P(0.96, 0.25), P(1.0, 0.55), P(1.0, 1.0), P(0.90, 1.0), P(0.86, 0.62), P(0.80, 0.35)]
        d.polygon(river, fill=(146, 192, 236))
        # the hospital: building + plain green cross badge
        d.rectangle((0.61 * sw, 0.29 * sh, 0.76 * sw, 0.43 * sh), fill=(214, 207, 196))
        bx, by, br = 0.585 * sw, 0.345 * sh, 0.075 * sw
        # the pier, further along the river
        px_, py_, pr = 0.885 * sw, 0.215 * sh, 0.05 * sw
        d.ellipse((px_ - pr, py_ - pr, px_ + pr, py_ + pr), fill=(36, 104, 196), outline=(255, 255, 255), width=max(2, sw // 120))
        d.line([(px_ - pr * 0.5, py_ - pr * 0.25), (px_ + pr * 0.5, py_ - pr * 0.25)], fill=(255, 255, 255), width=max(2, sw // 110))
        d.line([(px_, py_ - pr * 0.25), (px_, py_ + pr * 0.25)], fill=(255, 255, 255), width=max(2, sw // 110))
        for s_ in (-1, 1):
            d.arc((px_ - pr * 0.55 + s_ * pr * 0.0, py_ + pr * 0.15, px_ + pr * 0.55, py_ + pr * 0.60), 20, 160, fill=(255, 255, 255), width=max(1, sw // 160))
        # the route (dashed), growing
        f = smooth(ramp(k, 2, 0.62 * n))
        pts = [P(*q) for q in _poly_part(ROUTE, max(f, 0.001))]
        dash = 0.026 * sh; wid = max(3, int(0.022 * sw))
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]; L_ = math.dist(a, b); m = int(L_ // dash)
            for j in range(0, m + 1, 2):
                t0, t1 = j * dash / max(L_, 1e-6), min(1.0, (j + 1) * dash / max(L_, 1e-6))
                if t0 >= 1: break
                d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=(38, 112, 226), width=wid)
        # the blue dot, then the expressway band over it (they are under it)
        dx, dy = P(0.30, 0.735); pr2 = 0.034 * sw; pulse = 0.5 + 0.5 * math.sin(k * 0.45)
        rr = pr2 * (1.8 + 0.9 * pulse); d.ellipse((dx - rr, dy - rr, dx + rr, dy + rr), fill=(38, 112, 226, int(60 * (1 - 0.5 * pulse))))
        d.ellipse((dx - pr2 * 1.3, dy - pr2 * 1.3, dx + pr2 * 1.3, dy + pr2 * 1.3), fill=(255, 255, 255))
        d.ellipse((dx - pr2, dy - pr2, dx + pr2, dy + pr2), fill=(38, 112, 226))
        band = [P(0.0, 0.69), P(1.0, 0.715), P(1.0, 0.785), P(0.0, 0.76)]
        d.polygon(band, fill=(132, 138, 146, 150))
        d.line([P(0.0, 0.69), P(1.0, 0.715)], fill=(104, 110, 118, 200), width=max(2, sw // 140))
        d.line([P(0.0, 0.76), P(1.0, 0.785)], fill=(104, 110, 118, 200), width=max(2, sw // 140))
        pin = smooth(ramp(k, 0.55 * n, 0.70 * n))
        r2 = br * (0.6 + 0.4 * pin)
        d.rounded_rectangle((bx - r2, by - r2 - 0.6 * r2, bx + r2, by + r2 - 0.6 * r2), int(r2 * 0.35), fill=(255, 255, 255), outline=(30, 140, 80), width=max(2, sw // 110))
        cw_ = r2 * 0.28
        d.rectangle((bx - cw_, by - 0.6 * r2 - r2 * 0.70, bx + cw_, by - 0.6 * r2 + r2 * 0.70), fill=(30, 150, 84))
        d.rectangle((bx - r2 * 0.70, by - 0.6 * r2 - cw_, bx + r2 * 0.70, by - 0.6 * r2 + cw_), fill=(30, 150, 84))
        # the card on top
        d.rounded_rectangle((0.05 * sw, 0.035 * sh, 0.95 * sw, 0.135 * sh), int(0.04 * sw), fill=(255, 255, 255, 245), outline=(210, 206, 198), width=1)
        fs = int(0.10 * sw); fnt = font(fs)
        ix, iy = 0.14 * sw, 0.085 * sh                       # a walking figure icon
        lw = max(2, sw // 90)
        d.ellipse((ix - fs * 0.10, iy - fs * 0.52, ix + fs * 0.10, iy - fs * 0.32), fill=(38, 112, 226))
        d.line([(ix, iy - fs * 0.30), (ix - fs * 0.04, iy + fs * 0.06)], fill=(38, 112, 226), width=lw)
        d.line([(ix - fs * 0.04, iy + fs * 0.06), (ix - fs * 0.20, iy + fs * 0.36)], fill=(38, 112, 226), width=lw)
        d.line([(ix - fs * 0.04, iy + fs * 0.06), (ix + fs * 0.14, iy + fs * 0.36)], fill=(38, 112, 226), width=lw)
        d.line([(ix - fs * 0.02, iy - fs * 0.20), (ix + fs * 0.18, iy - fs * 0.04)], fill=(38, 112, 226), width=lw)
        d.line([(ix - fs * 0.02, iy - fs * 0.20), (ix - fs * 0.20, iy - fs * 0.02)], fill=(38, 112, 226), width=lw)
        d.text((0.24 * sw, iy), "เดิน 9 นาที", font=fnt, fill=(24, 26, 30), anchor="lm")
        PH.drop(im, 0.70 * sw, 0.56 * sh, 0.05 * sw, alpha=0.9)
        return im
    return fn


def _hand(d, pad, pw, ph, img):
    """James's fingers round the left edge (dark wet sleeve below), thumb resting on the bezel."""
    sk = (196, 144, 108, 255); ink = (16, 14, 16, 255)
    for i in range(3):
        y = pad + ph * (0.58 + 0.085 * i); x = pad + pw * 0.005
        d.rounded_rectangle((x - pw * 0.06, y, x + pw * 0.05, y + ph * 0.06), int(pw * 0.03), fill=sk, outline=ink, width=2)
    d.rounded_rectangle((pad - pw * 0.22, pad + ph * 0.80, pad + pw * 0.10, pad + ph * 1.05), int(pw * 0.05), fill=(44, 62, 50, 255), outline=ink, width=2)


def draw(ctx):
    return PH.phone(ctx, map_screen(ctx.k, ctx.n), tilt=-5.0 + 3.0 * ctx.u, cx=0.52 - 0.01 * ctx.u, cy=0.50, pw=0.72, hand=_hand)
