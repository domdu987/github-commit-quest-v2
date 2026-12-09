"""t3_face.py -- Kong's face decal drawn by code with PIL (no bpy).

    path = face_png(expr="determined", mouth=0, blink=0, gaze=(0, 0))

The square PNG covers the head disc seen from the front: u, v in -1..1 = one head radius, u = +1 is the character's
LEFT (screen right from the front), v = +1 the crown. RGB is pre-filled with the head colour, alpha is the ink
coverage (straight alpha), so the head shader mixes head colour -> decal by alpha without fringes.
  expr   determined (the sheet) | neutral | tired | guilty | alarmed | shouting
  mouth  0 = the expression's own closed mouth, 1..4 = lip-sync openings (5 drawings with 0)
  blink  0 open, 1 half, 2 shut
  gaze   (gx, gy) in -1..1: eyes shift 0.06 / 0.05 R per unit, brows follow by 40 %
Layout measured on uploads/character_sheet.webp (Kong, 4x crop, circle fitted to the jaw line): eyes +-0.30 R at
-0.06 R, 0.07 x 0.18 R; brows 0.14..0.60 R, 0.085 R thick, inner end 0.16 R / outer 0.29 R above the centre line; smile
0.49 R wide at -0.53 R; jaw ticks on the rim. (The drawing code works in a 7 % smaller unit, see _Cv.k / _Cv.dv.)
"""
import os, math, hashlib, json
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex", "faces")
SIZE = 1024
SS = 3
INK = (16, 14, 14)
HEAD_SRGB = (252, 247, 240)
MOUTH_IN = (92, 22, 26)
TONGUE = (226, 106, 110)
TEETH = (250, 250, 246)

EXPRS = ["determined", "neutral", "tired", "guilty", "alarmed", "shouting"]
# brow = (inner y, outer y) above the eye line; eyes kind; mouth kind
EXPR = {
    "determined": dict(brow=(0.235, 0.39), eyes="oval", mouth="smile"),
    "neutral": dict(brow=(0.33, 0.35), eyes="oval", mouth="flat", brow_th=0.08),
    "tired": dict(brow=(0.33, 0.25), eyes="lid", mouth="tired", brow_th=0.08, bags=True),
    "guilty": dict(brow=(0.40, 0.25), eyes="small", mouth="frown", gaze=(-0.35, -0.75), brow_th=0.08),
    "alarmed": dict(brow=(0.42, 0.39), eyes="wide", mouth="o", arch=True, brow_th=0.08),
    "shouting": dict(brow=(0.20, 0.42), eyes="oval", mouth="shout"),
}


class _Cv:
    def __init__(self):
        self.n = SIZE * SS
        self.rgb = Image.new("RGB", (self.n, self.n), HEAD_SRGB); self.a = Image.new("L", (self.n, self.n), 0)
        self.d = ImageDraw.Draw(self.rgb); self.m = ImageDraw.Draw(self.a)

    k = 0.93; dv = -0.045             # the features were laid out on a head 7 % smaller: keep their absolute size and place

    def p(self, u, v):
        u = u * self.k; v = v * self.k + self.dv
        return ((u + 1) * 0.5 * self.n, (1 - v) * 0.5 * self.n)

    def s(self, x):
        return x * self.k * 0.5 * self.n

    def poly(self, pts, col):
        q = [self.p(u, v) for u, v in pts]
        self.d.polygon(q, fill=col); self.m.polygon(q, fill=255)

    def line(self, pts, w, col=INK, cap=True):
        q = [self.p(u, v) for u, v in pts]; wp = max(1, int(round(self.s(w))))
        self.d.line(q, fill=col, width=wp, joint="curve"); self.m.line(q, fill=255, width=wp, joint="curve")
        if cap:
            r = wp / 2.0
            for x, y in (q[0], q[-1]):
                self.d.ellipse([x - r, y - r, x + r, y + r], fill=col); self.m.ellipse([x - r, y - r, x + r, y + r], fill=255)

    def ell(self, u, v, rx, ry, col):
        x, y = self.p(u, v); a, b = self.s(rx), self.s(ry)
        self.d.ellipse([x - a, y - b, x + a, y + b], fill=col); self.m.ellipse([x - a, y - b, x + a, y + b], fill=255)

    def out(self):
        im = self.rgb.resize((SIZE, SIZE), Image.LANCZOS); a = self.a.resize((SIZE, SIZE), Image.LANCZOS)
        im.putalpha(a); return im


def _ell_pts(u, v, rx, ry, a0=0.0, a1=360.0, n=48):
    return [(u + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), v + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _brows(C, E, g):
    th = E.get("brow_th", 0.09); yi, yo = E["brow"]
    for s in (-1, 1):
        x0, x1 = 0.15, 0.64
        pts = []
        for i in range(9):
            t = i / 8.0
            y = yi + (yo - yi) * t + (0.06 * math.sin(math.pi * t) if E.get("arch") else 0.0)
            pts.append((s * (x0 + (x1 - x0) * t) + g[0] * 0.4, y - 0.02 + g[1] * 0.4))
        # a bar with square-ish ends like the sheet: polygon offset along the normal
        up = []; dn = []
        for i, (x, y) in enumerate(pts):
            j0 = max(i - 1, 0); j1 = min(i + 1, len(pts) - 1)
            tx, ty = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]; L = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / L, tx / L
            up.append((x + nx * th / 2, y + ny * th / 2)); dn.append((x - nx * th / 2, y - ny * th / 2))
        C.poly(up + dn[::-1], INK)


def _eyes(C, E, g, blink):
    kind = E["eyes"]
    for s in (-1, 1):
        u = s * 0.32 + g[0]; v = -0.02 + g[1]
        if blink == 2:
            C.line(_ell_pts(u, v - 0.03, 0.10, 0.045, 200, 340, 12), 0.045); continue
        if kind == "wide":
            ry = 0.17 if blink == 0 else 0.09
            C.ell(u, v, 0.135, ry, INK); C.ell(u, v, 0.135 - 0.036, ry - 0.036, (255, 255, 255))
            C.ell(u + g[0] * 0.3, v + g[1] * 0.3, 0.05, min(0.05, ry * 0.6), INK); continue
        rx, ry = (0.08, 0.20)
        if kind == "small": rx, ry = 0.075, 0.15
        if kind == "lid" or blink == 1:
            cut = 0.02 if kind == "lid" else 0.0          # the lid line sits here (above = hidden)
            ry2 = ry if kind != "lid" else 0.17
            pts = [(x, min(y, v + cut)) for x, y in _ell_pts(u, v, rx * 1.05, ry2)]
            C.poly(pts, INK)
            C.line([(u - rx * 1.9, v + cut + 0.01), (u + rx * 1.9, v + cut - 0.005 * s)], 0.04)
        else:
            C.ell(u, v, rx, ry, INK)
        if E.get("bags"):
            C.line(_ell_pts(u, v - 0.20, 0.12, 0.05, 200, 340, 10), 0.022)


def _mouth(C, E, level):
    kind = E["mouth"]; v = -0.50; u = 0.0
    if level and level > 0:
        rx, ry = [(0.17, 0.045), (0.165, 0.085), (0.155, 0.125), (0.15, 0.17)][int(level) - 1]
        if kind == "shout": rx *= 1.45; ry *= 1.35
        v2 = v - ry * 0.35
        C.ell(u, v2, rx + 0.03, ry + 0.03, INK); C.ell(u, v2, rx, ry, MOUTH_IN)
        if level >= 2:
            pts = [(x, y) for x, y in _ell_pts(u, v2, rx, ry, 0, 180, 24) if True]
            cut = v2 + ry * 0.45
            C.poly([(x, max(y, cut)) for x, y in pts], TEETH)
        if level >= 3:
            pts = _ell_pts(u, v2, rx, ry, 180, 360, 24); cut = v2 - ry * 0.45
            C.poly([(x, min(y, cut)) for x, y in pts], TONGUE)
        return
    if kind == "smile":
        C.line(_ell_pts(u - 0.03, v + 0.13, 0.27, 0.17, 228, 312, 16), 0.042)
    elif kind == "flat":
        C.line([(u - 0.20, v), (u + 0.20, v)], 0.042)
    elif kind == "tired":
        C.line([(u - 0.13, v - 0.02), (u + 0.13, v - 0.035)], 0.04)
    elif kind == "frown":
        C.line(_ell_pts(u, v - 0.17, 0.20, 0.14, 55, 125, 12), 0.042)
    elif kind == "o":
        C.ell(u, v - 0.02, 0.105, 0.125, INK); C.ell(u, v - 0.02, 0.07, 0.09, MOUTH_IN)
    elif kind == "shout":
        rx, ry = 0.27, 0.23; v2 = v - 0.05
        top = [(u - rx, v2 + ry * 0.55), (u + rx, v2 + ry * 0.55)]
        body = _ell_pts(u, v2 + ry * 0.2, rx, ry * 1.25, 180, 360, 28)
        C.poly([(u - rx - 0.03, v2 + ry * 0.55 + 0.03), (u + rx + 0.03, v2 + ry * 0.55 + 0.03)] + [(x * 1.0 + (0.03 if x > u else -0.03), y - 0.03) for x, y in body[::-1]], INK)
        C.poly(top + body[::-1], MOUTH_IN)
        C.poly([(u - rx * 0.96, v2 + ry * 0.55), (u + rx * 0.96, v2 + ry * 0.55), (u + rx * 0.93, v2 + ry * 0.22), (u - rx * 0.93, v2 + ry * 0.22)], TEETH)
        C.poly([(x, min(y, v2 - ry * 0.55)) for x, y in _ell_pts(u, v2 + ry * 0.2, rx * 0.98, ry * 1.2, 180, 360, 28)], TONGUE)


def _stubble(C):
    for i in range(15):
        a = math.radians(207 + i * (126.0 / 14))
        r0, r1 = 0.862, 0.935            # short on the sphere too (the decal is a planar projection: the rim stretches)
        C.line([(r0 * math.cos(a), r0 * math.sin(a) + 0.0), (r1 * math.cos(a) * 1.0, r1 * math.sin(a))], 0.022, cap=False)


def face_image(expr="determined", mouth=0, blink=0, gaze=(0.0, 0.0), stubble=True):
    E = dict(EXPR[expr]); C = _Cv()
    g0 = E.get("gaze", (0.0, 0.0))
    g = ((gaze[0] + g0[0]) * 0.06, (gaze[1] + g0[1]) * 0.05)
    if stubble:
        C.k = 1.0; C.dv = 0.0; _stubble(C); C.k = _Cv.k; C.dv = _Cv.dv
    _mouth(C, E, mouth); _eyes(C, E, g, blink); _brows(C, E, g)
    return C.out()


def face_png(expr="determined", mouth=0, blink=0, gaze=(0.0, 0.0)):
    gq = (round(gaze[0] * 10) / 10.0, round(gaze[1] * 10) / 10.0)
    key = json.dumps([expr, int(mouth), int(blink), gq, SIZE, 11])
    h = hashlib.md5(key.encode()).hexdigest()[:10]
    os.makedirs(OUT, exist_ok=True)
    fp = os.path.join(OUT, "kong_%s_m%d_b%d_%s.png" % (expr, int(mouth), int(blink), h))
    if not os.path.exists(fp):
        tmp = fp + ".%d.tmp.png" % os.getpid()
        face_image(expr, mouth, blink, gq).save(tmp); os.replace(tmp, fp)
    return fp


if __name__ == "__main__":
    ims = [face_image(e) for e in EXPRS] + [face_image("determined", blink=1), face_image("determined", blink=2)] + [face_image("neutral", mouth=m) for m in range(5)]
    n = len(ims); cols = 7; rows = (n + cols - 1) // cols; s = 256
    sheet = Image.new("RGB", (cols * s, rows * s), (200, 200, 200))
    for i, im in enumerate(ims):
        bg = Image.new("RGB", im.size, HEAD_SRGB); bg.paste(im, (0, 0), im)
        sheet.paste(bg.resize((s - 4, s - 4), Image.LANCZOS), ((i % cols) * s + 2, (i // cols) * s + 2))
    sheet.save(os.path.join(HERE, "out", "_faces_flat.png"))
