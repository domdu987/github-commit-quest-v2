"""S153 (C1)  'น้องของเขา'  -- FLASH, drawn from rendered frames: seven frames of S048 again (the junior's eyes snapping
open: S048 f_0028 .. f_0034), tinted red, then eighteen of Kong's near eye from S152's last frame (a slow push in on it)
with the red memory still laid over it at 30 % and fading.  Frames are read from this tier's out tree:
<out>/<tier>_<W>x<H>/sc02/S048 (copied into scene 06's tree) and <out>/<tier>_<W>x<H>/sc06/S152.  A missing S152
frame gives a dark ground and a printed warning: re-draw S153 (--shots S153 --force) once S152 is rendered."""
from ep2d import *
import os
import numpy as np
from PIL import Image, ImageFilter
import epcommon as E

CLASS = "C1"
DEPS = []
N_RED = 7
S048_K0 = 27                                                # f_0028: the lids still shut, f_0031 on: open, red veins
EYE = (0.374, 0.38)                                         # the zoom centre (frame fractions): S152's near eye is at x 0.374 (y 0.437, measured on its last draft frame); y 0.38 keeps his mouth below the caption band
ZOOM0, ZOOM1 = 1.55, 1.80
A0, A1 = 0.30, 0.14                                         # the memory over his eye: 30 %, fading


def _load(p, W, H):
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert("RGB")
    return im.resize((W, H), Image.LANCZOS) if im.size != (W, H) else im


def _red(im, gain=1.0):
    """the frame as a red memory: luminance on a black -> deep red -> pale red ramp."""
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = a @ np.array([0.30, 0.55, 0.15], np.float32)
    lum = np.clip((lum - 0.03) * 1.45 * gain, 0.0, 1.0)
    r = np.clip(0.06 + 1.10 * lum, 0.0, 1.0)
    g = np.clip(0.02 + 0.30 * lum ** 2.2, 0.0, 1.0)
    b = np.clip(0.03 + 0.24 * lum ** 2.2, 0.0, 1.0)
    return np.stack([r, g, b], -1)


def _zoom(im, cx, cy, z):
    W, H = im.size
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2, 0.0), W - w); y0 = min(max(cy * H - h / 2, 0.0), H - h)
    return im.crop((int(round(x0)), int(round(y0)), int(round(x0 + w)), int(round(y0 + h)))).resize((W, H), Image.BICUBIC)


def draw(ctx):
    W, H, k = ctx.W, ctx.H, ctx.k
    s048 = os.path.join(os.path.dirname(ctx._base), "sc02", "S048")
    if k < N_RED:
        im = _load(os.path.join(s048, E.frame_name(S048_K0 + k) + ".png"), W, H)
        if im is None:
            print("S153: missing S048 frame", k, flush=True)
            return Image.new("RGB", (W, H), (30, 0, 2))
        a = _red(im, 1.25 if k == 0 else 1.0)              # the first frame a hair hotter: the flash
        return Image.fromarray((a * 255).round().astype(np.uint8))
    # Kong's eye, the memory still over it
    row = ctx.scene.by_id["S152"]
    p152 = ctx.frame_path("S152", row["f1"] - row["f0"] - 1)
    base = _load(p152, W, H)
    if base is None:
        print("S153: S152's last frame is not rendered yet (%s): dark ground; redraw S153 later" % p152, flush=True)
        base = Image.new("RGB", (W, H), (12, 10, 12))
    j = (k - N_RED) / float(max(ctx.n - N_RED - 1, 1))
    z = ZOOM0 + (ZOOM1 - ZOOM0) * (3 * j * j - 2 * j * j * j)
    bz = np.asarray(_zoom(base, EYE[0], EYE[1], z)).astype(np.float32) / 255.0
    mem = _load(os.path.join(s048, E.frame_name(S048_K0 + N_RED - 1) + ".png"), W, H)
    al = A0 + (A1 - A0) * j
    out = bz
    if mem is not None:
        out = bz * (1.0 - al) + _red(mem) * al
    return Image.fromarray((np.clip(out, 0.0, 1.0) * 255).round().astype(np.uint8))
