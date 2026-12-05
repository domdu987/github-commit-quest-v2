"""hook3d/finish3d.py -- the finish-stage flashes of the puppet film that belong to the PICTURE (v10/film/finish.comp_frame,
copied: the puppet film is not imported): they were a 2D grade over the finished frame there, and are the same grade here.

  g 1045            the lunge: ONE frame, white in the middle going to red at the edges
  g 1052, 1053      the bite: a 2-frame red flash
  g 1054 .. 1087    a red cast that drains away (over the blue night it reads violet: the look of the puppet frame g 1058)

The shot joins' zoom blur, the radio static, the title dim and the status strip of finish.py are NOT applied here.
    apply(png_path, g)   in place; returns True if the frame was changed
"""
import math
import numpy as np
FPS = 24
LUNGE_FLASH = 43.445 + 2.0 / 24; BITE = 43.795; CAST_END = 45.303          # v10/film/cues.py


def fr(t): return int(math.ceil(t * FPS - 1e-6))


def grade(a, g):
    """a = float32 RGB 0..1 (H, W, 3). Returns the graded frame or None when g has no flash."""
    H, W = a.shape[:2]; t = g / float(FPS); gb = fr(BITE)
    if g == fr(LUNGE_FLASH):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H * 0.42) / (H / 2)) ** 2)[..., None]
        col = np.float32([255, 240, 235]) / 255.0 * np.clip(1.15 - 0.55 * r, 0, 1) + np.float32([230, 30, 30]) / 255.0 * np.clip(0.55 * r - 0.15, 0, 1)
        return a * 0.35 + col * 0.65
    if gb <= g < gb + 2: return a * 0.42 + np.float32([226, 40, 30]) / 255.0 * 0.58
    if gb + 2 <= g < fr(CAST_END):
        k = 0.26 * max(0.0, 1 - (t - BITE - 0.08) / 1.4)
        return a * (1 - k) + np.float32([160, 10, 10]) / 255.0 * k
    return None


def apply(png, g):
    from PIL import Image
    a = np.asarray(Image.open(png).convert("RGB"), np.float32) / 255.0
    b = grade(a, g)
    if b is None: return False
    Image.fromarray((np.clip(b, 0, 1) * 255 + 0.5).astype(np.uint8)).save(png); return True
