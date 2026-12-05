"""call2d.py -- the drawn call screens of scene 05's C1 inserts (S123 incoming call, S126 weak signal, S128 call lost,
S132 the glove closing on the dark phone).  Pure PIL / numpy (no bpy).  The phone body, the night background, the rain
and the drops come from scene 04's phone2d.py (loaded read only, under the same module name as scene 04 uses).
The screen design is generic (no brand, no status bar): the daughter's avatar is scene 04's wallpaper drawing
(v10/film/tex/avatar.png).  Captions sit at y 0.64-0.76 of the frame: nothing that must be read is drawn there."""
import os, sys, math, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
from ep2d import font
from common import smooth, ramp

HERE = os.path.dirname(os.path.abspath(__file__))


def _ph():
    if "sc04_phone2d" not in sys.modules:
        p = os.path.abspath(os.path.join(HERE, "..", "sc04", "phone2d.py"))
        sp = importlib.util.spec_from_file_location("sc04_phone2d", p); m = importlib.util.module_from_spec(sp)
        sys.modules["sc04_phone2d"] = m; sp.loader.exec_module(m)
    return sys.modules["sc04_phone2d"]


PH = _ph()
AVATAR = os.path.abspath(os.path.join(HERE, "..", "..", "..", "v10", "film", "tex", "avatar.png"))
DEPS = [os.path.abspath(__file__), PH.__file__, AVATAR]
GLOVE = (50, 53, 60); CUFF = (194, 85, 28); BAND = (205, 210, 214); INK_ = (12, 12, 14); SEAM = (96, 100, 110)
WHITE = (244, 246, 252); GREY = (170, 176, 190); GREEN = (64, 186, 104); RED = (222, 64, 58); AMBER = (238, 168, 60)
NAME = "น้ำเหนือ"; REL = "ลูกสาว"
_AV = {}


class BlendDraw:
    """ImageDraw for an RGBA canvas that BLENDS partial alpha.  PIL's ImageDraw writes an RGBA fill straight into an RGBA
    image (alpha into the alpha channel, no blend), so after convert('RGB') a 46-alpha slider came out solid and fading
    texts printed at full strength (S123's slider, S126's amber pop, S128's overprint: the v2 review).  Each primitive
    is drawn on its own transparent layer and alpha-composited; the canvas is converted to RGB once, at the end."""
    def __init__(self, im):
        self.im = im

    def __getattr__(self, name):
        def call(*a, **kw):
            lay = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
            r = getattr(ImageDraw.Draw(lay, "RGBA"), name)(*a, **kw)
            self.im.alpha_composite(lay)
            return r
        return call


def avatar():
    if "im" not in _AV: _AV["im"] = Image.open(AVATAR).convert("RGB")
    return _AV["im"]


def wallpaper(sw, sh, dark=0.68, blur=0.05):
    """the avatar drawing, cover-fitted, blurred and darkened (the call screen's background)."""
    av = avatar()
    sc = max(sw / av.size[0], sh / av.size[1])
    a2 = av.resize((max(1, int(av.size[0] * sc)), max(1, int(av.size[1] * sc))), Image.LANCZOS)
    x0 = (a2.size[0] - sw) // 2; y0 = (a2.size[1] - sh) // 2
    im = a2.crop((x0, y0, x0 + sw, y0 + sh)).filter(ImageFilter.GaussianBlur(max(1, sw * blur)))
    im = ImageEnhance.Brightness(im).enhance(1.0 - dark)
    g = np.linspace(0.0, 1.0, sh)[:, None, None]
    a = np.asarray(im).astype(np.float32) * (1.0 - 0.35 * g) + np.array([10, 12, 20], np.float32) * 0.35 * g
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def round_avatar(im, cx, cy, r, ring=0.0, ring_col=WHITE):
    """the avatar in a circle at (cx, cy), radius r, with a ring (pulse 0..1 opens a second fading ring)."""
    av = avatar(); s = max(2, int(2 * r))
    side = min(av.size); x0 = (av.size[0] - side) // 2; y0 = max(0, int((av.size[1] - side) * 0.25))
    a2 = av.crop((x0, y0, x0 + side, y0 + side)).resize((s, s), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
    im.paste(a2, (int(cx - r), int(cy - r)), m)
    d = BlendDraw(im)
    w = max(2, int(r * 0.06))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ring_col + (230,), width=w)
    if ring > 0:
        rr = r * (1.0 + 0.45 * ring)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=ring_col + (int(160 * (1.0 - ring)),), width=w)


def text(d, xy, s, size, col, anchor="mm", alpha=255):
    d.text(xy, s, font=font(max(6, int(size))), fill=col + (int(alpha),), anchor=anchor)


def bars(d, x, y, h, n_on, col=WHITE, dim=(110, 116, 128), alpha=255):
    """a 3-bar signal meter, bottom-left at (x, y), height h, n_on bars lit (float: the last one fades)."""
    bw = h * 0.30; gap = h * 0.16
    for i in range(3):
        bh = h * (0.45 + 0.275 * i); x0 = x + i * (bw + gap)
        on = max(0.0, min(1.0, n_on - i))
        c = tuple(int(dim[j] + (col[j] - dim[j]) * on) for j in range(3))
        d.rounded_rectangle((x0, y - bh, x0 + bw, y), int(bw * 0.3), fill=c + (int(alpha),))


def glyph_phone(d, cx, cy, r, col=WHITE, down=False):
    """a plain handset glyph (two rounded ends and a bar), rotated 135 degrees when down (hang up)."""
    lay = Image.new("RGBA", (int(4 * r), int(4 * r)), (0, 0, 0, 0)); g = ImageDraw.Draw(lay)
    c = 2 * r
    g.rounded_rectangle((c - r * 0.95, c - r * 0.22, c + r * 0.95, c + r * 0.22), int(r * 0.2), fill=col + (255,))
    for sx in (-1, 1):
        g.rounded_rectangle((c + sx * r * 0.95 - r * 0.32, c - r * 0.10, c + sx * r * 0.95 + r * 0.32, c + r * 0.55), int(r * 0.18), fill=col + (255,))
    lay = lay.rotate(135 if down else -35, resample=Image.BICUBIC)
    return lay, (int(cx - 2 * r), int(cy - 2 * r))


def paste_glyph(im, lay_pos):
    lay, pos = lay_pos
    tmp = Image.new("RGBA", im.size, (0, 0, 0, 0)); tmp.paste(lay, pos, lay); im.alpha_composite(tmp)


def mmss(sec):
    sec = max(0, int(sec))
    return "%02d:%02d" % (sec // 60, sec % 60)


# ------------------------------------------------------------------------------------------------ the screens
def incoming(k, k_swipe=(2, 7), call_t0=None):
    """S123: the incoming call (avatar, name, relation, the answer slider); the knob slides right over k_swipe, then the
    in-call screen with the timer from 00:00."""
    sw0, sw1 = k_swipe
    def fn(sw, sh):
        im = wallpaper(sw, sh); d = BlendDraw(im)
        ans = k >= sw1
        if not ans:
            text(d, (sw * 0.5, sh * 0.10), "สายเรียกเข้า", sw * 0.055, GREY)
            pulse = (k % 12) / 12.0
            round_avatar(im, sw * 0.5, sh * 0.30, sw * 0.20, ring=pulse)
            text(d, (sw * 0.5, sh * 0.47), NAME, sw * 0.12, WHITE)
            text(d, (sw * 0.5, sh * 0.535), REL, sw * 0.06, GREY)
            # the slider (low on the screen: under the caption band in the frame)
            y = sh * 0.88; x0, x1 = sw * 0.10, sw * 0.90; r = sh * 0.042
            d.rounded_rectangle((x0, y - r, x1, y + r), int(r), fill=(255, 255, 255, 46))
            f = smooth(ramp(k, sw0, sw1 - 1))
            text(d, (sw * 0.56, y), "เลื่อนเพื่อรับสาย", sw * 0.050, WHITE, alpha=200 * (1 - f))
            kx = x0 + r + (x1 - x0 - 2 * r) * f
            d.ellipse((kx - r * 0.86, y - r * 0.86, kx + r * 0.86, y + r * 0.86), fill=GREEN + (255,))
            paste_glyph(im, glyph_phone(d, kx, y, r * 0.42))
        else:
            sec = (k - sw1) / 24.0
            round_avatar(im, sw * 0.5, sh * 0.22, sw * 0.15)
            text(d, (sw * 0.5, sh * 0.36), NAME, sw * 0.10, WHITE)
            text(d, (sw * 0.5, sh * 0.415), mmss(sec), sw * 0.065, GREY)
            end_button(im, d, sw, sh)
        return im.convert("RGB")
    return fn


def end_button(im, d, sw, sh, alpha=255):
    y = sh * 0.86; r = sw * 0.10
    d.ellipse((sw * 0.5 - r, y - r, sw * 0.5 + r, y + r), fill=RED + (int(alpha),))
    paste_glyph(im, glyph_phone(d, sw * 0.5, y, r * 0.48, down=True))


def in_call(sec, n_bars, weak=0.0, lost=0.0, dim=0.0, refl=None, refl_a=0.0):
    """S126 / S128: the call (timer `sec`), the signal meter (n_bars, float), 'สัญญาณอ่อน' fading in with weak;
    lost 0..1 turns it into 'สายหลุด / ไม่มีสัญญาณ'; dim 0..1 takes the screen to black; refl (RGB image) is the face
    reflected in the black glass at refl_a."""
    def fn(sw, sh):
        im = wallpaper(sw, sh); d = BlendDraw(im)
        round_avatar(im, sw * 0.5, sh * 0.22, sw * 0.15, ring_col=(WHITE if lost < 0.5 else (150, 150, 158)))
        text(d, (sw * 0.5, sh * 0.36), NAME, sw * 0.10, WHITE)
        if lost < 1.0:
            a = 255 * (1.0 - lost)
            text(d, (sw * 0.5, sh * 0.415), mmss(sec), sw * 0.065, GREY, alpha=a)
            bx = sw * 0.27; by = sh * 0.52
            bars(d, bx, by, sw * 0.11, n_bars, alpha=a)
            if weak > 0:
                text(d, (bx + sw * 0.15, by - sw * 0.045), "สัญญาณอ่อน", sw * 0.075, AMBER, anchor="lm", alpha=a * weak)
        if lost > 0:
            text(d, (sw * 0.5, sh * 0.43), "สายหลุด", sw * 0.10, RED, alpha=255 * lost)
            text(d, (sw * 0.5, sh * 0.50), "ไม่มีสัญญาณ", sw * 0.07, GREY, alpha=230 * lost)
        end_button(im, d, sw, sh, alpha=255 * (1.0 - 0.6 * lost))
        out = im.convert("RGB")
        if dim > 0:
            out = ImageEnhance.Brightness(out).enhance(max(0.0, 1.0 - dim))
        if refl is not None and refl_a > 0:
            r = ImageOps.fit(refl, (sw, sh), Image.LANCZOS, centering=(0.5, 0.3))
            r = ImageOps.mirror(r).filter(ImageFilter.GaussianBlur(max(1, sw * 0.012)))
            r = ImageOps.grayscale(r).convert("RGB")
            r = ImageEnhance.Contrast(r).enhance(0.75)
            out = Image.blend(out, ImageEnhance.Brightness(r).enhance(0.55), refl_a)
        return out
    return fn


def silhouette(sw, sh):
    """the stand-in reflection (a head and shoulders against the street glow) when no rendered face frame is at hand."""
    im = Image.new("RGB", (sw, sh), (26, 28, 34)); d = ImageDraw.Draw(im)
    d.ellipse((sw * 0.30, sh * 0.16, sw * 0.70, sh * 0.42), fill=(8, 8, 10))
    d.rounded_rectangle((sw * 0.06, sh * 0.44, sw * 0.94, sh * 1.1), int(sw * 0.2), fill=(8, 8, 10))
    return im.filter(ImageFilter.GaussianBlur(sw * 0.02))


# ------------------------------------------------------------------------------------------------ hands
TH_ANG = 50.0       # the thumb's axis, degrees below horizontal, its base toward the lower right (S120's thumb)


def thumb_lr(d, tip, pw):
    """S120's tapered gloved thumb (scene 04, copied, not imported): rounded tip at `tip`, its base off toward the lower
    right at TH_ANG, inked like the fingers."""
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


def hand_hold(k=0, thumb=None, tremor=(0.0, 0.0)):
    """the black glove holding the phone from the left (as S120): three fingers round the left edge, the orange cuff low
    left; thumb = (fx, fy) screen fractions for the thumb TIP, or None (the thumb rests off the screen).  v2 (review):
    the thumb is S120's, entering from the lower right (v1 drew a pill from the lower left)."""
    def fn(d, pad, pw, ph, img):
        ox, oy = tremor[0] * pw, tremor[1] * pw
        for i in range(3):
            y = pad + ph * (0.52 + 0.09 * i) + oy; x = pad + pw * 0.005 + ox
            d.rounded_rectangle((x - pw * 0.07, y, x + pw * 0.06, y + ph * 0.065), int(pw * 0.03), fill=GLOVE + (255,), outline=INK_ + (255,), width=2)
            d.line([(x - pw * 0.04, y + ph * 0.02), (x + pw * 0.02, y + ph * 0.02)], fill=SEAM + (255,), width=2)
        d.rounded_rectangle((pad - pw * 0.30 + ox, pad + ph * 0.80 + oy, pad + pw * 0.10 + ox, pad + ph * 1.06 + oy), int(pw * 0.05), fill=CUFF + (255,), outline=INK_ + (255,), width=2)
        d.rectangle((pad - pw * 0.30 + ox, pad + ph * 0.86 + oy, pad + pw * 0.10 + ox, pad + ph * 0.89 + oy), fill=BAND + (255,))
        if thumb is not None:
            m = 0.035 * pw; sw, sh = pw - 2 * m, ph - 2 * m
            thumb_lr(d, (pad + m + thumb[0] * sw + ox, pad + m + thumb[1] * sh + oy), pw)
    return fn
