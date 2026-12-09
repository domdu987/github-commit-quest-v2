"""phone2d.py -- the drawn phone of scene 04's C1 inserts (S118 James's map, S120 Kong's lock screen): night
background with soft street bokeh and rain, a plain black phone (no brand) held at a slight tilt, the screen content
drawn by the shot, drops on the glass.  Pure PIL / numpy (no bpy)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ep2d


def night_bg(W, H, k, seed=11, warm=(255, 168, 82)):
    im = Image.new("RGB", (W, H), (10, 12, 18))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(seed)
    for i in range(16):
        x = rng.uniform(-0.1, 1.1) * W; y = rng.uniform(0.0, 1.0) * H; r = rng.uniform(0.04, 0.11) * W
        c = warm if rng.uniform() < 0.7 else (220, 60, 50)
        a = int(rng.uniform(30, 80))
        x += 0.01 * W * math.sin(k * 0.05 + i)
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (a,))
    lay = lay.filter(ImageFilter.GaussianBlur(W * 0.02))
    im.paste(lay, (0, 0), lay)
    return im


def rrect_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), int(r), fill=255)
    return m


def drop(im, cx, cy, r, alpha=1.0, smear=0.0):
    """a rain drop sitting on the glass: a darker rim, a brighter lens, a white glint; smear > 0 drags it into a streak."""
    W, H = im.size
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if smear > 0:
        L = r * (1.0 + 7.0 * smear)
        d.rounded_rectangle((cx - L, cy - r * (1 - 0.6 * smear), cx + r * 0.6, cy + r * (1 - 0.6 * smear)), int(r * 0.8),
                            fill=(235, 240, 250, int(70 * alpha * (1 - smear * 0.6))))
    else:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 24, 32, int(90 * alpha)))
        d.ellipse((cx - r * 0.82, cy - r * 0.82, cx + r * 0.82, cy + r * 0.82), fill=(255, 255, 255, int(55 * alpha)))
        d.arc((cx - r * 0.62, cy - r * 0.66, cx + r * 0.40, cy + r * 0.36), 200, 280, fill=(255, 255, 255, int(230 * alpha)), width=max(1, int(r * 0.16)))
        d.ellipse((cx + r * 0.25, cy + r * 0.28, cx + r * 0.45, cy + r * 0.48), fill=(255, 255, 255, int(150 * alpha)))
    im.alpha_composite(lay) if im.mode == "RGBA" else im.paste(lay, (0, 0), lay)


def splash(im, cx, cy, r, f):
    """a drop landing: a ring that opens and fades over f = 0..1."""
    d = ImageDraw.Draw(im, "RGBA"); rr = r * (1.0 + 1.6 * f)
    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, int(200 * (1 - f))), width=max(1, int(r * 0.12)))


def phone(ctx, screen_fn, tilt=-4.0, cx=0.52, cy=0.50, pw=0.80, hand=None, bg=None):
    """compose: background, the phone (body + screen_fn(sw, sh) -> RGB(A) image of the screen), hand drawn by hand(d, ...)
    in phone space before the rotation.  Returns the finished RGB frame at ctx size."""
    im, _ = ctx.canvas()
    W, H = im.size
    base = bg if bg is not None else night_bg(W, H, ctx.k)
    pw_ = int(pw * W); ph_ = int(pw_ * 2.05)
    pad = int(0.25 * pw_)
    ph_img = Image.new("RGBA", (pw_ + 2 * pad, ph_ + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph_img)
    d.rounded_rectangle((pad, pad, pad + pw_, pad + ph_), int(0.10 * pw_), fill=(16, 16, 20, 255), outline=(78, 82, 92, 255), width=max(2, W // 240))
    m = int(0.035 * pw_); sw, sh = pw_ - 2 * m, ph_ - 2 * m
    scr = screen_fn(sw, sh).convert("RGBA")
    ph_img.paste(scr, (pad + m, pad + m), rrect_mask(sw, sh, 0.075 * pw_))
    sheen = Image.new("RGBA", ph_img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sheen)
    sd.polygon([(pad + m, pad + m + sh * 0.05), (pad + m + sw * 0.55, pad + m), (pad + m + sw * 0.20, pad + m), (pad + m, pad + m + sh * 0.02)], fill=(255, 255, 255, 18))
    ph_img.alpha_composite(sheen)
    if hand is not None:
        hand(ImageDraw.Draw(ph_img), pad, pw_, ph_, ph_img)
    rot = ph_img.rotate(tilt, resample=Image.BICUBIC, expand=False)
    x0 = int(cx * W - rot.size[0] / 2); y0 = int(cy * H - rot.size[1] / 2)
    sh_ = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sh_.paste((0, 0, 0, 150), (x0 + int(0.02 * W), y0 + int(0.02 * W)), rot.split()[3])
    sh_ = sh_.filter(ImageFilter.GaussianBlur(W * 0.02))
    base = base.convert("RGBA"); base.alpha_composite(sh_)
    tmp = Image.new("RGBA", base.size, (0, 0, 0, 0)); tmp.paste(rot, (x0, y0), rot); base.alpha_composite(tmp)
    out = base.convert("RGB")
    out = ep2d.rain(out, ctx.k, amount=0.35, seed=5)
    return ctx.done(ep2d.vignette(out, 0.40))
