"""costume2.py -- richer costumes for the toon-3D cast as an ADDITIVE layer over toon3d.Kong / cast3d.Figure.

    import costume2 as C2
    crew = C3.Figure("crew", "crew");  C2.dress(crew, "crew2")        # the one call: extra parts + new jacket texture + fringe fix
    drv  = C3.Figure("driver", "driver"); C2.dress(drv, "driver2")
    kong = T3.Kong("kong"); C2.dress(kong, "kong_plus")               # optional; an undressed Kong is the approved Kong
    ext  = C2.make("rider1", "rider")                                 # extras: builds the stock extra figure and dresses it
    P = C2.pose(ext, P)                                               # only for kits that hold something up (umbrella): fixes that arm

Nothing in toon3d.py / cast3d.py is changed. A figure that is not dressed is exactly what it was. Every added part is one
skinned mesh `<name>_kit` (+ its ink shell) on the figure's own armature, weighted like the surface it sits on, so every
pose / motion of toon3d + t3_motion keeps working. See README.md.
"""
import os, sys, math, hashlib, inspect
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
for p in (T, os.path.join(T, "cast")):
    if p not in sys.path: sys.path.insert(0, p)
import toon3d as T3, t3_geom as G, cast3d as C3, cast_face as CF, t3_face as TF

TEX = os.path.join(HERE, "tex"); os.makedirs(os.path.join(TEX, "faces"), exist_ok=True)
lin = T3.lin
SH_Z, EL_Z, WR_Z, HAND_Z, HIP_Z, KN_Z = T3.SH_Z, T3.EL_Z, T3.WR_Z, T3.HAND_Z, T3.HIP_Z, T3.KN_Z
Z0, Z1 = 0.862, 1.312
SIDES = (("L", 1), ("R", -1))
WT = T3.w_torso
# ---- palette (sRGB). The rescue unit: orange / charcoal / silver reflective + one accent (signal yellow) + the radio's blue
ORANGE = (236, 128, 32); ORANGE2 = (204, 100, 22); GEAR = (54, 54, 55); DARK = (36, 36, 37); INKC = (20, 18, 20)
REFL = (196, 198, 200); REFL2 = (238, 238, 236); YELLOW = (246, 198, 44); STEEL = (196, 202, 210); CREAM = (246, 240, 228)
RED = (200, 44, 40); WHITE = (244, 244, 240); TAN = (206, 168, 112); PADGREY = (112, 114, 120); MUD = (120, 104, 84)
BLOOD = (156, 26, 32); BLOOD2 = (104, 14, 20); ZSKIN = (196, 205, 178)          # the puppet's #c4cdb2


def w_leg(s): return T3.w_z(KN_Z - 0.07, KN_Z + 0.07, "shin." + s, "thigh." + s)
def w_arm(s): return T3.w_z(EL_Z - 0.05, EL_Z + 0.05, "forearm." + s, "upper_arm." + s)


def w_hang(s, z_top=0.850, span=0.085, k=0.85):
    """an item hanging from the belt in front of / beside a thigh: on the hips at the belt, pushed along by that thigh below."""
    def f(P):
        t = G.smooth01((z_top - P[:, 2]) / span) * k; return {"hips": 1 - t, "thigh." + s: t}
    return f


# ====================================================================================================== build context
class Ctx:
    """geometry of the figure being dressed (Kong or a cast3d.Figure) + the kit's MeshBuilder."""

    def __init__(s, fig):
        s.fig = fig; s.kong = not hasattr(fig, "spec"); s.F = T3.mat_flat(); s.tags = []
        if s.kong:
            s.wt = s.dt = s.lk = 1.0; s.shx = T3.SH_X; s.hpx = T3.HIP_X; s.ar = 0.0215 if fig.sleeves == "skin" else 0.031
            s.R = T3.HEAD_R; s.boot = 0.292; s.skin = TF.HEAD_SRGB; s.top = ORANGE; s.hair_col = (30, 29, 30)
        else:
            S = fig.spec; s.wt = S["wt"]; s.dt = S["dt"]; s.lk = S["leg"]; s.shx = S["sh_x"]; s.hpx = S["hip_x"]
            s.ar = S["arm_r"] if S["sleeve"] == "long" else 0.0215; s.R = fig.R; s.skin = tuple(S["skin"]); s.top = tuple(S["top_col"])
            s.boot = S["boot_top"] + 0.007 if S["feet"] == "boot" else 0.095; s.hair_col = tuple(S["hair_col"])
        s.B = G.MeshBuilder(fig.name + "_kit")

    def ab(s, z):
        a, b = T3._torso_ab(z); return a * s.wt, b * s.dt

    def ty(s, x, z, front=True):
        a, b = s.ab(z); t = max(0.0, 1.0 - abs(x / a) ** T3.TORSO_P) ** (1.0 / T3.TORSO_P)
        return (-b if front else b) * t

    def leg(s, z):
        return (float(np.interp(z, [0.19, KN_Z, HIP_Z], [0.060, 0.064, 0.071])) * s.lk, float(np.interp(z, [0.19, KN_Z, HIP_Z], [0.064, 0.068, 0.078])) * s.lk)

    def belt_y(s, x, front=True):
        a, b = 0.158 * s.wt + 0.010, 0.107 * s.dt + 0.010
        t = max(0.0, 1.0 - abs(x / a) ** T3.TORSO_P) ** (1.0 / T3.TORSO_P); return (-b if front else b) * t

    def add(s, tag, part, col, w, ow=1.0, mat=None):
        v0 = s.B.nv; s.B.add(part, mat or s.F, lin(col), w, ow=ow); s.tags.append((tag, v0, s.B.nv))

    def finish(s):
        if s.B.nv == 0: return None
        ob = s.fig._skin(s.B.build(s.fig.coll)); s.fig.kit = ob; s.fig.kit_tags = list(s.tags); return ob


# ============================================================================================================ helpers
def box(c, tag, cen, rad, col, w, p=4.0, q=4.0, ow=1.0, n=16, k=8, mat=None):
    c.add(tag, G.sellipsoid(cen, rad, n=n, k=k, p=p, q=q), col, w, ow, mat)


def ring(c, tag, c0, c1, rx, ry, col, w, ow=0.6, p=2.2):
    c.add(tag, G.sweep([c0, c1], rx, ry, up=G.Y3, n=20, p=p, m=2, round0=False, round1=False), col, w, ow)


def tube(c, tag, path, r, col, w, ow=0.6, up=G.Y3, n=8):
    c.add(tag, G.sweep(path, r, r, up=up, n=n, m=2), col, w, ow)


def slab(c, x0, x1, z0, z1, front=True, thick=0.008, sink=0.005, nx=9, nz=4, rnd=0.0, shear=0.0):
    """a plate lying on the torso surface (front or back), UV 0..1 across it (text reads the right way on both sides)."""
    sg = -1.0 if front else 1.0; rings = []; xs = np.linspace(x0, x1, nx); xm = (x0 + x1) / 2
    for i, x in enumerate(xs):
        ins = rnd if i in (0, nx - 1) else 0.0; zs = np.linspace(z0 + ins, z1 - ins, nz)
        inner = [(x, c.ty(x, z, front) - sg * sink, z + (x - xm) * shear) for z in zs]
        outer = [(x, c.ty(x, z, front) + sg * thick, z + (x - xm) * shear) for z in zs[::-1]]
        rings.append(inner + outer)
    V, F, _ = G.loft(np.array(rings))
    u = (V[:, 0] - x0) / (x1 - x0); u = u if front else 1.0 - u
    v = np.clip((V[:, 2] - (V[:, 0] - xm) * shear - z0) / (z1 - z0), 0, 1)
    UV = [tuple((float(np.clip(u[i], 0, 1)), float(v[i])) for i in f) for f in F]
    return V, F, UV


def tstrap(c, tag, xz, col, front=True, w=0.020, th=0.007, lift=0.005, ow=1.0, weights=WT):
    """a webbing strap lying on the torso along (x, z) points."""
    sg = -1.0 if front else 1.0
    pts = [(x, c.ty(x, z, front) + sg * lift, z) for x, z in xz]
    c.add(tag, G.sweep(G.catmull(pts, 4), w, th, up=(0, sg, 0), n=12, p=3.5, m=2), col, weights, ow)


def over_shoulder(c, tag, x, col, z_front=0.99, z_back=1.02, w=0.021, th=0.008):
    """Kong's pack-strap path: up the chest, over the shoulder, down the back."""
    pts = [(x, c.ty(x, z) - 0.006, z) for z in np.linspace(z_front, 1.26, 5)]
    zt = 1.287; pts += [(x, -0.045 * c.dt, zt - 0.004), (x, 0.0, zt + 0.006), (x, 0.05 * c.dt, zt - 0.006)]
    pts += [(x, c.ty(x, z, False) + 0.006, z) for z in np.linspace(1.25, z_back, 4)]
    c.add(tag, G.sweep(G.catmull(pts, 5), w, th, up=(0, -1, 0.2), n=12, p=3.5, m=2), col, WT)


def torso_band(c, tag, z, hh, th, col, ow=0.8, weights=WT, grow=0.0):
    """a band right round the torso at height z (like the belt)."""
    a, b = c.ab(z); a += grow; b += grow; br = []; rg = G.sring((0, 0, z), b, a, G.Y3, -G.X3, 44, T3.TORSO_P)
    for j in range(44):
        p = rg[j]; o = G.nrm(np.array([p[0] / a ** 2, p[1] / b ** 2, 0])) * th
        br.append([p - o + (0, 0, hh), p + o + (0, 0, hh), p + o + (0, 0, -hh), p - o + (0, 0, -hh)])
    c.add(tag, G.loft(np.array(br), wrap=True), col, weights, ow)


def limb_arc(c, tag, cx, z, rx, ry, a0, a1, col, w, dz=0.0, hw=0.0035, n=9, cy=0.0):
    """a drawn line round part of a limb (fold, scratch): angle 0 = +X, 90 = back, 270 = front."""
    pts = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        pts.append((cx + (rx + 0.0006) * math.cos(a), cy + (ry + 0.0006) * math.sin(a), z + dz * (i / (n - 1) - 0.5)))
    c.add(tag, G.sweep(pts, 0.0022, hw, up=G.Z3 if abs(dz) < 0.03 else G.X3, n=6, m=1), col, w, 0.0)


def leg_line(c, tag, s, sx, z0, z1, ang, col, hw=0.0032):
    """a drawn line down a trouser leg (crease, seam) at angle `ang` round the leg."""
    a = math.radians(ang); pts = []
    for z in np.linspace(z0, z1, 9):
        rx, ry = c.leg(z); pts.append((sx * c.hpx + (rx + 0.0006) * math.cos(a), (ry + 0.0006) * math.sin(a), z))
    c.add(tag, G.sweep(pts, hw, 0.0022, up=(math.cos(a), math.sin(a), 0), n=6, m=1), col, w_leg(s), 0.0)


def loop(c, tag, pts, r, col, w, up=G.Y3, ow=0.6, n=8):
    """closed tube through points (carabiner, handle)."""
    lp = G.catmull(list(pts) + [pts[0]], 5)[:-1]
    T_, N_, B_ = G.frames_along(np.vstack([lp, lp[:1]]), up)
    c.add(tag, G.loft(np.array([G.sring(lp[i], r, r, B_[i], N_[i], n) for i in range(len(lp))]), wrap=True), col, w, ow)


def coil(c, tag, pts, col, w, rc=0.009, rt=0.0032, turns=9):
    """a coiled (radio) cable along a path."""
    P = G.catmull(pts, 6); n = len(P); m = turns * 8; idx = np.linspace(0, n - 1, m)
    Pi = np.stack([np.interp(idx, np.arange(n), P[:, k]) for k in range(3)], 1)
    T_, N_, B_ = G.frames_along(Pi, (0, -1, 0)); ang = np.linspace(0, turns * 2 * math.pi, m)
    Q = Pi + (N_ * np.cos(ang)[:, None] + B_ * np.sin(ang)[:, None]) * rc
    c.add(tag, G.sweep(Q, rt, rt, up=(0, -1, 0), n=6, m=1), col, w, 0.5)


def _save(im, path):
    tmp = path + ".%d.tmp.png" % os.getpid(); im.save(tmp); os.replace(tmp, path)


def plate_png(name, text, w_m, h_m, bg=(34, 34, 36), fg=(250, 250, 248), stripe=None, draw=None):
    """a small label / plate texture (never rewritten once it exists)."""
    key = hashlib.md5(repr((name, text, w_m, h_m, bg, fg, stripe, inspect.getsource(draw) if draw else 0, 4)).encode()).hexdigest()[:8]
    path = os.path.join(TEX, "plate_%s_%s.png" % (name, key))
    if os.path.exists(path): return path
    W = 512; H = max(16, int(round(W * h_m / w_m))); im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    if draw: draw(d, W, H)
    y1 = H
    if stripe:
        y1 = int(H * 0.72); d.rectangle([0, y1, W, H], fill=REFL); d.rectangle([0, y1 + int((H - y1) * 0.5), W, H], fill=REFL2)
    if text:
        b = max(3, int(H * 0.035)); d.rectangle([b, b, W - b, y1 - b], outline=fg, width=b)
        fs = int((y1) * 0.95)
        while True:
            font = ImageFont.truetype(T3.FONT, fs); bb = d.textbbox((0, 0), text, font=font)
            if (bb[2] - bb[0] <= W * 0.86 and bb[3] - bb[1] <= y1 * 0.70) or fs < 10: break
            fs -= 2
        d.text((W / 2 - (bb[0] + bb[2]) / 2, y1 / 2 - (bb[1] + bb[3]) / 2), text, font=font, fill=fg)
    _save(im, path); return path


def top_tex(c, key, draw):
    """swap the figure's top-garment texture (cast3d layout: u = arc length round the chest, 0.5 = front centre, + = his left;
    v = Z0..Z1; alpha = distance field of the drawn lines). draw(d, dl, X, Y, W, H, perim)."""
    ring_ = G.sring((0, 0, 0), 0.108 * c.dt, 0.159 * c.wt, G.Y3, -G.X3, 720, T3.TORSO_P)
    perim = float(np.linalg.norm(np.roll(ring_, -1, 0) - ring_, axis=1).sum()); rng = 0.02
    h = hashlib.md5((inspect.getsource(draw) + repr((round(perim, 5), c.skin, c.top))).encode()).hexdigest()[:8]
    path = os.path.join(TEX, "top_%s_%s.png" % (key, h))
    if not os.path.exists(path):
        W = 2048; H = int(round((Z1 - Z0) / perim * W)); im = Image.new("RGB", (W, H), c.top); d = ImageDraw.Draw(im)
        ln = Image.new("L", (W, H), 0); dl = ImageDraw.Draw(ln)
        draw(d, dl, lambda x: (0.5 + x / perim) * W, lambda z: (Z1 - z) / (Z1 - Z0) * H, W, H, perim)
        im.putalpha(Image.fromarray(T3._sdf_alpha(np.asarray(ln), perim / W, rng))); _save(im, path)
    img = bpy.data.images.load(path, check_existing=True); img.alpha_mode = "CHANNEL_PACKED"
    if not img.packed_file: img.pack()
    for nd in c.fig.mat_top.node_tree.nodes:
        if nd.type == "TEX_IMAGE": nd.image = img
    return path


# ---- edits of the figure's own meshes (colours, a few rest positions): only on the figure that is being dressed
def _ranges(fig, tag, ob):
    return [(v0, v1) for t, obn, v0, v1, f0, f1 in fig.parts if t == tag and obn == ob.name]


def _cols(ob):
    a = ob.data.color_attributes["col"]; C = np.zeros(len(ob.data.vertices) * 4); a.data.foreach_get("color", C); return C.reshape(-1, 4)


def _set_cols(ob, C):
    ob.data.color_attributes["col"].data.foreach_set("color", C.reshape(-1)); ob.data.update()


def _co(ob):
    V = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", V); return V.reshape(-1, 3)


def _set_co(ob, V):
    ob.data.vertices.foreach_set("co", V.reshape(-1)); ob.data.update()


def recolor(fig, old, new, tags=None, sel=None, ob=None):
    """vertices of colour `old` (sRGB) -> `new`, optionally only in parts `tags` and where sel(rest positions) is true."""
    ob = ob or fig.body; C = _cols(ob); V = _co(ob); m = np.ones(len(C), bool)
    if old is not None: m &= np.abs(C[:, :3] - np.array(lin(old))).max(1) < 2e-3
    if tags is not None:
        t = np.zeros(len(C), bool)
        for tg in tags:
            for v0, v1 in _ranges(fig, tg, ob): t[v0:v1] = True
        m &= t
    if sel is not None: m &= sel(V)
    C[m, :3] = lin(new); _set_cols(ob, C); return int(m.sum())


def fix_shoulders(fig, c):
    """the long-sleeved figures' shoulder cap is a 12 mm proud tube that reads as a puffed, lumpy shoulder: pull it in to a
    snug cap 4 mm round the arm."""
    V = _co(fig.body); S = fig.spec
    if S["sleeve"] != "long": return
    k = (c.ar + 0.004) / (c.ar + 0.012)
    for s, sx in SIDES:
        for v0, v1 in _ranges(fig, "sleeve." + s, fig.body)[:1]:
            z = V[v0:v1, 2]; cx = sx * (c.shx - 0.008 + (SH_Z - z) * 0.07); ax = sx * c.shx
            V[v0:v1, 0] = ax + (V[v0:v1, 0] - cx) * k; V[v0:v1, 1] *= k
            top = z > SH_Z; V[v0:v1, 2] = np.where(top, SH_Z + (z - SH_Z) * 0.8, z)
    _set_co(fig.body, V)


def swap_hair(fig, build):
    """replace the figure's hair object (and its ink shell) by what build(B, add) puts into a new MeshBuilder."""
    old = fig.hair; hull = bpy.data.objects.get(old.name + "_ink"); nm = old.name
    for o in (hull, old):
        if o is None: continue
        if o in fig.objects: fig.objects.remove(o)
        if o in fig.hulls: fig.hulls.remove(o)
        bpy.data.objects.remove(o)
    fig.parts = [p for p in fig.parts if p[0] != "hair"]
    if build is None: fig._hair(); return
    B = G.MeshBuilder(nm); F = T3.mat_flat()
    build(B, lambda part, col, w=None, ow=1.0: B.add(part, F, lin(col), w or {"head": 1}, ow=ow))
    fig.hair = fig._skin(B.build(fig.coll)); fig.hair.visible_shadow = False


def shell(c, Rc, polar, off=(0.0, 0.03, 0.09), k=12, n=44, inner=0.86):
    """a cap of the head sphere (helmet, hood, cap, short hair): polar(phi) = how far down it reaches (deg from the crown) at
    phi deg round from the front."""
    hc = np.array(T3.HEAD_C); R = c.R; cc = hc + np.array(off) * R; rings = []
    for i in range(k + 1):
        f = i / k; rg = []
        for j in range(n):
            az = 2 * math.pi * j / n; phi = abs(((math.degrees(az) + 90.0 + 180.0) % 360.0) - 180.0)
            th = max(0.02, f) * math.radians(polar(phi))
            rg.append(cc + Rc * R * np.array([math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th)]))
        rings.append(rg)
    last = np.array(rings[-1]); rings.append((hc + (last - hc) * inner).tolist())
    part = G.loft(np.array(rings)); ow = np.concatenate([np.repeat([1.0] * (k + 1) + [-0.3], n), [1.0, -0.3]])
    return part, ow


def tab(xs, ys):
    return lambda phi: float(np.interp(phi, xs, ys))


SHORT_HAIR = tab([0, 30, 55, 72, 86, 110, 140, 180], [52, 56, 66, 80, 98, 108, 120, 128])


# ------------------------------------------------------------------------------------------------------- face decals
def face_fn2(tag, char, skin=None, eye_skin=None, pre=None, post=None):
    """a cast_face decal set with extra drawing under (pre) / over (post) the features; cached in costume2/tex/faces."""
    F = CF.FACES[char]; skin = tuple(skin or F["skin"])
    src = (inspect.getsource(pre) if pre else "") + (inspect.getsource(post) if post else "")
    def fn(expr=None, mouth=0, blink=0, gaze=(0.0, 0.0)):
        ex = CF.resolve(char, expr or F["default"]); gq = (round(gaze[0] * 10) / 10.0, round(gaze[1] * 10) / 10.0)
        h = hashlib.md5(repr((tag, char, ex, int(mouth), int(blink), gq, skin, eye_skin, src, repr(F["exprs"][ex]), 2)).encode()).hexdigest()[:10]
        fp = os.path.join(TEX, "faces", "%s_%s_m%d_b%d_%s.png" % (tag, ex, int(mouth), int(blink), h))
        if not os.path.exists(fp):
            E = dict(F["exprs"][ex]); C = CF.Cv(skin); g = (gq[0] * 0.06, gq[1] * 0.05)
            if pre: pre(C, E, g)
            CF._mouth(C, E, mouth); CF._eyes(C, E, g, blink, F["eye_sp"], eye_skin or skin); CF._brows(C, E, g, F["brow_th"])
            if E.get("drop"): CF._drop(C)
            if post: post(C, E, g)
            _save(C.out(), fp)
        return fp
    return fn


def set_skin(fig, c, new, face_fn=None):
    old = c.skin
    recolor(fig, old, new)
    for nd in fig.mat_head.node_tree.nodes:
        if nd.type == "RGB" and nd.name != "key": nd.outputs[0].default_value = tuple(lin(new)) + (1.0,)
    c.skin = tuple(new)
    if face_fn: fig.face_fn = face_fn; fig.set_face(fig.default_expr)


# ====================================================================================================== rescue pieces
def kneepads(c, cap=PADGREY):
    for s, sx in SIDES:
        x = sx * c.hpx; rx, ry = c.leg(KN_Z); w = w_leg(s)
        box(c, "kneepad", (x, -(ry - 0.006), KN_Z + 0.004), (rx * 0.94, 0.024, 0.066), DARK, w, 3.2, 3.0, n=18, k=10)
        box(c, "kneepad", (x, -(ry + 0.014), KN_Z + 0.008), (rx * 0.62, 0.012, 0.040), cap, w, 3.0, 3.0, ow=0.6, n=14)
        for dz in (0.050, -0.044):
            r2 = c.leg(KN_Z + dz); ring(c, "kneepad", (x, 0, KN_Z + dz + 0.010), (x, 0, KN_Z + dz - 0.010), r2[0] + 0.0035, r2[1] + 0.0035, DARK, w, 0.5)


def shin_bands(c, z0, z1):
    """reflective band on each trouser cuff, the vest band's two tones."""
    zm = z0 + (z1 - z0) * 0.42
    for s, sx in SIDES:
        x = sx * c.hpx; rx, ry = c.leg(z1); w = {"shin." + s: 1}
        ring(c, "shin_band", (x, 0, z1), (x, 0, zm), rx + 0.0035, ry + 0.0035, REFL, w)
        ring(c, "shin_band", (x, 0, zm), (x, 0, z0), rx + 0.0035, ry + 0.0035, REFL2, w)


def torch(c, x, z):
    """angle-head torch clipped to a shoulder strap."""
    y0 = c.ty(x, z) - 0.024; w = {"chest": 1}
    box(c, "torch", (x, y0, z), (0.016, 0.015, 0.042), YELLOW, w, 4.0, 4.0)
    box(c, "torch", (x, y0 - 0.010, z + 0.044), (0.020, 0.025, 0.019), DARK, w, 3.5, 3.5)
    box(c, "torch", (x, y0 - 0.036, z + 0.044), (0.013, 0.004, 0.013), CREAM, w, 2.5, 3.0, ow=0.3, n=12, k=6)


def carabiner(c, x, col=STEEL):
    y = c.belt_y(x) - 0.022; w = w_hang("L" if x > 0 else "R")
    pts = [(x - 0.017, y, 0.846), (x, y, 0.854), (x + 0.017, y, 0.846), (x + 0.021, y, 0.808), (x + 0.012, y, 0.776), (x - 0.012, y, 0.776), (x - 0.021, y, 0.808)]
    loop(c, "carabiner", pts, 0.0058, col, w)


def rescue_plate(c, name, x0, x1, z0, z1, front, stripe, thick):
    p = plate_png(name, "RESCUE", x1 - x0, z1 - z0, stripe=stripe)
    c.add("plate_" + name, slab(c, x0, x1, z0, z1, front, thick=thick, sink=0.004, rnd=0.006), (255, 255, 255), WT, 0.8,
          T3.mat_tex(c.fig.name + "_" + name, p))


# ================================================================================================= YOUNG RESCUE WORKER
CREST2 = list(C3.CREST)
# the fringe hid the brows: the lock between the eyes now ends ABOVE the brows' inner ends, the two front locks stop at the hairline
CREST2[1] = ("fr1", (-0.060, -0.600, 0.850), (0.020, -0.960, 0.400), 0.34, 0.24, 0.05)
CREST2[2] = ("fr1", (-0.360, -0.540, 0.800), (-0.560, -0.790, 0.540), 0.44, 0.24, 0.04)
CREST2[3] = ("fr2", (0.300, -0.540, 0.820), (0.540, -0.790, 0.550), 0.46, 0.24, 0.04)


def draw_crew(d, dl, X, Y, W, H, perim):
    d.rectangle([0, 0, W, H], fill=ORANGE)
    d.rectangle([0, Y(Z1), W, Y(1.226)], fill=ORANGE2); dl.line([(0, Y(1.226)), (W, Y(1.226))], fill=255, width=1)          # shoulder yoke, darker
    for u in (0.25, 0.75):                                                                                              # side panels
        d.rectangle([(u - 0.045) * W, Y(1.226), (u + 0.045) * W, H], fill=ORANGE2)
        for du in (-0.045, 0.045): dl.line([((u + du) * W, Y(1.226)), ((u + du) * W, H)], fill=255, width=1)
    b0, b1 = 0.932, 0.978                                                                                               # the unit's reflective band (Kong's)
    d.rectangle([0, Y(b1), W, Y(b0)], fill=REFL); d.rectangle([0, Y(b0 + (b1 - b0) * 0.42), W, Y(b0)], fill=REFL2)
    for z in (b0, b1): dl.line([(0, Y(z)), (W, Y(z))], fill=255, width=1)
    dl.line([(X(0), Y(Z1)), (X(0), H)], fill=255, width=1)                                                               # zip
    dl.line([(0, Y(Z0)), (0, Y(1.226))], fill=255, width=1); dl.line([(W - 1, Y(Z0)), (W - 1, Y(1.226))], fill=255, width=1)   # back seam


def kit_crew(fig):
    c = Ctx(fig)
    old = C3.CREST; C3.CREST = CREST2                                # the crest is rebuilt with shorter front locks (same 20 spike bones)
    try: swap_hair(fig, None)
    finally: C3.CREST = old
    top_tex(c, "crew2", draw_crew)
    xs = 0.100 * c.wt; hw = {"hips": 1}
    # --- the unit's black harness: two shoulder straps, waist strap, RESCUE chest plate (Kong's size and place), back plate
    for sx in (1, -1): over_shoulder(c, "harness", sx * xs, DARK, z_front=1.008, z_back=1.008)
    torso_band(c, "harness", 1.008, 0.015, 0.008, DARK)
    rescue_plate(c, "chest", -0.092, 0.092, 1.040, 1.128, True, None, 0.019)
    rescue_plate(c, "back", -0.100, 0.100, 1.050, 1.200, False, True, 0.019)
    # name tape (no text: two bars) on his right chest, torch on the right strap, coiled cable from the radio to the belt
    def bars(d, W, H):
        d.rectangle([W * 0.10, H * 0.30, W * 0.62, H * 0.70], fill=(60, 60, 64)); d.rectangle([W * 0.70, H * 0.30, W * 0.90, H * 0.70], fill=ORANGE)
    tp = plate_png("nametape", "", 0.056, 0.022, bg=(244, 244, 240), draw=bars)
    c.add("nametape", slab(c, -0.066, -0.010, 1.150, 1.172, True, thick=0.004, nx=5, nz=2), (255, 255, 255), WT, 0.6, T3.mat_tex(fig.name + "_tape", tp))
    torch(c, -xs, 1.185)
    rx0 = 0.132 * c.wt + 0.013
    coil(c, "cable", [(rx0, c.ty(rx0, 1.135) - 0.014, 1.140), (rx0 + 0.006, c.ty(rx0, 1.06) - 0.016, 1.06), (rx0 + 0.004, c.ty(rx0, 0.95) - 0.016, 0.95),
                      (rx0 - 0.004, c.belt_y(rx0) - 0.010, 0.872)], DARK, WT)
    # --- arms: reflective bands above the gloves, rookie's yellow band on the left upper arm, watch, elbow folds
    for s, sx in SIDES:
        x = sx * c.shx; r = c.ar + 0.0035; wf = {"forearm." + s: 1}
        ring(c, "arm_band", (x, 0, WR_Z + 0.150), (x, 0, WR_Z + 0.133), r, r, REFL, wf); ring(c, "arm_band", (x, 0, WR_Z + 0.133), (x, 0, WR_Z + 0.108), r, r, REFL2, wf)
        for dz, a in ((0.014, 55), (-0.012, 40)):
            limb_arc(c, "fold", x, EL_Z + dz, c.ar, c.ar, 270 - a, 270 + a, (150, 74, 22), w_arm(s))
    x = c.shx; r = c.ar + 0.004
    ring(c, "rookie_band", (x, 0, SH_Z - 0.118), (x, 0, SH_Z - 0.160), r, r, YELLOW, {"upper_arm.L": 1})
    ring(c, "watch", (x, 0, WR_Z + 0.092), (x, 0, WR_Z + 0.074), r, r, DARK, {"forearm.L": 1}, 0.4)
    box(c, "watch", (x + r + 0.003, 0, WR_Z + 0.083), (0.006, 0.017, 0.017), (170, 226, 236), {"forearm.L": 1}, 3.0, 3.0, ow=0.4, n=12, k=6)
    # --- legs: kneepads, reflective cuffs, drop pouch on the left thigh, flap on the right pouch, seams
    kneepads(c); shin_bands(c, c.boot + 0.022, c.boot + 0.066)
    for s, sx in SIDES:
        x = sx * c.hpx; lk = c.lk
        if s == "L":
            box(c, "thigh_pouch", (x + 0.058 * lk, 0.004, 0.632), (0.023, 0.048, 0.060), GEAR, {"thigh.L": 1}, 3.5, 3.5, n=18, k=10)
        box(c, "thigh_pouch", (x + sx * 0.061 * lk, 0.004, 0.682), (0.025, 0.052, 0.020), (78, 78, 82), {"thigh." + s: 1}, 3.5, 3.0, ow=0.7)
        box(c, "thigh_pouch", (x + sx * (0.061 * lk + 0.024), -0.004, 0.672), (0.004, 0.011, 0.011), YELLOW if s == "L" else STEEL, {"thigh." + s: 1}, 3.0, 3.0, ow=0.3, n=10, k=6)
        r2 = c.leg(0.725); ring(c, "thigh_pouch", (x, 0, 0.737), (x, 0, 0.715), r2[0] + 0.003, r2[1] + 0.003, DARK, {"thigh." + s: 1}, 0.5)
        leg_line(c, "seam", s, sx, 0.42, 0.33, 90 - sx * 90 + sx * 20, INKC)
    # --- belt: carabiner, medic pouch (red, white cross), spare work gloves on a clip, the rookie's helmet on the back
    carabiner(c, 0.052)
    wR = w_hang("R"); wL = w_hang("L")
    xm = -0.088; ym = c.belt_y(xm) - 0.024                          # belt items sit high and proud: the thigh swings up under them
    box(c, "medic", (xm, ym, 0.822), (0.036, 0.022, 0.040), RED, wR, 3.6, 3.6, n=18, k=10)
    box(c, "medic", (xm, ym - 0.0225, 0.822), (0.019, 0.003, 0.0065), WHITE, wR, 5, 4, ow=0.0, n=10, k=6)
    box(c, "medic", (xm, ym - 0.0225, 0.822), (0.0065, 0.0032, 0.019), WHITE, wR, 5, 4, ow=0.0, n=10, k=6)
    xg = 0.104; yg = c.belt_y(xg) - 0.022
    box(c, "gloves", (xg + 0.012, yg + 0.006, 0.800), (0.022, 0.012, 0.040), (186, 148, 96), wL, 3.0, 2.6)
    box(c, "gloves", (xg - 0.006, yg, 0.804), (0.022, 0.012, 0.042), TAN, wL, 3.0, 2.6)
    box(c, "gloves", (xg, yg - 0.002, 0.844), (0.014, 0.010, 0.012), STEEL, wL, 4.0, 4.0, ow=0.5, n=12, k=6)
    helmet_on_belt(c, 0.055)
    return c


def helmet_on_belt(c, x):
    """the rookie's rescue helmet (white, orange crest stripe, headlamp) hanging from the back of his belt: he has not earned
    wearing it into the zone yet, and his hair stays visible."""
    hw = {"hips": 1}; y = c.belt_y(x, False) + 0.066; z = 0.806
    box(c, "helmet", (x, y, z), (0.100, 0.066, 0.092), WHITE, hw, 2.3, 2.3, n=24, k=12)
    box(c, "helmet", (x, y - 0.030, z), (0.110, 0.014, 0.100), DARK, hw, 2.2, 3.0, ow=0.7, n=24, k=8)                 # rim / lamp strap
    box(c, "helmet", (x, y + 0.004, z), (0.020, 0.067, 0.095), ORANGE, hw, 3.0, 2.3, ow=0.5, n=14, k=10)              # crest stripe
    box(c, "helmet", (x, y + 0.018, z + 0.088), (0.024, 0.022, 0.017), DARK, hw, 3.5, 3.5, ow=0.8)                      # headlamp
    box(c, "helmet", (x, y + 0.042, z + 0.089), (0.015, 0.004, 0.011), CREAM, hw, 2.5, 3.0, ow=0.3, n=12, k=6)
    tube(c, "helmet", [(x - 0.03, c.belt_y(x, False) + 0.006, 0.850), (x - 0.03, y - 0.030, 0.872), (x - 0.01, y - 0.02, 0.895)], 0.005, DARK, hw)


# ======================================================================================================= ZOMBIE DRIVER
def draw_driver(d, dl, X, Y, W, H, perim):
    M = W / perim; shirt = (238, 241, 243)
    d.rectangle([0, 0, W, H], fill=shirt)
    pts = [(0, H)] + [(u, Y(0.935 + 0.012 * math.sin(u / W * 2 * math.pi * 7) + 0.010 * math.sin(u / W * 2 * math.pi * 3 + 1.0))) for u in range(0, W + 1, 8)] + [(W, H)]
    d.polygon(pts, fill=(216, 218, 210))                                                                # grime along the hem (second shirt tone)
    # seat-belt mark: over his right shoulder down to the left hip, with rub bars
    a = np.array([X(-0.105), Y(1.300)]); b = np.array([X(0.105), Y(0.900)]); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]]); hwd = 0.029 * M
    d.polygon([tuple(a + n * hwd), tuple(b + n * hwd), tuple(b - n * hwd), tuple(a - n * hwd)], fill=(178, 186, 194))
    L = np.linalg.norm(b - a)
    for k in range(9):
        p = a + t * L * (0.08 + 0.105 * k); d.line([tuple(p + n * hwd * 0.9 - t * hwd * 0.5), tuple(p - n * hwd * 0.9 + t * hwd * 0.5)], fill=(140, 150, 160), width=max(2, int(0.006 * M)))
    # open collar: his skin shows in the V
    sk2 = (172, 182, 156)
    V = [(X(-0.036), Y(Z1)), (X(0.036), Y(Z1)), (X(0.005), Y(1.214))]; d.polygon(V, fill=sk2); dl.line(V[1:] + [V[0]], fill=255, width=1)
    for sx in (-1, 1): dl.line([(X(sx * 0.013), Y(1.214)), (X(sx * 0.013), H)], fill=255, width=1)       # placket
    for z in (1.145, 1.005, 0.935):                                                                  # buttons (one is gone: loose threads)
        r = 0.0066; d.ellipse([X(-r), Y(z + r), X(r), Y(z - r)], fill=(168, 174, 184))
    for q in (-1, 1): dl.line([(X(-0.006), Y(1.075 + q * 0.006)), (X(0.006), Y(1.075 - q * 0.006))], fill=255, width=1)
    pk = [(0.034, 1.170), (0.034, 1.118), (0.058, 1.102), (0.082, 1.118), (0.082, 1.170), (0.034, 1.170)]   # breast pocket
    dl.line([(X(x), Y(z)) for x, z in pk], fill=255, width=1); dl.line([(X(0.034), Y(1.158)), (X(0.082), Y(1.158))], fill=255, width=1)
    for u in (0.25, 0.75): dl.line([(u * W, Y(1.20)), (u * W, H)], fill=255, width=1)                    # side seams
    for u0, u1 in ((0, 0.25), (0.75, 1.0)): dl.line([(u0 * W, Y(1.226)), (u1 * W, Y(1.226))], fill=255, width=1)     # back yoke
    # blood from the bite on his left jaw: ONE shape (pool on the shoulder, one long run down the outside, a short one, two drops)
    def blob(x, z, rx, rz, col): d.ellipse([X(x - rx), Y(z + rz), X(x + rx), Y(z - rz)], fill=col)
    def run(x, z0_, z1_, w_, col):
        d.rectangle([X(x - w_), Y(z0_), X(x + w_), Y(z1_)], fill=col); blob(x, z1_, w_ * 1.3, w_ * 1.6, col)
    blob(0.078, 1.258, 0.044, 0.054, BLOOD); blob(0.108, 1.226, 0.026, 0.040, BLOOD); blob(0.050, 1.214, 0.020, 0.026, BLOOD)
    run(0.104, 1.23, 1.040, 0.0100, BLOOD); run(0.090, 1.23, 1.184, 0.0085, BLOOD); run(0.052, 1.22, 1.180, 0.0070, BLOOD)
    for x, z, r in ((0.103, 0.996, 0.009), (0.088, 1.150, 0.007)): blob(x, z, r, r * 1.2, BLOOD)
    blob(0.084, 1.268, 0.024, 0.030, BLOOD2)
    # road dirt: tan shapes with a darker core (front left hem, two on the back), and a box pleat down the back
    for x, z, rx, rz in ((-0.062, 0.922, 0.034, 0.020), (-0.30, 1.08, 0.046, 0.034), (0.33, 0.97, 0.034, 0.040)):
        blob(x, z, rx, rz, (190, 164, 124)); blob(x + rx * 0.2, z - rz * 0.1, rx * 0.5, rz * 0.5, (150, 124, 90))
    for u in (0.018, 0.982): dl.line([(u * W, Y(1.226)), (u * W, Y(0.90))], fill=255, width=1)
    d.ellipse([0.845 * W - 0.034 * M, Y(1.300), 0.845 * W + 0.034 * M, Y(1.236)], fill=BLOOD)      # the pool runs over the shoulder onto the back


def _zombie_pre(C, E, g):
    """under the features: darker eye sockets, veins from the temples, speckles, the bite on the left jaw."""
    import random
    rnd = random.Random(9)
    for s in (-1, 1): C.ell(s * 0.35 + g[0], -0.03 + g[1], 0.245, 0.235, (163, 174, 150))
    for _ in range(46):                                                  # speckles (the puppet's mottled skin), kept off the eyes and mouth
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.10, 0.93); u, v = r * math.cos(a), r * math.sin(a)
        if (abs(abs(u) - 0.35) < 0.27 and abs(v + 0.03) < 0.27) or (abs(u) < 0.36 and -0.82 < v < -0.34): continue
        rr = rnd.uniform(0.012, 0.030); C.ell(u, v, rr, rr * rnd.uniform(0.7, 1.0), (170, 181, 150) if rnd.random() < 0.7 else (150, 164, 138))
    vein = (128, 150, 150)
    for s in (-1, 1):                                                    # veins: a forked line from each temple
        C.line([(s * 0.90, 0.36), (s * 0.74, 0.44), (s * 0.62, 0.40), (s * 0.50, 0.50)], 0.020, col=vein)
        C.line([(s * 0.74, 0.44), (s * 0.70, 0.58), (s * 0.60, 0.66)], 0.016, col=vein)
    C.line([(-0.86, -0.20), (-0.72, -0.30), (-0.70, -0.44), (-0.58, -0.52)], 0.018, col=vein)
    C.line([(-0.72, -0.30), (-0.60, -0.28)], 0.014, col=vein)
    # the bite: a dark crescent with tooth marks low on his left jaw, and what ran down from it
    C.ell(0.62, -0.50, 0.135, 0.105, BLOOD); C.ell(0.60, -0.48, 0.085, 0.060, BLOOD2)
    for i in range(5):
        a = math.radians(200 + i * 35); C.ell(0.62 + 0.150 * math.cos(a), -0.50 + 0.120 * math.sin(a), 0.018, 0.018, BLOOD2)
    C.line([(0.66, -0.58), (0.64, -0.74)], 0.040, col=BLOOD); C.line([(0.56, -0.58), (0.53, -0.80)], 0.030, col=BLOOD)


TUFTS = [   # stray locks on the swept hair: (base direction, tip in head radii, width, thickness, lies on the head)
    ((0.25, 0.20, 0.95), (0.66, 0.30, 1.32), 0.52, 0.32, False),          # a cowlick standing up off the parting
    ((-0.12, 0.45, 0.90), (-0.46, 0.80, 1.20), 0.46, 0.30, False),        # a tuft at the crown
    ((-0.22, -0.72, 0.78), (-0.40, -0.985, 0.46), 0.30, 0.18, True),      # two locks fallen onto the forehead
    ((0.30, -0.70, 0.80), (0.54, -0.92, 0.55), 0.26, 0.18, True),
]


def tufts(c, table, col):
    hc = np.array(T3.HEAD_C); R = c.R
    for bpos, tip, wd, th, flat in table:
        base = hc + G.nrm(bpos) * R * 0.98; tp = hc + np.array(tip) * R; mid = (base + tp) / 2; out = G.nrm(mid - hc)
        ctrl = hc + out * max(np.linalg.norm(mid - hc) + R * 0.05, R * 1.08)
        if np.linalg.norm(tp - hc) < R * 1.04: tp = hc + G.nrm(tp - hc) * R * 1.04
        sv = np.linspace(0, 1, 8); prof = np.clip(1 - sv, 0, 1) ** 0.85 * 0.95 + 0.05
        c.add("tuft", G.sweep(G.bezier2(base, ctrl, tp, 8), wd * R * 0.5 * prof, th * R * 0.5 * prof, up=out, n=10, m=2), col, {"head": 1}, -0.35 if flat else 0.9)


def kit_driver(fig):
    c = Ctx(fig); S = fig.spec; shirt = c.top; hw = {"hips": 1}
    set_skin(fig, c, ZSKIN, face_fn2("driver2", "driver", skin=ZSKIN, eye_skin=(163, 174, 150), pre=_zombie_pre))
    top_tex(c, "driver2", draw_driver)
    V = _co(fig.body)
    # --- the tie: pulled 3 cm down off the open collar and twisted over to his left
    rg = _ranges(fig, "tie", fig.body)
    for i, (v0, v1) in enumerate(rg):
        P = V[v0:v1]; t = np.clip((1.262 - P[:, 2]) / 0.257, 0, 1) if i == 0 else np.zeros(len(P))
        xn = P[:, 0] + 0.034 * t ** 1.3 + 0.004; zn = P[:, 2] - 0.030
        dy = np.array([p[1] - fig.torso_y(float(p[0]) if i == 0 else 0.0, float(p[2])) for p in P])
        P[:, 1] = np.array([fig.torso_y(float(x) if i == 0 else 0.0, float(z)) for x, z in zip(xn, zn)]) + dy; P[:, 0] = xn; P[:, 2] = zn
    # --- right sleeve torn off below the elbow: bare, thinner forearm, a jagged cuff, three scratches
    x = -c.shx; zt = EL_Z - 0.085
    for tg in ("arm.R", "hand.R"):
        for v0, v1 in _ranges(fig, tg, fig.body):
            P = V[v0:v1]; m = (P[:, 2] < zt) if tg == "arm.R" else (P[:, 2] > WR_Z - 0.005) & (np.hypot(P[:, 0] - x, P[:, 1]) > 0.022)
            k = 0.74 if tg == "arm.R" else 0.50
            P[m, 0] = x + (P[m, 0] - x) * k; P[m, 1] *= k
    _set_co(fig.body, V)
    recolor(fig, shirt, ZSKIN, tags=["arm.R"], sel=lambda P: P[:, 2] < zt + 0.004); recolor(fig, shirt, ZSKIN, tags=["hand.R"])
    nt_ = 28; tl = []; rr = c.ar + 0.005
    for j in range(nt_):
        a = 2 * math.pi * j / nt_; dv = np.array([math.cos(a), math.sin(a), 0.0])
        zb = zt - 0.012 - 0.040 * abs(((j + 1.0) % 4) - 2.0) / 2.0 - 0.008 * math.sin(j * 1.7); cen = np.array([x, 0, 0.0])
        tl.append([cen + dv * (rr - 0.007) + (0, 0, zt + 0.030), cen + dv * rr + (0, 0, zt + 0.030), cen + dv * (rr + 0.003) + (0, 0, zb), cen + dv * (rr - 0.006) + (0, 0, zb)])
    c.add("torn_sleeve", G.loft(np.array(tl), wrap=True), shirt, w_arm("R"))
    r3 = c.ar * 0.74
    for i in range(3): limb_arc(c, "scratch", x, 0.865 - i * 0.026, r3, r3, 190, 285, BLOOD, {"forearm.R": 1}, dz=0.05, hw=0.004)
    # --- ID lanyard and card (hangs askew on his right), pen in the breast pocket, watch on the left wrist
    xc, zc = -0.058, 1.078
    for sx in (1, -1):
        tstrap(c, "lanyard", [(sx * 0.030 - 0.004, 1.236), (sx * 0.020 + xc * 0.45, 1.17), (xc + sx * 0.005, zc)], (44, 96, 180), w=0.0055, th=0.003, lift=0.004, ow=0.5)
    def card(d, W, H):
        d.rectangle([0, 0, W, H * 0.22], fill=(44, 96, 180)); d.rectangle([W * 0.14, H * 0.32, W * 0.52, H * 0.70], fill=(200, 208, 214))
        d.ellipse([W * 0.24, H * 0.36, W * 0.42, H * 0.52], fill=(120, 128, 138)); d.pieslice([W * 0.17, H * 0.52, W * 0.49, H * 0.88], 180, 360, fill=(120, 128, 138))
        for i in range(3): d.rectangle([W * 0.60, H * (0.36 + i * 0.12), W * (0.88 - 0.1 * (i == 2)), H * (0.41 + i * 0.12)], fill=(120, 128, 138))
        d.rectangle([W * 0.14, H * 0.80, W * 0.88, H * 0.88], fill=(206, 60, 60))
    cp = plate_png("idcard", "", 0.052, 0.076, bg=(246, 246, 244), draw=card)
    c.add("idcard", slab(c, xc - 0.026, xc + 0.026, zc - 0.082, zc - 0.006, True, thick=0.006, sink=0.002, nx=5, nz=3, shear=0.28), (255, 255, 255), WT, 0.7, T3.mat_tex(fig.name + "_id", cp))
    box(c, "idcard", (xc, c.ty(xc, zc) - 0.007, zc - 0.002), (0.008, 0.004, 0.009), STEEL, WT, 4, 4, ow=0.4, n=10, k=6)
    xp = 0.046
    tube(c, "pen", [(xp, c.ty(xp, 1.150) - 0.007, 1.150), (xp, c.ty(xp, 1.212) - 0.008, 1.214)], 0.0068, (36, 72, 160), WT, 0.5)
    box(c, "pen", (xp + 0.001, c.ty(xp, 1.175) - 0.0125, 1.176), (0.0022, 0.002, 0.020), STEEL, WT, 4, 4, ow=0.0, n=8, k=6)
    xw = c.shx; hwL = {"hand.L": 1}
    ring(c, "watch", (xw, 0, WR_Z + 0.008), (xw, 0, WR_Z - 0.012), 0.0235, 0.0235, (92, 60, 40), hwL, 0.4)
    box(c, "watch", (xw + 0.025, 0, WR_Z - 0.002), (0.006, 0.018, 0.018), (222, 180, 70), hwL, 2.6, 2.6, ow=0.5, n=14, k=6)
    box(c, "watch", (xw + 0.031, 0, WR_Z - 0.002), (0.003, 0.012, 0.012), WHITE, hwL, 2.4, 2.4, ow=0.0, n=12, k=6)
    # --- hair: stray locks; trousers: pressed creases, a muddy knee, pocket lines
    tufts(c, TUFTS, c.hair_col)
    crease = (78, 80, 88)
    for s, sx in SIDES:
        leg_line(c, "crease", s, sx, 0.76, 0.53, 270, crease); leg_line(c, "crease", s, sx, 0.40, 0.12, 270, crease)
        rk = c.leg(KN_Z)
        for dz, a in ((0.020, 50), (-0.014, 38)): limb_arc(c, "fold", sx * c.hpx, KN_Z + dz, rk[0], rk[1], 270 - a, 270 + a, crease, w_leg(s))
    return c


# =========================================================================================================== KONG PLUS
def kit_kong_plus(fig):
    """optional upgrade of the approved Kong: the same man after more nights on the job. Nothing of the default look is touched."""
    c = Ctx(fig); hw = {"hips": 1}
    kneepads(c); shin_bands(c, 0.318, 0.362)
    for s, sx in SIDES:                                                 # reflective edge on the short sleeves
        zc = SH_Z - T3.SLV_LEN; cen = np.array(T3._slv_c(sx, zc)); r = T3.SLV_R1 + 0.004
        ring(c, "sleeve_band", tuple(cen + (0, 0, 0.020)), tuple(cen + (0, 0, 0.001)), r, r * 0.96, REFL2, {"upper_arm." + s: 1}, 0.6, p=2.3)
    torch(c, -0.122, 1.205)                                             # on his right pack strap (the radio is on the left one)
    rx0 = 0.126 + 0.026
    coil(c, "cable", [(rx0, c.ty(rx0, 1.12) - 0.012, 1.122), (rx0 + 0.004, c.ty(rx0, 1.05) - 0.014, 1.05), (rx0, c.ty(rx0, 0.95) - 0.016, 0.95), (rx0 - 0.006, c.belt_y(rx0) - 0.008, 0.874)], DARK, WT)
    # reflective RESCUE plate on the pack's back pocket (rides the pack bone: it swings with the pack)
    if getattr(fig, "pack", None) is not None:
        p = plate_png("pack", "RESCUE", 0.190, 0.130, stripe=True); x0, x1, z0, z1, y = -0.095, 0.095, 0.962, 1.092, 0.2985
        Vp = np.array([(x, yy, z) for x in (x0, x1) for yy in (y - 0.012, y + 0.007) for z in (z0, z1)])
        rings = [[(x, y - 0.012, z0), (x, y - 0.012, z1), (x, y + 0.007, z1), (x, y + 0.007, z0)] for x in np.linspace(x0, x1, 5)]
        Vv, Ff, _ = G.loft(np.array(rings)); u = 1.0 - (Vv[:, 0] - x0) / (x1 - x0); v = (Vv[:, 2] - z0) / (z1 - z0)
        c.add("plate_pack", (Vv, Ff, [tuple((float(u[i]), float(v[i])) for i in f) for f in Ff]), (255, 255, 255), {"pack": 1}, 0.8, T3.mat_tex(fig.name + "_packplate", p))
    # rope coil on the right hip, carabiner on the belt, mud on the boots, tape on the left forearm, watch
    xr, zr = -0.176, 0.770; wrp = w_hang("R", 0.86, 0.11, 0.9)
    for i, (rad, col) in enumerate(((0.074, CREAM), (0.058, (232, 222, 204)))):
        pts = [(xr - 0.012 * i, rad * math.sin(a) + 0.012, zr + rad * math.cos(a) * 1.12) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
        loop(c, "rope", pts, 0.0125, col, wrp, up=G.X3, ow=0.8)
    box(c, "rope", (xr - 0.006, 0.012, zr + 0.076), (0.022, 0.020, 0.016), ORANGE, wrp, 3.0, 3.0, ow=0.6)
    tube(c, "rope", [(xr + 0.008, 0.010, zr + 0.085), (xr + 0.014, 0.008, 0.845)], 0.006, DARK, wrp)
    carabiner(c, 0.076)
    for s, sx in SIDES:
        x = sx * T3.HIP_X
        box(c, "mud", (x + sx * 0.010, -0.160, 0.139), (0.036, 0.032, 0.011), MUD, {"toe." + s: 1}, 2.2, 2.2, ow=0.3)
        box(c, "mud", (x - sx * 0.020, -0.079, 0.215 if s == "L" else 0.185), (0.030, 0.013, 0.040), MUD, {"shin." + s: 1}, 2.2, 2.2, ow=0.3)
    xl = T3.SH_X; r = c.ar + 0.004
    ring(c, "tape", (xl, 0, WR_Z + 0.150), (xl, 0, WR_Z + 0.105), r, r, (226, 214, 190), {"forearm.L": 1}, 0.5)
    for dz in (0.118, 0.136): limb_arc(c, "tape", xl, WR_Z + dz, r, r, 150, 330, (150, 138, 116), {"forearm.L": 1}, dz=0.012, hw=0.0022)
    xr2 = -T3.SH_X
    ring(c, "watch", (xr2, 0, WR_Z + 0.092), (xr2, 0, WR_Z + 0.076), r, r, DARK, {"forearm.R": 1}, 0.4)
    box(c, "watch", (xr2 - r - 0.003, 0, WR_Z + 0.084), (0.006, 0.016, 0.016), (170, 226, 236), {"forearm.R": 1}, 3.0, 3.0, ow=0.4, n=12, k=6)
    return c


# ============================================================================================================== EXTRAS
def _plain(col2=None, zip_=True, extra=None):
    pass


def skirt(c, tag, z_top, z_hem, col, flare=0.022, pleats=0, pleat_col=None):
    """a skirt round both legs: hips at the waist, following each thigh toward the hem (so a stride opens it, not tears it)."""
    pw = max(0.150 * c.wt, c.hpx + 0.071 * c.lk * 0.93); a0 = pw + 0.012; b0 = 0.100 * c.dt + 0.012
    def w(P):
        t = G.smooth01((z_top - 0.03 - P[:, 2]) / 0.24) * 0.95; sl = G.smooth01((P[:, 0] + 0.014) / 0.028)
        return {"hips": 1 - t, "thigh.L": t * sl, "thigh.R": t * (1 - sl)}
    zs = np.linspace(z_top, z_hem, 9); rings = []
    for z in zs:
        f = (z_top - z) / (z_top - z_hem); k = 0.80 + 0.20 * G.smooth01(f / 0.25)
        rings.append(G.sring((0, 0, z), (b0 + flare * f) * k, (a0 + flare * f) * k, G.Y3, -G.X3, 40, 2.6))
    c.add(tag, G.loft(np.array(rings)), col, w)
    for i in range(pleats):
        a = math.radians(205 + 130 * i / max(1, pleats - 1)); pts = []
        for z in np.linspace(z_top - 0.05, z_hem + 0.004, 7):
            f = (z_top - z) / (z_top - z_hem); ax, by = a0 + flare * f + 0.0008, b0 + flare * f + 0.0008
            cs, sn = math.cos(a), math.sin(a); r = 1.0 / ((abs(cs) / ax) ** 2.6 + (abs(sn) / by) ** 2.6) ** (1 / 2.6); pts.append((r * cs, r * sn, z))
        c.add(tag, G.sweep(pts, 0.003, 0.002, up=(math.cos(a), math.sin(a), 0), n=6, m=1), pleat_col or INKC, w, 0.0)


def hand_bag(c, tag, s, sx, col, col2, size=(0.036, 0.105, 0.080), drop=0.20, clasp=None):
    """a bag carried in the hand (rides the hand bone); the hand's default finger curl becomes a grip."""
    x = sx * c.shx; w = {"hand." + s: 1}; zc = HAND_Z - drop
    box(c, tag, (x, 0, zc), size, col, w, 4.0, 3.6, n=18, k=10)
    box(c, tag, (x, 0, zc + size[2] * 0.62), (size[0] + 0.003, size[1] + 0.003, size[2] * 0.36), col2, w, 4.0, 3.0, ow=0.7, n=18)
    if clasp: box(c, tag, (x + sx * (size[0] + 0.004), 0, zc + size[2] * 0.36), (0.004, 0.014, 0.012), clasp, w, 3, 3, ow=0.3, n=10, k=6)
    zt = HAND_Z - 0.035
    tube(c, tag, G.bezier2((x, -size[1] * 0.55, zc + size[2] * 0.9), (x, 0, zt + (zt - zc - size[2] * 0.9) * 1.0), (x, size[1] * 0.55, zc + size[2] * 0.9), 9), 0.006, col2, w, 0.6, up=G.X3)
    c.fig.grip[s] = (62.0, 74.0)


def glasses_post(C, E, g):
    for s in (-1, 1):
        u, v = s * 0.33 + g[0] * 0.6, -0.02 + g[1] * 0.6; a, b = 0.205, 0.165
        C.line([(u - a, v + b), (u + a, v + b), (u + a, v - b), (u - a, v - b), (u - a, v + b)], 0.036)
        C.line([(u + s * a, v + 0.06), (s * 0.97, v + 0.10)], 0.030)
    C.line([(-0.125 + g[0] * 0.6, 0.03 + g[1] * 0.6), (0.125 + g[0] * 0.6, 0.03 + g[1] * 0.6)], 0.032)


def headwear(fig, c, kind, col, col2=None):
    """rider helmet | hard hat | cap | hood: replaces the hair object (short hair is rebuilt under hats that show it)."""
    R = c.R; hc = np.array(T3.HEAD_C)
    def build(B, add):
        if kind in ("hardhat", "cap"):
            part, ow = shell(c, 1.085, SHORT_HAIR); add(part, c.hair_col, ow=ow)
        if kind == "helmet":
            off = (0.0, 0.02, 0.06); part, ow = shell(c, 1.16, tab([0, 50, 80, 110, 180], [60, 70, 104, 118, 126]), off); add(part, col, ow=ow)
            cc = hc + np.array(off) * R; th = math.radians(56)
            pts = [cc + 1.19 * R * np.array([math.sin(th) * math.sin(a), -math.sin(th) * math.cos(a), math.cos(th)]) for a in np.radians(np.linspace(-66, 66, 13))]
            add(G.sweep(pts, 0.012, 0.050, up=G.Z3, n=10, p=2.6, m=2), col2 or (36, 52, 84))                                    # raised visor
            st = [cc + 1.165 * R * np.array([0.0, math.sin(t), math.cos(t)]) for t in np.radians(np.linspace(-38, 118, 14))]
            add(G.sweep(st, 0.006, 0.036, up=G.X3, n=8, p=3.0, m=1), WHITE, ow=0.5)                                             # crest stripe
            ch = [hc + 1.012 * R * np.array([math.sin(t), -0.30, -math.cos(t) * 0.955]) for t in np.radians(np.linspace(-74, 74, 13))]
            add(G.sweep(ch, 0.0075, 0.004, up=(0, -1, 0), n=6, m=1), DARK, ow=0.0)                                               # chin strap
        elif kind == "hardhat":
            off = (0.0, 0.0, 0.10); part, ow = shell(c, 1.19, tab([0, 60, 110, 180], [66, 74, 80, 78]), off); add(part, col, ow=ow)
            zr = hc[2] + (0.10 + 1.19 * math.cos(math.radians(72))) * R
            add(G.sellipsoid((0, -0.05 * R, zr), (1.34 * R, 1.44 * R, 0.045 * R), n=32, k=8, p=2.2, q=2.4), col)
            st = [hc + np.array([0, 0, 0.10 * R]) + 1.20 * R * np.array([0.0, math.sin(t), math.cos(t)]) for t in np.radians(np.linspace(-58, 62, 12))]
            add(G.sweep(st, 0.008, 0.030, up=G.X3, n=8, p=3.0, m=1), col2 or col, ow=0.6)
        elif kind == "cap":
            off = (0.0, 0.0, 0.10); part, ow = shell(c, 1.15, tab([0, 60, 110, 180], [66, 80, 88, 84]), off); add(part, col, ow=ow)
            zr = hc[2] + (0.10 + 1.15 * math.cos(math.radians(66))) * R
            tb = math.radians(18.0)                                                          # the bill dips to the front, so its top face is seen from the front
            add(G.sellipsoid((0, -1.20 * R, zr - 0.05 * R), (0.66 * R, 0.50 * R, 0.045 * R), ay=(0.0, math.cos(tb), math.sin(tb)), az=(0.0, -math.sin(tb), math.cos(tb)), n=24, k=8, p=2.4, q=2.4), col2 or col)
            add(G.sellipsoid((0, 0, hc[2] + 1.25 * R), (0.07 * R, 0.07 * R, 0.035 * R), n=10, k=6), col2 or col, ow=0.5)
        elif kind == "hood":
            off = (0.0, 0.06, 0.05); part, ow = shell(c, 1.15, tab([0, 40, 75, 110, 180], [56, 66, 112, 142, 160]), off); add(part, col, ow=ow)
            add(G.sellipsoid(hc + np.array([0, 0.98, 0.72]) * R, (0.34 * R, 0.40 * R, 0.30 * R), n=14, k=8, p=2.2, q=2.2), col, ow=0.8)     # the hood's peak
    swap_hair(fig, build)


def backpack(c, tag, col, col2, size=(0.125, 0.074, 0.160), z=1.085, straps=True):
    w = {"chest": 1}; y = c.ty(0, z, False) + size[1] - 0.004
    box(c, tag, (0, y, z), size, col, w, 3.4, 3.2, n=24, k=12)
    box(c, tag, (0, y + size[1] * 0.92, z - size[2] * 0.30), (size[0] * 0.66, 0.022, size[2] * 0.42), col2, w, 3.6, 3.4, ow=0.8, n=18, k=10)
    if straps:
        for sx in (1, -1): over_shoulder(c, tag, sx * 0.112 * c.wt, col2, z_front=0.985, z_back=1.10, w=0.017)


def draw_rider(d, dl, X, Y, W, H, perim):
    g1, g2 = (46, 160, 72), (28, 112, 54)
    d.rectangle([0, 0, W, H], fill=g1); d.rectangle([0, Y(1.010), W, H], fill=g2); dl.line([(0, Y(1.010)), (W, Y(1.010))], fill=255, width=1)
    d.rectangle([0, Y(1.168), W, Y(1.130)], fill=REFL2)
    for z in (1.168, 1.130): dl.line([(0, Y(z)), (W, Y(z))], fill=255, width=1)
    dl.line([(X(0), Y(Z1)), (X(0), H)], fill=255, width=1)
    d.ellipse([X(0.038), Y(1.118), X(0.086), Y(1.060)], fill=WHITE); dl.ellipse([X(0.038), Y(1.118), X(0.086), Y(1.060)], outline=255, width=1)     # blank round badge
    pk = [(-0.092, 1.105), (-0.092, 1.050), (-0.034, 1.050), (-0.034, 1.105), (-0.092, 1.105)]; dl.line([(X(x), Y(z)) for x, z in pk], fill=255, width=1)
    dl.line([(X(-0.092), Y(1.090)), (X(-0.034), Y(1.090))], fill=255, width=1)


def kit_rider(fig):
    c = Ctx(fig); fix_shoulders(fig, c); top_tex(c, "rider", draw_rider); S = fig.spec; boxc = tuple(S["box"] or (46, 170, 76))
    headwear(fig, c, "helmet", (46, 160, 72))
    recolor(fig, c.skin, GEAR, tags=["hand.L", "hand.R"])                                    # riding gloves
    yb = c.ty(0, 1.10, False) + 0.150; w = {"chest": 1}                                       # the delivery box (cast3d's): lid, reflective strip, blank disc
    box(c, "box", (0, yb, 1.262), (0.196, 0.156, 0.040), (28, 112, 54), w, 7.0, 4.0, n=28, k=8)
    box(c, "box", (0, yb, 1.005), (0.1935, 0.1535, 0.024), REFL2, w, 7.0, 5.0, ow=0.6, n=28, k=8)
    box(c, "box", (0, yb + 0.150, 1.135), (0.070, 0.006, 0.070), WHITE, w, 2.0, 3.0, ow=0.5, n=24, k=6)
    for sx in (1, -1): over_shoulder(c, "box", sx * 0.104 * c.wt, (28, 112, 54), z_front=0.99, z_back=1.12, w=0.018)
    kn = c.leg(KN_Z)
    for s, sx in SIDES:                                                                   # knee guards, phone on the left forearm
        box(c, "knee", (sx * c.hpx, -(kn[1] - 0.004), KN_Z + 0.004), (kn[0] * 0.9, 0.020, 0.058), GEAR, w_leg(s), 3.0, 3.0)
    x = c.shx; r = c.ar + 0.003
    ring(c, "phone", (x, 0, WR_Z + 0.115), (x, 0, WR_Z + 0.055), r, r, DARK, {"forearm.L": 1}, 0.5)
    box(c, "phone", (x, -(r + 0.006), WR_Z + 0.085), (0.020, 0.005, 0.036), (150, 216, 240), {"forearm.L": 1}, 4.0, 4.0, ow=0.5)
    return c


def draw_office(d, dl, X, Y, W, H, perim):
    m1 = (140, 40, 60); m2 = (108, 28, 46); bl = (246, 242, 238)
    d.rectangle([0, 0, W, H], fill=m1)
    V = [(X(-0.060), Y(Z1)), (X(0.060), Y(Z1)), (X(0.0), Y(1.035))]; d.polygon(V, fill=bl)                                    # blouse in the blazer's V
    for sx in (-1, 1):                                                                                                    # lapels
        lp = [(X(sx * 0.060), Y(Z1)), (X(sx * 0.098), Y(1.215)), (X(sx * 0.050), Y(1.150)), (X(0.0), Y(1.035))]
        d.polygon(lp + [(X(sx * 0.030), Y(1.20))], fill=m2); dl.line(lp, fill=255, width=1); dl.line([lp[0], lp[3]], fill=255, width=1)
    dl.line([(X(0), Y(1.035)), (X(0), H)], fill=255, width=1)
    for z in (0.995, 0.940): d.ellipse([X(-0.022), Y(z + 0.009), X(-0.004), Y(z - 0.009)], fill=(222, 184, 80))
    for sx in (-1, 1): dl.line([(X(sx * 0.045), Y(0.925)), (X(sx * 0.105), Y(0.925))], fill=255, width=1)
    d.rectangle([0, Y(0.880), W, H], fill=m2)


def kit_office_woman(fig):
    c = Ctx(fig); fix_shoulders(fig, c); top_tex(c, "office", draw_office); S = fig.spec; tr = tuple(S["trouser"])
    recolor(fig, tr, c.skin, tags=["leg.L", "leg.R"], sel=lambda P: P[:, 2] < 0.56)          # bare legs under the skirt
    skirt(c, "skirt", 0.868, 0.510, (40, 44, 62), flare=0.018)
    xc, zc = 0.0, 1.060                                                                     # lanyard + card (green: the driver's is blue)
    for sx in (1, -1): tstrap(c, "lanyard", [(sx * 0.058, 1.262), (sx * 0.034, 1.17), (sx * 0.006, zc)], (40, 150, 110), w=0.006, th=0.003, lift=0.004, ow=0.5)
    c.add("idcard", slab(c, -0.024, 0.024, zc - 0.070, zc - 0.004, True, thick=0.006, sink=0.002, nx=5, nz=3), WHITE, WT, 0.7)
    box(c, "idcard", (0, c.ty(0, zc - 0.022) - 0.0068, zc - 0.022), (0.016, 0.002, 0.007), (40, 150, 110), WT, 4, 4, ow=0.0, n=8, k=6)
    hand_bag(c, "handbag", "L", 1, (200, 150, 90), (120, 80, 46), clasp=(226, 190, 90))
    return c


def draw_suit(d, dl, X, Y, W, H, perim):
    n1 = (44, 50, 72); n2 = (62, 70, 98); sh = (240, 242, 244)
    d.rectangle([0, 0, W, H], fill=n1)
    V = [(X(-0.050), Y(Z1)), (X(0.050), Y(Z1)), (X(0.0), Y(1.050))]; d.polygon(V, fill=sh)
    for sx in (-1, 1):
        lp = [(X(sx * 0.050), Y(Z1)), (X(sx * 0.100), Y(1.200)), (X(sx * 0.064), Y(1.168)), (X(sx * 0.074), Y(1.150)), (X(0.0), Y(1.050))]
        d.polygon(lp + [(X(sx * 0.024), Y(1.20))], fill=n2); dl.line(lp, fill=255, width=1); dl.line([lp[0], lp[4]], fill=255, width=1)
    dl.line([(X(0), Y(1.050)), (X(0), H)], fill=255, width=1)
    for z in (1.010, 0.950): d.ellipse([X(-0.020), Y(z + 0.008), X(-0.004), Y(z - 0.008)], fill=(20, 22, 30))
    dl.line([(X(0.040), Y(1.150)), (X(0.092), Y(1.150))], fill=255, width=1); d.polygon([(X(0.050), Y(1.151)), (X(0.064), Y(1.176)), (X(0.080), Y(1.151))], fill=WHITE)
    for sx in (-1, 1): dl.rectangle([X(sx * 0.075 - 0.030), Y(0.945), X(sx * 0.075 + 0.030), Y(0.925)], outline=255, width=1)
    dl.line([(0, Y(Z0)), (0, Y(1.20))], fill=255, width=1); dl.line([(W - 1, Y(Z0)), (W - 1, Y(1.20))], fill=255, width=1)


UMB_ARM = dict(fwd=-10.0, out=20.0, elbow=116.0)


def _hold_point(c, side=-1):
    """the palm centre (chest space, rest) of an arm held by UMB_ARM: T3.arm_fk's own maths."""
    from mathutils import Matrix, Vector
    a = UMB_ARM; Rm = Matrix.Rotation(math.radians(-side * a["out"]), 3, "Y") @ Matrix.Rotation(math.radians(-a["fwd"]), 3, "X")
    d1 = Rm @ Vector((0, 0, -1)); d2 = Rm @ (Matrix.Rotation(math.radians(-a["elbow"]), 3, "X") @ Vector((0, 0, -1)))
    return np.array((side * c.shx, 0, SH_Z)) + np.array(d1) * T3.L_ARM[0] + np.array(d2) * (T3.L_ARM[1] + 0.048)


def umbrella(c, tag, col, col2, side=-1, radius=0.50):
    """an open umbrella held in front of the shoulder, leaning back over it. It rides the CHEST (a swinging arm would wave
    it about): C2.pose(fig, P) puts the hand on the handle."""
    Hp = _hold_point(c, side); u = G.nrm(np.array([-side * 0.07, 0.10, 1.0])); w = {"chest": 1}
    L = (2.02 - Hp[2]) / u[2]; Cc = Hp + u * L; e1 = G.nrm(np.cross(G.Y3, u)); e2 = np.cross(u, e1)
    Hh = 0.20; n = 48; k = 9; rings = []
    for i in range(k + 1):
        f = max(0.03, i / k); th = f * math.radians(84); rg = []
        for j in range(n):
            az = 2 * math.pi * j / n; sc = 1.0 - 0.075 * f ** 3 * (1.0 - abs(math.cos(4 * az)))
            rg.append(Cc + (e1 * math.cos(az) + e2 * math.sin(az)) * radius * math.sin(th) * sc + u * Hh * (math.cos(th) - 0.10))
        rings.append(rg)
    last = np.array(rings[-1]); rings.append((Cc + (last - Cc) * 0.93 + u * 0.010).tolist())
    c.add(tag, G.loft(np.array(rings)), col, w)
    for j in range(8):                                                   # rib lines on the canopy
        az = 2 * math.pi * j / 8; pts = [Cc + (e1 * math.cos(az) + e2 * math.sin(az)) * (radius + 0.002) * math.sin(t) + u * (Hh + 0.002) * (math.cos(t) - 0.10) for t in np.radians(np.linspace(10, 82, 8))]
        c.add(tag, G.sweep(pts, 0.0035, 0.002, up=u, n=6, m=1), col2, w, 0.0)
    tube(c, tag, [Hp - u * 0.07, Cc + u * Hh * 0.86], 0.0075, STEEL, w, 0.6)
    tube(c, tag, [Cc + u * Hh * 0.86, Cc + u * (Hh * 0.9 + 0.07)], 0.009, col2, w, 0.6)
    hd = G.bezier2(Hp - u * 0.07, Hp - u * 0.16, Hp - u * 0.13 - np.array([0, 0.055, 0]), 8)
    tube(c, tag, np.vstack([[Hp + u * 0.045], hd]), 0.0125, (120, 78, 44), w, 0.8)
    c.fig.c2_pose = "umbrella." + ("R" if side < 0 else "L")


def kit_salaryman(fig):
    c = Ctx(fig); fix_shoulders(fig, c); S = fig.spec; old = c.top; navy = (44, 50, 72)
    recolor(fig, old, navy, tags=["sleeve.L", "sleeve.R", "arm.L", "arm.R", "torso"]); c.top = navy
    top_tex(c, "suit", draw_suit)
    fig.face_fn = face_fn2("glasses", "extra", post=glasses_post); fig.set_face(fig.default_expr)
    umbrella(c, "umbrella", (36, 58, 122), (20, 30, 70))
    x = c.shx; w = {"hand.L": 1}; zc = HAND_Z - 0.235                                         # briefcase in the left hand
    box(c, "briefcase", (x, 0, zc), (0.040, 0.165, 0.115), (92, 62, 40), w, 6.0, 5.0, n=20, k=10)
    box(c, "briefcase", (x + 0.041, 0, zc + 0.045), (0.004, 0.030, 0.018), (226, 190, 90), w, 4, 4, ow=0.3, n=10, k=6)
    tube(c, "briefcase", G.bezier2((x, -0.055, zc + 0.110), (x, 0, HAND_Z + 0.02), (x, 0.055, zc + 0.110), 9), 0.007, (60, 40, 26), w, 0.6, up=G.X3)
    fig.grip["L"] = (62.0, 74.0)
    return c


def kit_poncho(fig):
    c = Ctx(fig); pc = (246, 206, 60); pc2 = (214, 170, 36)
    headwear(fig, c, "hood", pc)
    zs = [1.335, 1.300, 1.262, 1.215, 1.12, 1.00, 0.88, 0.76, 0.700]; aa = [0.062, 0.084, c.shx + 0.030, c.shx + 0.062, 0.238, 0.266, 0.286, 0.300, 0.304]
    bb = [0.056, 0.074, 0.104, 0.124, 0.160, 0.186, 0.204, 0.216, 0.218]
    c.add("poncho", G.loft(np.array([G.sring((0, 0.004, z), b, a, G.Y3, -G.X3, 44, 2.5) for z, a, b in zip(zs, aa, bb)])), pc, WT)
    hem = G.sring((0, 0.004, 0.716), 0.2185, 0.3045, G.Y3, -G.X3, 44, 2.5); br = []
    for j in range(44):
        p = hem[j]; o = G.nrm(np.array([p[0] / 0.30 ** 2, p[1] / 0.21 ** 2, 0])) * 0.004
        br.append([p - o + (0, 0, 0.016), p + o + (0, 0, 0.016), p + o + (0, 0, -0.016), p - o + (0, 0, -0.016)])
    c.add("poncho", G.loft(np.array(br), wrap=True), pc2, WT, 0.5)
    for xf in (-0.11, 0.12):                                                              # two fold lines down the front
        pts = [(xf * (0.6 + 0.4 * (1.2 - z) / 0.5), -float(np.interp(z, zs[::-1], bb[::-1])) * (1 - abs(xf * (0.6 + 0.4 * (1.2 - z) / 0.5) / float(np.interp(z, zs[::-1], aa[::-1]))) ** 2.5) ** 0.4 - 0.0008 + 0.004, z) for z in np.linspace(1.18, 0.76, 8)]
        c.add("poncho", G.sweep(pts, 0.0035, 0.002, up=(0, -1, 0), n=6, m=1), pc2, WT, 0.0)
    for i, z in enumerate((1.20, 1.10)): box(c, "poncho", (0.0, -float(np.interp(z, zs[::-1], bb[::-1])) - 0.001, z), (0.011, 0.004, 0.011), WHITE, WT, 2.2, 2.2, ow=0.4, n=12, k=6)   # snaps
    S = fig.spec; recolor(fig, tuple(S["shoe_col"]), (236, 96, 40), tags=["foot.L", "foot.R"])       # rubber boots
    for s, sx in SIDES:
        x = sx * c.hpx; ring(c, "boots", (x, 0.004, 0.300), (x, 0.004, 0.100), 0.050, 0.054, (236, 96, 40), T3.w_z(0.07, 0.15, "foot." + s, "shin." + s), 0.9)
        ring(c, "boots", (x, 0.004, 0.306), (x, 0.004, 0.288), 0.054, 0.058, (200, 70, 26), {"shin." + s: 1}, 0.6)
    x = -c.shx; w = {"hand.R": 1}; zc = HAND_Z - 0.185                                      # a shopping bag in the right hand
    box(c, "bag", (x, 0, zc), (0.050, 0.085, 0.095), (238, 240, 244), w, 3.0, 2.6, n=18, k=10)
    box(c, "bag", (x - 0.050, 0, zc - 0.010), (0.003, 0.050, 0.026), (226, 80, 80), w, 4, 4, ow=0.0, n=10, k=6)
    tube(c, "bag", G.bezier2((x, -0.040, zc + 0.080), (x, 0, HAND_Z + 0.005), (x, 0.040, zc + 0.080), 8), 0.004, (238, 240, 244), w, 0.5, up=G.X3)
    fig.grip["R"] = (62.0, 74.0)
    return c


def draw_worker(d, dl, X, Y, W, H, perim):
    v1 = (212, 232, 64); v2 = (236, 128, 32)
    d.rectangle([0, 0, W, H], fill=v1)
    for sx in (-1, 1):
        d.rectangle([X(sx * 0.074 - 0.017), 0, X(sx * 0.074 + 0.017), H], fill=REFL2)
        for dx in (-0.017, 0.017): dl.line([(X(sx * 0.074 + dx), 0), (X(sx * 0.074 + dx), H)], fill=255, width=1)
    for u in (0.5 - 0.5 + 0.09, 1 - 0.09):                                                # the two stripes on the back
        d.rectangle([u * W - 0.017 * W / perim, 0, u * W + 0.017 * W / perim, H], fill=REFL2)
        for dx in (-0.017, 0.017): dl.line([(u * W + dx * W / perim, 0), (u * W + dx * W / perim, H)], fill=255, width=1)
    d.rectangle([0, Y(0.985), W, Y(0.940)], fill=REFL); d.rectangle([0, Y(0.960), W, Y(0.940)], fill=REFL2)
    for z in (0.985, 0.940): dl.line([(0, Y(z)), (W, Y(z))], fill=255, width=1)
    d.rectangle([0, Y(0.886), W, H], fill=v2); dl.line([(0, Y(0.886)), (W, Y(0.886))], fill=255, width=1)
    dl.line([(X(0), Y(Z1)), (X(0), H)], fill=255, width=1)
    V = [(X(-0.040), Y(Z1)), (X(0.040), Y(Z1)), (X(0.0), Y(1.200))]; d.polygon(V, fill=(150, 196, 232)); dl.line(V[1:] + [V[0]], fill=255, width=1)


def kit_worker(fig):
    c = Ctx(fig); fix_shoulders(fig, c); top_tex(c, "worker", draw_worker); S = fig.spec
    headwear(fig, c, "hardhat", (246, 200, 44), (228, 170, 30))
    recolor(fig, tuple(S["shoe_col"]), (176, 130, 70), tags=["foot.L", "foot.R"])               # work boots
    recolor(fig, c.skin, (214, 180, 120), tags=["hand.L", "hand.R"])                            # leather work gloves
    x = c.shx; w = {"hand.L": 1}; zt = HAND_Z - 0.105                                        # pinto: the stacked lunch carrier
    for i in range(3):
        zc = zt - 0.036 - i * 0.062; c.add("pinto", G.sweep([(x, 0, zc + 0.027), (x, 0, zc - 0.027)], 0.050, 0.050, up=G.Y3, n=18, m=2, round0=False, round1=False), (206, 212, 220) if i != 1 else (176, 184, 196), w, 0.8)
    box(c, "pinto", (x, 0, zt - 0.004), (0.040, 0.040, 0.010), (176, 184, 196), w, 2.2, 3.0, ow=0.5)
    tube(c, "pinto", [(x, -0.056, zt - 0.20), (x, -0.056, zt - 0.01), (x, -0.030, HAND_Z - 0.020), (x, 0.030, HAND_Z - 0.020), (x, 0.056, zt - 0.01), (x, 0.056, zt - 0.20)], 0.0055, (150, 158, 170), w, 0.5, up=G.X3)
    fig.grip["L"] = (62.0, 74.0)
    xs = -c.shx                                                                              # rolled sleeve cuffs, tool pouch on the belt
    for s, sx in SIDES: ring(c, "cuff", (sx * c.shx, 0, EL_Z + 0.030), (sx * c.shx, 0, EL_Z - 0.004), c.ar + 0.006, c.ar + 0.006, (176, 214, 240), w_arm(s), 0.7)
    xt = -0.098; yt = c.belt_y(xt) - 0.016
    yt -= 0.006; box(c, "tools", (xt, yt, 0.816), (0.034, 0.020, 0.042), (150, 104, 60), w_hang("R", 0.86), 3.6, 3.6)
    tube(c, "tools", [(xt - 0.010, yt - 0.004, 0.835), (xt - 0.012, yt - 0.006, 0.905)], 0.007, RED, w_hang("R", 0.86), 0.5)
    tube(c, "tools", [(xt + 0.012, yt - 0.004, 0.835), (xt + 0.014, yt - 0.006, 0.885)], 0.006, STEEL, w_hang("R", 0.86), 0.5)
    return c


def draw_student(d, dl, X, Y, W, H, perim):
    d.rectangle([0, 0, W, H], fill=(246, 246, 244))
    for sx in (-1, 1): dl.line([(X(sx * 0.012), Y(Z1)), (X(sx * 0.012), H)], fill=255, width=1)
    for z in (1.215, 1.145, 1.075, 1.005, 0.935): d.ellipse([X(-0.006), Y(z + 0.006), X(0.006), Y(z - 0.006)], fill=(170, 178, 190))
    pk = [(0.034, 1.170), (0.034, 1.112), (0.084, 1.112), (0.084, 1.170), (0.034, 1.170)]; dl.line([(X(x), Y(z)) for x, z in pk], fill=255, width=1)
    for i in range(3): d.rectangle([X(-0.086 + i * 0.016), Y(1.160), X(-0.076 + i * 0.016), Y(1.148)], fill=(40, 60, 150))            # embroidered school initials (three dots)
    for u in (0.25, 0.75): dl.line([(u * W, Y(1.20)), (u * W, H)], fill=255, width=1)


def kit_student(fig):
    c = Ctx(fig); fix_shoulders(fig, c); top_tex(c, "student", draw_student); S = fig.spec; tr = tuple(S["trouser"]); navy = (34, 48, 104)
    recolor(fig, tr, c.skin, tags=["leg.L", "leg.R"], sel=lambda P: P[:, 2] < 0.56)
    recolor(fig, c.skin, WHITE, tags=["leg.L", "leg.R"], sel=lambda P: P[:, 2] < 0.275)                                     # white socks
    for s, sx in SIDES: ring(c, "sock", (sx * c.hpx, 0, 0.283), (sx * c.hpx, 0, 0.262), c.leg(0.27)[0] + 0.003, c.leg(0.27)[1] + 0.003, WHITE, {"shin." + s: 1}, 0.5)
    skirt(c, "skirt", 0.868, 0.530, navy, flare=0.040, pleats=6, pleat_col=(16, 24, 60))
    backpack(c, "backpack", (224, 80, 108), (150, 40, 66))
    box(c, "backpack", (0.118, c.ty(0, 1.085, False) + 0.060, 1.00), (0.010, 0.022, 0.026), YELLOW, {"chest": 1}, 2.2, 2.2, ow=0.5)   # charm
    tie = [(0.0, c.ty(0, 1.262) - 0.012, 1.262), (0.0, c.ty(0, 1.20) - 0.010, 1.20)]                                          # short navy neck ribbon
    for sx in (1, -1): c.add("ribbon", G.sweep([(0, c.ty(0, 1.262) - 0.012, 1.266), (sx * 0.032, c.ty(0.03, 1.24) - 0.012, 1.214)], [0.010, 0.016], 0.005, up=(0, -1, 0), n=10, p=3.0, m=2), navy, WT, 0.7)
    box(c, "ribbon", (0, c.ty(0, 1.266) - 0.014, 1.266), (0.013, 0.008, 0.011), navy, WT, 3, 3, ow=0.7)
    return c


def draw_hoodie(d, dl, X, Y, W, H, perim):
    h1 = (92, 98, 108); h2 = (70, 76, 86)
    d.rectangle([0, 0, W, H], fill=h1)
    pk = [(-0.100, 0.900), (-0.074, 1.000), (0.074, 1.000), (0.100, 0.900)]; d.polygon([(X(x), Y(z)) for x, z in pk], fill=h2); dl.line([(X(x), Y(z)) for x, z in pk], fill=255, width=1)
    d.rectangle([0, Y(0.892), W, H], fill=h2); dl.line([(0, Y(0.892)), (W, Y(0.892))], fill=255, width=1)
    for sx in (-1, 1):
        d.line([(X(sx * 0.020), Y(1.24)), (X(sx * 0.024), Y(1.10))], fill=WHITE, width=max(3, int(0.007 * W / perim)))
        d.ellipse([X(sx * 0.024 - 0.007), Y(1.106), X(sx * 0.024 + 0.007), Y(1.086)], fill=WHITE)
    d.rectangle([X(0.040), Y(1.160), X(0.090), Y(1.118)], fill=(236, 96, 40))


def kit_teen(fig):
    c = Ctx(fig); fix_shoulders(fig, c); top_tex(c, "hoodie", draw_hoodie)
    headwear(fig, c, "cap", (206, 52, 48), (150, 30, 30))
    hoodc = (92, 98, 108)                                                                    # hood lying on the shoulders, headphones round the neck
    c.add("hood", G.sweep(G.catmull([(-0.085 * c.wt / 0.74, 0.012, 1.300), (-0.06, 0.085, 1.285), (0.0, 0.112, 1.275), (0.06, 0.085, 1.285), (0.085 * c.wt / 0.74, 0.012, 1.300)], 4), 0.030, 0.040, up=G.Z3, n=12, p=2.4, m=3), hoodc, {"chest": 1})
    for sx in (1, -1):
        box(c, "phones", (sx * 0.074, -0.030, 1.310), (0.016, 0.034, 0.034), (36, 36, 37), {"chest": 1}, 2.6, 2.6)
        box(c, "phones", (sx * 0.090, -0.030, 1.310), (0.004, 0.020, 0.020), (236, 96, 40), {"chest": 1}, 2.4, 2.4, ow=0.3, n=12, k=6)
    backpack(c, "backpack", (54, 54, 55), (36, 36, 37), size=(0.115, 0.066, 0.150), z=1.09)
    return c


# ================================================================================================================ API
KITS = {
    "crew2": dict(base="crew", fn=kit_crew, label="YOUNG RESCUE WORKER"),
    "driver2": dict(base="driver", fn=kit_driver, label="ZOMBIE DRIVER"),
    "kong_plus": dict(base=None, fn=kit_kong_plus, label="KONG PLUS"),
    "rider": dict(base="extra_rider", fn=kit_rider, label="delivery rider"),
    "office_woman": dict(base="extra_office_woman", fn=kit_office_woman, label="office woman"),
    "salaryman": dict(base="extra_salaryman", fn=kit_salaryman, label="salaryman, umbrella"),
    "poncho": dict(base="extra_yellow", fn=kit_poncho, label="rain poncho"),
    "worker": dict(base="extra_worker", fn=kit_worker, label="site worker"),
    "student": dict(base="extra_student", fn=kit_student, label="student"),
    "teen": dict(base="extra_hoodie", fn=kit_teen, label="teen, cap"),
}


def dress(fig, kit):
    """attach the kit's parts to an existing figure (T3.Kong for "kong_plus", a C3.Figure of KITS[kit]["base"] otherwise).
    Returns the figure. fig.kit = the added mesh object, fig.kit_tags = [(part tag, v0, v1)], fig.kit_name = kit."""
    if getattr(fig, "kit_name", None): raise RuntimeError("%s is already dressed (%s)" % (fig.name, fig.kit_name))
    c = KITS[kit]["fn"](fig); c.finish(); fig.kit_name = kit
    return fig


def make(name, kit, height=None, collection=None):
    """build the kit's base figure and dress it."""
    base = KITS[kit]["base"]
    fig = T3.Kong(name, **({"height": height} if height else {}), collection=collection) if base is None else C3.Figure(name, base, height=height, collection=collection)
    return dress(fig, kit)


def pose(fig, P):
    """adjust a pose dict for what the kit holds (only the umbrella needs it: that arm goes to the handle). Returns P."""
    cp = getattr(fig, "c2_pose", None)
    if cp and cp.startswith("umbrella"):
        s = cp[-1]; P["arm" + s] = T3.arm_fk(UMB_ARM["fwd"], UMB_ARM["out"], UMB_ARM["elbow"], side=-1 if s == "R" else 1); P["fing" + s] = (76.0, 86.0)
    return P
