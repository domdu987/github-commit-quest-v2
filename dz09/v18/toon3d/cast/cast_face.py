"""cast_face.py -- face decals of the hook's cast other than Kong, drawn by code with PIL on Kong's decal layout (t3_face).

    fn = face_fn("crew")                 # -> fn(expr, mouth=0, blink=0, gaze=(0, 0)) -> PNG path (cached in cast/tex/faces)
    FACES["crew"]["exprs"]               # the expressions a character has

The PNG is the same kind as Kong's: RGB pre-filled with the SKIN colour, alpha = the drawn coverage, u = +1 the character's
left, v = +1 the crown, one head radius = 1. Unknown expression names (Kong's, which the motion library's presets carry)
fall back through ALIAS to the character's nearest one, so `t3_motion` works unchanged.
"""
import os, sys, math, json, hashlib
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import t3_face as TF

OUT = os.path.join(HERE, "tex", "faces")
INK = TF.INK
WHITE = (255, 255, 255)
RED = (206, 34, 38)
RED_RING = (240, 150, 150)
DROP = (150, 205, 240)

FACES = {
    # the young rescue worker ("crew" in the hook code): Kong's layout, eyes a little further apart, thinner brows, no stubble
    "crew": dict(skin=TF.HEAD_SRGB, eye_sp=0.37, brow_th=0.066, default="neutral",
                 exprs=dict(
                     neutral=dict(brow=(0.34, 0.35), eyes="oval", mouth="flat"),
                     call=dict(brow=(0.27, 0.40), eyes="squeeze", mouth="shout"),                 # 'พี่ก้อง!' (the puppet's "shouting": eyes squeezed shut, mouth wide)
                     worried=dict(brow=(0.44, 0.30), eyes="small", mouth="frown", drop=True),
                     scared=dict(brow=(0.50, 0.42), eyes="wide", mouth="o", arch=True, drop=True),   # S21-S24 after the bite
                 ),
                 alias=dict(determined="neutral", tired="worried", guilty="worried", alarmed="scared", shouting="call")),
    # the driver: pale green skin, red pupils, heavy lids, fangs
    "driver": dict(skin=(178, 200, 152), eye_sp=0.35, brow_th=0.055, default="slack",
                   exprs=dict(
                       slack=dict(brow=(0.33, 0.30), eyes="z_lid", mouth="slack", bags=True),          # S18, S20 first half: he does not move
                       lift=dict(brow=(0.40, 0.37), eyes="z_round", mouth="slack", bags=True),          # S20: the head comes up, the eyes open red
                       snarl=dict(brow=(0.17, 0.42), eyes="z_round", mouth="fangs", bags=True),         # S21 the lunge
                       bite=dict(brow=(0.15, 0.44), eyes="z_round", mouth="bite", bags=True),           # S21-S24
                   ),
                   alias=dict(determined="slack", neutral="slack", tired="slack", guilty="slack", alarmed="lift", shouting="bite")),
    # background people: Kong's plain features, no stubble
    "extra": dict(skin=TF.HEAD_SRGB, eye_sp=0.33, brow_th=0.05, default="neutral",
                  exprs=dict(neutral=dict(brow=(0.36, 0.37), eyes="small", mouth="flat"),
                             worried=dict(brow=(0.44, 0.31), eyes="small", mouth="frown"),
                             scared=dict(brow=(0.50, 0.42), eyes="wide", mouth="o", arch=True)),
                  alias=dict(determined="neutral", tired="worried", guilty="worried", alarmed="scared", shouting="scared")),
}


class Cv(TF._Cv):
    def __init__(self, skin):
        self.n = TF.SIZE * TF.SS
        self.rgb = Image.new("RGB", (self.n, self.n), tuple(skin)); self.a = Image.new("L", (self.n, self.n), 0)
        self.d = ImageDraw.Draw(self.rgb); self.m = ImageDraw.Draw(self.a)


def _dark(c, k):
    return tuple(int(x * k) for x in c)


def _brows(C, E, g, th):
    yi, yo = E["brow"]
    for s in (-1, 1):
        x0, x1 = 0.15, 0.62; pts = []
        for i in range(9):
            t = i / 8.0
            y = yi + (yo - yi) * t + (0.06 * math.sin(math.pi * t) if E.get("arch") else 0.0)
            pts.append((s * (x0 + (x1 - x0) * t) + g[0] * 0.4, y - 0.02 + g[1] * 0.4))
        up = []; dn = []
        for i, (x, y) in enumerate(pts):
            j0 = max(i - 1, 0); j1 = min(i + 1, len(pts) - 1)
            tx, ty = pts[j1][0] - pts[j0][0], pts[j1][1] - pts[j0][1]; L = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / L, tx / L
            up.append((x + nx * th / 2, y + ny * th / 2)); dn.append((x - nx * th / 2, y - ny * th / 2))
        C.poly(up + dn[::-1], INK)


def _eyes(C, E, g, blink, sp, skin):
    kind = E["eyes"]; P = TF._ell_pts
    for s in (-1, 1):
        u = s * sp + g[0]; v = -0.02 + g[1]
        if E.get("bags"):
            C.line(P(u, v - 0.20, 0.17, 0.06, 205, 335, 10), 0.032, col=_dark(skin, 0.74))
        if blink == 2 or kind == "squeeze" and blink == 0 and False:
            C.line(P(u, v - 0.03, 0.10, 0.045, 200, 340, 12), 0.045); continue
        if kind == "squeeze":                                    # > <  : eyes squeezed shut in a shout
            C.line([(u + s * 0.11, v + 0.09), (u - s * 0.07, v), (u + s * 0.11, v - 0.09)], 0.046); continue
        if kind == "wide":
            ry = 0.17 if blink == 0 else 0.09
            C.ell(u, v, 0.135, ry, INK); C.ell(u, v, 0.135 - 0.036, ry - 0.036, WHITE)
            C.ell(u + g[0] * 0.3, v + g[1] * 0.3, 0.045, min(0.045, ry * 0.6), INK); continue
        if kind in ("z_round", "z_lid"):
            rx, ry = 0.158, (0.150 if blink == 0 else 0.08)
            C.ell(u, v, rx, ry, INK); C.ell(u, v, rx - 0.030, ry - 0.030, WHITE)
            pu, pv = u + g[0] * 0.4, v + g[1] * 0.4 - (0.025 if kind == "z_lid" else 0.0)
            C.ell(pu, pv, 0.074, min(0.074, ry * 0.7), RED_RING); C.ell(pu, pv, 0.044, min(0.044, ry * 0.45), RED)
            if kind == "z_lid":                                  # the heavy upper lid: skin over the top half, a thick lid line
                C.poly([(u - rx - 0.02, v + 0.012), (u + rx + 0.02, v + 0.012 - 0.012 * s), (u + rx + 0.02, v + ry + 0.03), (u - rx - 0.02, v + ry + 0.03)], tuple(skin))
                C.line([(u - rx - 0.015, v + 0.012), (u + rx + 0.015, v + 0.012 - 0.012 * s)], 0.045)
            continue
        rx, ry = (0.08, 0.20) if kind == "oval" else (0.075, 0.15)
        if blink == 1:
            C.poly([(x, min(y, v)) for x, y in P(u, v, rx * 1.05, ry)], INK); C.line([(u - rx * 1.9, v + 0.01), (u + rx * 1.9, v)], 0.04)
        else:
            C.ell(u, v, rx, ry, INK)


def _fang_mouth(C, rx, ry, v, big):
    """open mouth, flat upper lip, round below; a row of teeth with two fangs (and two lower ones when biting)."""
    u = 0.0; P = TF._ell_pts
    top = v + ry * 0.55
    body = P(u, top, rx, ry * 1.55, 180, 360, 28)
    C.poly([(u - rx - 0.035, top + 0.035), (u + rx + 0.035, top + 0.035)] + [(x + (0.035 if x > u else -0.035), y - 0.035) for x, y in body[::-1]], INK)
    C.poly([(u - rx, top), (u + rx, top)] + body[::-1], TF.MOUTH_IN)
    if big:
        C.poly([(x, min(y, top - ry * 1.02)) for x, y in P(u, top, rx * 0.97, ry * 1.5, 180, 360, 28)], TF.TONGUE)
    th = ry * 0.26
    C.poly([(u - rx * 0.97, top), (u + rx * 0.97, top), (u + rx * 0.93, top - th), (u - rx * 0.93, top - th)], TF.TEETH)
    for s in (-1, 1):                                            # upper fangs
        x0 = s * rx * 0.56
        C.poly([(x0 - 0.050, top - th * 0.6), (x0 + 0.050, top - th * 0.6), (x0 + s * 0.006, top - th - ry * (0.62 if big else 0.50))], TF.TEETH)
    if big:
        for s in (-1, 1):
            x0 = s * rx * 0.34; yb = top - ry * 1.36
            C.poly([(x0 - 0.036, yb), (x0 + 0.036, yb), (x0, yb + ry * 0.36)], TF.TEETH)


def _mouth(C, E, level):
    kind = E["mouth"]; v = -0.50
    if kind == "slack":                                          # hangs a little open, off centre
        C.ell(0.03, v - 0.03, 0.105, 0.085 + 0.012 * min(level, 4), INK); C.ell(0.03, v - 0.03, 0.070, 0.052 + 0.012 * min(level, 4), TF.MOUTH_IN); return
    if kind == "fangs":
        _fang_mouth(C, 0.25 + 0.01 * level, 0.15 + 0.012 * level, v, False); return
    if kind == "bite":
        _fang_mouth(C, 0.31, 0.24 + 0.008 * level, v + 0.04, True); return
    TF._mouth(C, E, level)                                       # Kong's kinds: flat, frown, o, shout + lip-sync levels 1..4


def _drop(C):
    """sweat drop at the character's left temple."""
    u, v = 0.68, 0.14; P = TF._ell_pts
    body = P(u, v, 0.062, 0.070, 200, 520, 20)
    out = [(u + 0.02, v + 0.19)] + [(x, y) for x, y in P(u, v, 0.090, 0.098, 160, 380, 20)]
    C.poly(out, INK); C.poly([(u + 0.015, v + 0.13)] + P(u, v, 0.058, 0.066, 150, 390, 20), DROP)


def face_image(char, expr, mouth=0, blink=0, gaze=(0.0, 0.0)):
    F = FACES[char]; E = dict(F["exprs"][expr]); C = Cv(F["skin"])
    g = (gaze[0] * 0.06, gaze[1] * 0.05)
    _mouth(C, E, mouth); _eyes(C, E, g, blink, F["eye_sp"], F["skin"]); _brows(C, E, g, F["brow_th"])
    if E.get("drop"): _drop(C)
    return C.out()


def resolve(char, expr):
    F = FACES[char]
    if expr in F["exprs"]: return expr
    return F["alias"].get(expr, F["default"])


def face_png(char, expr=None, mouth=0, blink=0, gaze=(0.0, 0.0)):
    expr = resolve(char, expr or FACES[char]["default"])
    gq = (round(gaze[0] * 10) / 10.0, round(gaze[1] * 10) / 10.0)
    key = json.dumps([char, expr, int(mouth), int(blink), gq, TF.SIZE, 3, repr(FACES[char]["exprs"][expr]), FACES[char]["skin"]])
    h = hashlib.md5(key.encode()).hexdigest()[:10]
    os.makedirs(OUT, exist_ok=True)
    fp = os.path.join(OUT, "%s_%s_m%d_b%d_%s.png" % (char, expr, int(mouth), int(blink), h))
    if not os.path.exists(fp):
        tmp = fp + ".%d.tmp.png" % os.getpid()
        face_image(char, expr, mouth, blink, gq).save(tmp); os.replace(tmp, fp)
    return fp


def face_fn(char):
    def fn(expr=None, mouth=0, blink=0, gaze=(0.0, 0.0)):
        return face_png(char, expr, mouth, blink, gaze)
    return fn


if __name__ == "__main__":
    tiles = [(c, e) for c in ("crew", "driver", "extra") for e in FACES[c]["exprs"]]
    s = 256; sheet = Image.new("RGB", (len(tiles) * s, s), (200, 200, 200))
    for i, (c, e) in enumerate(tiles):
        im = face_image(c, e); bg = Image.new("RGB", im.size, FACES[c]["skin"]); bg.paste(im, (0, 0), im)
        sheet.paste(bg.resize((s - 4, s - 4), Image.LANCZOS), (i * s + 2, 2))
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True); sheet.save(os.path.join(HERE, "out", "_faces_flat.png")); print(sheet.size)
