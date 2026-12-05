"""cast3d.py -- the rest of the hook's cast as parameterised variants of the toon3d character (same rig, shading, ink outline).

    import cast3d as C3
    crew = C3.Figure("crew", "crew")                # the young rescue worker;  height from the spec (model metres, Kong = 1.80)
    drv  = C3.Figure("driver", "driver")            # the zombie driver (seated in the car and out of it: one model)
    ext  = C3.Figure("rider", "extra_rider")        # low-detail background person (see EXTRAS)
    crew.pose(C3.neutral_pose(crew), frame=1)       # every pose dict / motion of toon3d + t3_motion works: same bones, same lengths
    C3.Figure("crew", "crew", height=1.762 * 2.86 / 1.80)   # the hook's stage units (Kong 2.86)

A Figure is toon3d.Actor with Kong's skeleton: all bone names, limb lengths and joint heights are Kong's, only the shoulder
and hip joints move in x (narrower builds), the head ball can be scaled, and the whole figure is scaled to its height.
Meshes are built from a spec (SPECS): torso width / depth, limb radii, costume (rescue jacket | office shirt + tie | plain
top), sleeves, hands (glove | skin | claw), trousers, boots | shoes, hair style, skin colour, face set (cast_face.py).
"""
import os, sys, math, json, hashlib
import numpy as np
import bpy
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import toon3d as T3, t3_geom as G
import cast_face as CF

TEX = os.path.join(HERE, "tex")
lin = T3.lin
SH_Z, EL_Z, WR_Z, HAND_Z = T3.SH_Z, T3.EL_Z, T3.WR_Z, T3.HAND_Z
HIP_Z, KN_Z, AN_Z = T3.HIP_Z, T3.KN_Z, T3.AN_Z
Z0, Z1 = 0.862, 1.312                 # the top garment's texture runs over Kong's vest range

BASE = dict(
    face="extra", skin=(252, 247, 240), height=1.70, head=1.0,
    wt=0.74, dt=0.84, sh_x=0.142, hip_x=0.068, leg=0.70, arm_r=0.031, stance=0.110,
    top="plain", top_col=(136, 136, 136), top_line=True, sleeve="long", collar=False, collar_col=None, hem=None, tie=None,
    hands="skin", hand_k=0.78, flag=False, radio=False, label=None,
    trouser=(68, 68, 70), belt=(43, 43, 43), buckle=True, pouch=False,
    feet="shoe", shoe_col=(42, 42, 42), sole_col=(28, 28, 28), boot_k=0.80, boot_top=0.245,
    hair="short", hair_col=(30, 29, 30), box=None,
)
SPECS = {}
# the young rescue worker: the puppet "crew" (v8/cast/draw8.py; proportions of the first sheet's James): slim, long orange
# sleeves, black gloves, no backpack, crest of black spikes with a lock between the eyes
SPECS["crew"] = dict(BASE, face="crew", height=1.762, head=0.955, wt=0.78, dt=0.86, sh_x=0.150, hip_x=0.071, leg=0.74, arm_r=0.034, stance=0.118,
                     top="rescue", top_col=(236, 128, 32), collar=True, hands="glove", hand_k=0.90, flag=True, radio=True, label="RESCUE",
                     trouser=(52, 51, 52), belt=(36, 36, 37), pouch=True, feet="boot", boot_k=0.84, boot_top=0.245,
                     hair="crest", hair_col=(30, 29, 30))
# the driver: the puppet "driver" (proportions of the first sheet's Khun Tos): narrow, white office shirt with a torn hem
# and stains, loose dark-red tie, grey trousers, brown belt, low shoes, pale green skin, small clawed hands, swept dark hair
SPECS["driver"] = dict(BASE, face="driver", skin=(178, 200, 152), height=1.699, head=1.0, wt=0.70, dt=0.80, sh_x=0.134, hip_x=0.064, leg=0.66, arm_r=0.031,
                       stance=0.105, top="office", top_col=(238, 241, 243), collar=True, hem="torn", tie=(125, 29, 34), hands="claw", hand_k=0.74,
                       trouser=(115, 118, 125), belt=(72, 50, 34), feet="shoe", shoe_col=(46, 46, 46), hair="swept", hair_col=(48, 42, 38))
# background people (10 puppet kinds in the hook, 2.55-2.85 stage units = 1.60-1.79 m): one low-detail build, colours per role
EXTRAS = {
    "rider": dict(top_col=(46, 160, 72), trouser=(40, 40, 42), shoe_col=(52, 150, 70), sole_col=(240, 240, 236), hair="short", box=(46, 170, 76), height=1.66),
    "office_woman": dict(top_col=(140, 40, 60), trouser=(50, 50, 56), hair="bob", hair_col=(60, 40, 34), height=1.62),
    "old_man": dict(top_col=(96, 150, 222), trouser=(186, 160, 120), hair="short", hair_col=(170, 170, 172), height=1.68),
    "hoodie": dict(top_col=(92, 98, 108), trouser=(52, 82, 130), shoe_col=(236, 236, 232), hair="short", height=1.70),
    "worker": dict(top_col=(150, 196, 232), trouser=(60, 60, 64), hair="short", height=1.76),
    "student": dict(top_col=(244, 244, 242), trouser=(44, 62, 120), hair="bob", height=1.60),
    "teen": dict(top_col=(40, 140, 130), trouser=(70, 100, 150), shoe_col=(200, 60, 50), hair="short", height=1.64),
    "salaryman": dict(top_col=(240, 242, 244), trouser=(38, 40, 52), tie=(40, 70, 150), collar=True, hair="short", hair_col=(120, 120, 122), height=1.72),
    "pink": dict(top_col=(214, 120, 170), trouser=(200, 178, 140), shoe_col=(236, 236, 232), hair="bob", hair_col=(84, 54, 40), height=1.63),
    "yellow": dict(top_col=(240, 200, 50), trouser=(84, 70, 130), hair="bob", height=1.65),
}
for _k, _v in EXTRAS.items():
    SPECS["extra_" + _k] = dict(BASE, **_v)


def make_joints(sh_x, hip_x):
    """Kong's rest skeleton with the shoulder and hip joints moved in x (same names, same lengths, same heights)."""
    Jn = dict(T3.J)
    for s, sx in (("L", 1), ("R", -1)):
        for n in ("shoulder.", "upper_arm.", "forearm.", "hand.", "prop.", "fing1.", "fing2."):
            par, p = Jn[n + s]; Jn[n + s] = (par, (sx * sh_x, p[1], p[2]))
        for n in ("thigh.", "shin.", "foot.", "toe."):
            par, p = Jn[n + s]; Jn[n + s] = (par, (sx * hip_x, p[1], p[2]))
    return Jn


# crest: Kong's 20 spike bones (so the hair springs work), longer and lower at the sides, taller on top, a lock between the eyes.
# (bone, base direction, tip in head radii, width, thickness, bulge)
CREST = [
    ("fr0", (-0.640, -0.480, 0.600), (-0.840, -0.560, 0.080), 0.52, 0.26, 0.04),
    ("fr1", (-0.080, -0.580, 0.840), (0.030, -0.975, 0.060), 0.50, 0.26, 0.05),          # the lock between the eyes
    ("fr1", (-0.360, -0.540, 0.800), (-0.520, -0.800, 0.430), 0.44, 0.24, 0.04),
    ("fr2", (0.300, -0.540, 0.820), (0.500, -0.800, 0.440), 0.46, 0.24, 0.04),
    ("fr3", (0.640, -0.480, 0.600), (0.850, -0.560, 0.100), 0.52, 0.26, 0.04),
    ("sr0", (-0.744, -0.047, 0.346), (-1.380, -0.019, 0.300), 0.66, 0.41, 0.06),
    ("sr1", (-0.781, 0.047, 0.067), (-1.330, 0.037, -0.250), 0.64, 0.39, 0.05),
    ("sr2", (-0.744, 0.093, -0.157), (-1.110, 0.037, -0.700), 0.56, 0.35, 0.04),
    ("sl0", (0.744, -0.047, 0.346), (1.360, -0.019, 0.340), 0.66, 0.41, 0.05),
    ("sl1", (0.781, 0.047, 0.067), (1.320, 0.037, -0.230), 0.64, 0.39, 0.05),
    ("sl2", (0.744, 0.093, -0.157), (1.090, 0.037, -0.680), 0.56, 0.35, 0.04),
    ("tp1", (-0.651, -0.019, 0.532), (-1.160, -0.056, 0.960), 0.69, 0.43, 0.06),
    ("tp0", (-0.420, -0.093, 0.800), (-0.420, -0.186, 1.400), 0.80, 0.50, 0.08),
    ("tp3", (0.093, 0.047, 0.848), (0.130, 0.019, 1.440), 0.86, 0.50, 0.05),
    ("tp2", (0.500, -0.037, 0.700), (0.740, -0.074, 1.260), 0.62, 0.42, 0.04),
    ("bk0", (-0.428, 0.614, 0.420), (-0.680, 1.120, 0.700), 0.69, 0.43, 0.06),
    ("bk1", (0.428, 0.614, 0.420), (0.660, 1.130, 0.650), 0.69, 0.43, 0.06),
    ("bk2", (0.000, 0.800, 0.234), (0.028, 1.300, 0.230), 0.74, 0.45, 0.06),
    ("bk3", (-0.465, 0.688, -0.175), (-0.640, 1.130, -0.520), 0.65, 0.39, 0.05),
    ("bk4", (0.465, 0.688, -0.175), (0.620, 1.130, -0.560), 0.65, 0.39, 0.05),
    ("bk5", (0.000, 0.800, -0.305), (0.000, 1.140, -0.760), 0.69, 0.39, 0.05),
]
# hairlines: (degrees round from the forehead peak, polar angle of the hairline from the crown)
HAIRLINES = {
    "crest": ([0, 28, 52, 68, 82, 100, 135, 180], [44, 52, 68, 86, 114, 120, 132, 144]),
    "swept": ([0, 30, 55, 72, 86, 110, 140, 180], [50, 54, 64, 80, 100, 112, 124, 132]),
    "short": ([0, 30, 55, 72, 86, 110, 140, 180], [52, 56, 66, 80, 98, 108, 120, 128]),
    "bob": ([0, 30, 50, 64, 78, 100, 140, 180], [56, 60, 70, 96, 138, 148, 152, 154]),
}


def _hairline(style, az, peak=0.0):
    x, y = HAIRLINES[style]
    phi = abs(((math.degrees(az) + 90.0 - peak + 180.0) % 360.0) - 180.0)
    i = max(j for j in range(len(x) - 1) if x[j] <= phi + 1e-9) if phi < x[-1] else len(x) - 2
    u = (phi - x[i]) / (x[i + 1] - x[i]); u = u * u * (3 - 2 * u)
    return y[i] + (y[i + 1] - y[i]) * u


def top_texture(S, perim, path):
    """the top garment unrolled like Kong's vest: u = arc length round the chest (0.5 = front centre, + = the character's
    left), v = height Z0..Z1. Colour = the cloth, alpha = distance field of the drawn lines. Never rewritten once it exists."""
    rng = 0.02
    if os.path.exists(path): return rng
    W = 2048; Hh = int(round((Z1 - Z0) / perim * W)); px = perim / W
    im = Image.new("RGB", (W, Hh), tuple(S["top_col"])); d = ImageDraw.Draw(im)
    ln = Image.new("L", (W, Hh), 0); dl = ImageDraw.Draw(ln)
    Y = lambda z: (Z1 - z) / (Z1 - Z0) * Hh
    X = lambda x: (0.5 + x / perim) * W
    kind = S["top"]
    if kind == "rescue":
        b0, b1 = 0.932, 0.978                                  # Kong's reflective band
        d.rectangle([0, Y(b1), W, Y(b0)], fill=(196, 198, 200)); d.rectangle([0, Y(b0 + (b1 - b0) * 0.42), W, Y(b0)], fill=(238, 238, 236))
        for z in (b0, b1): dl.line([(0, Y(z)), (W, Y(z))], fill=255, width=1)
        dl.line([(X(0), Y(Z1)), (X(0), Y(Z0))], fill=255, width=1)                      # zip
        if S.get("label"):
            lx0, lx1, lz0, lz1 = 0.014, 0.104, 1.088, 1.134                              # on his left chest, beside the zip (the puppet's place)
            d.rectangle([X(lx0), Y(lz1), X(lx1), Y(lz0)], fill=(40, 40, 42)); dl.rectangle([X(lx0), Y(lz1), X(lx1), Y(lz0)], outline=255, width=1)
            fs = int((Y(lz0) - Y(lz1)) * 0.92)
            while True:
                font = ImageFont.truetype(T3.FONT, fs); bb = d.textbbox((0, 0), S["label"], font=font)
                if bb[2] - bb[0] <= (X(lx1) - X(lx0)) * 0.88 or fs < 10: break
                fs -= 1
            cx = (X(lx0) + X(lx1)) / 2; cy = (Y(lz0) + Y(lz1)) / 2
            d.text((cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2), S["label"], font=font, fill=(250, 250, 248))
    elif kind == "office":
        tan, tan2 = (176, 152, 118), (136, 112, 82)
        for (x, z, rx, rz, c) in ((-0.062, 1.128, 0.020, 0.015, tan), (0.050, 0.992, 0.026, 0.019, tan), (-0.040, 0.948, 0.015, 0.021, tan2), (0.076, 1.200, 0.012, 0.016, tan2),
                                  (-0.20, 1.06, 0.030, 0.022, tan), (0.22, 0.98, 0.022, 0.030, tan), (0.27, 1.15, 0.016, 0.014, tan2), (-0.26, 1.18, 0.020, 0.016, tan)):
            d.ellipse([X(x - rx), Y(z + rz), X(x + rx), Y(z - rz)], fill=c)
        for sx in (-1, 1): dl.line([(X(sx * 0.013), Y(Z1)), (X(sx * 0.013), Y(Z0))], fill=255, width=1)       # button placket
        for z in (1.215, 1.145, 1.075, 1.005, 0.935):
            r = 0.0062; d.ellipse([X(-r), Y(z + r), X(r), Y(z - r)], fill=(176, 182, 190))
        pts = [(0.034, 1.170), (0.034, 1.118), (0.058, 1.102), (0.082, 1.118), (0.082, 1.170), (0.034, 1.170)]   # breast pocket
        dl.line([(X(x), Y(z)) for x, z in pts], fill=255, width=1)
    elif S.get("top_line"):
        dl.line([(X(0), Y(Z1)), (X(0), Y(1.10))], fill=255, width=1)
    a = T3._sdf_alpha(np.asarray(ln), px, rng)
    im.putalpha(Image.fromarray(a)); tmp = path + ".%d.tmp.png" % os.getpid(); im.save(tmp); os.replace(tmp, path)
    return rng


class Figure(T3.Actor):
    """a cast member built from SPECS[spec] (or a spec dict). `height` = soles to the top of the hair in scene units."""

    def __init__(self, name, spec, height=None, collection=None):
        S = dict(SPECS[spec]) if isinstance(spec, str) else dict(BASE, **spec)
        self.spec = S; self.spec_name = spec if isinstance(spec, str) else S.get("name", "custom")
        T3.Actor.__init__(self, name, T3.H_TOTAL, collection, joints=make_joints(S["sh_x"], S["hip_x"]))
        self.face_fn = CF.face_fn(S["face"]); self.default_expr = CF.FACES[S["face"]]["default"]
        self.parts = []                                       # (tag, object name, v0, v1, f0, f1): for the intersection checks
        os.makedirs(TEX, exist_ok=True)
        self.pack = None
        self._build()
        # scale: the built figure's own rest height (hair top) -> the wanted height
        self.h_model = max(float(np.max([v.co.z for v in o.data.vertices])) for o in (self.body, self.hair))
        self.height = float(height if height is not None else S["height"])
        self.scale = self.height / self.h_model; self.arm.scale = (self.scale,) * 3
        for nd in self.mat_top.node_tree.nodes:
            if nd.name == "inv_scale": nd.inputs[1].default_value = 1.0 / self.scale

    # ------------------------------------------------------------------------------------------------- geometry helpers
    def ab(self, z):
        a, b = T3._torso_ab(z); return a * self.spec["wt"], b * self.spec["dt"]

    def torso_y(self, x, z, front=True):
        a, b = self.ab(z); t = max(0.0, 1.0 - abs(x / a) ** T3.TORSO_P) ** (1.0 / T3.TORSO_P)
        return (-b if front else b) * t

    def _add(self, B, tag, part, mat, col, w, ow=1.0):
        v0 = B.nv; f0 = len(B.F); B.add(part, mat, col, w, ow=ow); self.parts.append((tag, B.name, v0, B.nv, f0, len(B.F)))

    # ------------------------------------------------------------------------------------------------------------ body
    def _build(self):
        S = self.spec; F = T3.mat_flat(); R = T3.HEAD_R * S["head"]; hc = np.array(T3.HEAD_C); self.R = R
        wt, dt = S["wt"], S["dt"]; shx, hpx = S["sh_x"], S["hip_x"]
        C_SKIN = lin(S["skin"]); C_TOP = lin(S["top_col"]); C_TR = lin(S["trouser"]); C_BELT = lin(S["belt"])
        e = bpy.data.objects.new(self.name + "_face_proj", None); self.coll.objects.link(e)
        e.parent = self.arm; e.parent_type = "BONE"; e.parent_bone = "head"
        e.matrix_parent_inverse = (self.restM["head"] @ Matrix.Translation((0, self.arm.data.bones["head"].length, 0))).inverted()
        e.location = T3.HEAD_C; e.rotation_mode = "QUATERNION"; self.face_proj = e
        self.mat_head = T3.mat_head(self.name + "_head", e, R, color=C_SKIN, face_path=self.face_fn(self.default_expr))
        # top texture
        ring = G.sring((0, 0, 0), 0.108 * dt, 0.159 * wt, G.Y3, -G.X3, 720, T3.TORSO_P)
        perim = float(np.linalg.norm(np.roll(ring, -1, 0) - ring, axis=1).sum())
        key = hashlib.md5(json.dumps([S["top"], S["top_col"], S.get("label"), S.get("top_line"), round(perim, 5), 4]).encode()).hexdigest()[:8]
        tp = os.path.join(TEX, "top_%s_%s.png" % (S["top"], key)); rng = top_texture(S, perim, tp)
        self.mat_top = T3.mat_tex(self.name + "_top", tp, sdf_range=rng, inv_scale=1.0)
        B = G.MeshBuilder(self.name + "_body"); A = lambda *a, **k: self._add(B, *a, **k)
        # ---- head, neck
        A("head", G.sellipsoid(hc, (R, R, R), n=48, k=30), self.mat_head, C_SKIN, {"head": 1})
        A("neck", G.sweep([(0, 0.005, 1.27), (0, 0.0, 1.36)], 0.034, 0.034, up=G.Y3, n=14, round0=False, round1=False), F, C_SKIN, T3.w_z(1.28, 1.35, "chest", "head"))
        # ---- torso
        n = 48
        rr = G.sring((0, 0, 0), 0.108 * dt, 0.159 * wt, G.Y3, -G.X3, n, T3.TORSO_P)
        sg = np.linalg.norm(np.roll(rr, -1, 0) - rr, axis=1); us = np.concatenate([[0], np.cumsum(sg)]) / sg.sum()
        zs = [0.862, 0.866, 0.872, 0.880, 0.890, 0.92, 0.95, 0.98, 1.02, 1.06, 1.10, 1.15, 1.20, 1.235, 1.255, 1.275, 1.292, 1.304, 1.312]
        rings = [G.sring((0, 0, z), self.ab(z)[1], self.ab(z)[0], G.Y3, -G.X3, n, T3.TORSO_P) for z in zs]
        vs = [(z - Z0) / (Z1 - Z0) for z in zs]
        A("torso", G.loft(np.array(rings), us=us, vs=vs), self.mat_top, C_TOP, T3.w_torso)
        if S["hem"] == "torn":                                 # the shirt tail hangs out under the belt and ends in a torn zigzag (the puppet's hem)
            pw_ = max(0.150 * wt, hpx + 0.071 * S["leg"] * 0.93); nt_ = 48; tl = []
            rt = G.sring((0, 0, 0), 0.107 * dt + 0.006, max(0.158 * wt, pw_) + 0.007, G.Y3, -G.X3, nt_, T3.TORSO_P)
            for j in range(nt_):
                c = rt[j]; o = G.nrm(np.array([c[0], c[1], 0.0])) * 0.006
                zb_ = 0.752 + 0.050 * abs(((j + 1.0) % 4) - 2.0) / 2.0 + 0.010 * math.sin(j * 1.7)
                tl.append([c - o + (0, 0, 0.836), c + o + (0, 0, 0.836), c + o * 1.6 + (0, 0, zb_), c - o * 0.4 + (0, 0, zb_)])
            A("tail", G.loft(np.array(tl), wrap=True), F, C_TOP, {"hips": 1})
        # ---- collar (Kong's: a band round the neck with two pointed flaps in front)
        if S["collar"]:
            cr = []; nc = 48
            def t_rad(a, z):
                aa, bb = self.ab(z); cx_, sy_ = abs(math.sin(a)), abs(math.cos(a))
                return 1.0 / ((cx_ / aa) ** T3.TORSO_P + (sy_ / bb) ** T3.TORSO_P) ** (1.0 / T3.TORSO_P)
            for j in range(nc):
                a = 2 * math.pi * j / nc; fa = math.degrees(abs((a % (2 * math.pi)) - math.pi))
                flap = 0.034 + 0.075 * math.exp(-((fa - 30) / 15.0) ** 2) - 0.020 * math.exp(-(fa / 6.0) ** 2)
                dirv = np.array([-math.sin(a), math.cos(a), 0.0])
                c0 = np.array([0, 0.002, 1.296]); r0_ = 1.0 / math.hypot(dirv[0] / 0.064, dirv[1] / 0.058)
                zb = 1.296 - flap; rb = max(t_rad(a, zb) + 0.011, r0_ * 1.15)
                cr.append([c0 + dirv * r0_ * 0.80 + np.array([0, 0, 0.030]), c0 + dirv * r0_ * 1.02 + np.array([0, 0, 0.036]),
                           np.array([0, 0, zb]) + dirv * rb, np.array([0, 0, zb + 0.006]) + dirv * (rb - 0.013)])
            A("collar", G.loft(np.array(cr), wrap=True), F, lin(S["collar_col"]) if S["collar_col"] else C_TOP, {"chest": 1})
        if S["tie"]:                                          # loose tie: knot under the collar, the blade lying on the shirt front, a little askew
            zt = np.array([1.262, 1.235, 1.19, 1.13, 1.07, 1.035, 1.005]); xt = np.interp(zt, [1.005, 1.262], [0.020, 0.0])
            path = [(float(x), self.torso_y(float(x), float(z)) - 0.0075, float(z)) for x, z in zip(xt, zt)]
            wd = np.array([0.015, 0.017, 0.022, 0.028, 0.033, 0.026, 0.004])
            A("tie", G.sweep(path, wd, 0.0055, up=(0, -1, 0), n=12, p=4.0, m=2, round0=False, round1=False), F, lin(S["tie"]), T3.w_torso, ow=0.75)
            A("tie", G.sellipsoid((0.0, self.torso_y(0, 1.268) - 0.010, 1.268), (0.021, 0.011, 0.019), n=14, k=8, p=3.0, q=3.0), F, lin(S["tie"]), {"chest": 1}, ow=0.75)
        # ---- arms
        ar = S["arm_r"]; long_ = S["sleeve"] == "long"; hk = S["hand_k"]
        C_HAND = T3.C_GEAR if S["hands"] == "glove" else C_SKIN
        def slv_c(sx, z): return (sx * (shx - 0.008 + (SH_Z - z) * 0.07), 0.0, z)
        for s, sx in (("L", 1), ("R", -1)):
            x = sx * shx
            # shoulder cap / short sleeve: a short tube round the upper arm (Kong's sleeve, slimmer)
            ln = 0.105 if long_ else 0.165; k0 = (ar + 0.012) / 0.057 if long_ else 0.80
            zz = np.linspace(SH_Z + 0.020, SH_Z - ln, 8)
            rad = np.interp(zz, [SH_Z - ln, SH_Z - 0.04, SH_Z + 0.020], [(ar + 0.003) if long_ else 0.063 * k0, 0.057 * k0, 0.054 * k0])
            A("sleeve." + s, G.sweep([slv_c(sx, z) for z in zz], rad, rad * 0.96, up=G.Y3, n=20, p=2.3, m=3, round1=not long_ and False), F, C_TOP, {"upper_arm." + s: 1})
            zz = np.concatenate([np.linspace(SH_Z, EL_Z + 0.07, 5), np.linspace(EL_Z + 0.055, EL_Z - 0.055, 9), np.linspace(EL_Z - 0.07, WR_Z, 5)])
            wa = T3.w_z(EL_Z - 0.05, EL_Z + 0.05, "forearm." + s, "upper_arm." + s)
            if long_:
                A("arm." + s, G.sweep([(x, 0, z) for z in zz], ar, ar, up=G.Y3, n=14, m=3), F, C_TOP, wa)
            else:
                A("arm." + s, G.sweep([(x, 0, z) for z in zz], 0.0215, 0.0215, up=G.Y3, n=14, m=3), F, C_SKIN, wa)
            hw = {"hand." + s: 1}
            if S["hands"] == "glove":
                A("hand." + s, G.sweep([(x, 0, WR_Z + 0.028), (x, 0, WR_Z - 0.012)], 0.040 * hk, 0.043 * hk, up=G.Y3, n=16, p=2.3, m=2), F, T3.C_GEAR, hw)
            elif long_:                                       # shirt cuff, then the bare wrist
                A("hand." + s, G.sweep([(x, 0, WR_Z + 0.034), (x, 0, WR_Z + 0.002)], ar + 0.004, ar + 0.005, up=G.Y3, n=16, p=2.3, m=2), F, C_TOP, hw)
                A("hand." + s, G.sweep([(x, 0, WR_Z + 0.010), (x, 0, WR_Z - 0.020)], 0.019, 0.019, up=G.Y3, n=12, m=2), F, C_SKIN, hw)
            A("hand." + s, G.sellipsoid((x, -0.004, 0.735), (0.027 * hk, 0.050 * hk, 0.047), n=20, k=12, p=2.6, q=2.6), F, C_HAND, hw)
            claw = S["hands"] == "claw"
            for fi, (fy, fr, fl) in enumerate(((-0.0375, 0.0128, 0.0), (-0.0125, 0.0132, -0.004), (0.0125, 0.0130, 0.0), (0.0365, 0.0118, 0.010))):
                zs_ = np.concatenate([[T3.FING_ZK + 0.016], np.linspace(T3.FING_ZK + 0.008, T3.FING_ZK - 0.008, 5), np.linspace(T3.FING_ZM + 0.008, T3.FING_ZM - 0.008, 5),
                                      [T3.FING_ZT + fl - (0.016 if claw else 0.0)]])
                rr_ = fr * hk * (np.interp(zs_, [zs_[-1], T3.FING_ZM, T3.FING_ZK], [0.34, 0.88, 1.0]) if claw else np.ones(len(zs_)))
                A("hand." + s, G.sweep([(x, (fy * (1.12 if claw else 1.0)) * hk - 0.004, z) for z in zs_], rr_, rr_, up=G.Y3, n=10, m=3), F, C_HAND, T3.w_fing(s))
            A("hand." + s, G.sweep(G.bezier2((x - sx * 0.008, -0.030 * hk, HAND_Z + 0.014), (x - sx * 0.014, -0.068 * hk, HAND_Z + 0.006), (x - sx * 0.026, -0.068 * hk, HAND_Z - 0.036), 6),
                                   0.0165 * hk, 0.0165 * hk, up=G.X3, n=12, m=3), F, C_HAND, hw)
        if S["flag"]:                                         # Thai flag patch on the character's right upper arm (the T3 texture)
            fp = os.path.join(T3.TEX, "flag_th_v3.png"); T3.flag_texture(fp); m_flag = T3.mat_tex(self.name + "_flag", fp)
            a0, a1 = math.radians(186), math.radians(276); zf0, zf1 = SH_Z - 0.175, SH_Z - 0.085; pr = []
            rs = lambda z: (ar + 0.003) if long_ else float(np.interp(z, [SH_Z - 0.165, SH_Z - 0.04], [0.063 * 0.80, 0.057 * 0.80]))
            cx = lambda z: -shx if long_ else slv_c(-1, z)[0]
            for a in np.linspace(a0, a1, 11):
                dv = np.array([math.cos(a), math.sin(a), 0.0])
                q0 = np.array([cx(zf0), 0, zf0]); q1 = np.array([cx(zf1), 0, zf1])
                pr.append([q0 + dv * (rs(zf0) - 0.010), q0 + dv * (rs(zf0) + 0.006), q1 + dv * (rs(zf1) + 0.006), q1 + dv * (rs(zf1) - 0.010)])
            pv, pf, puv = G.loft(np.array(pr))
            ang = np.arctan2(pv[:, 1], pv[:, 0] - np.array([cx(z) for z in pv[:, 2]])) % (2 * math.pi)
            fuv = np.stack([np.clip((ang - a0) / (a1 - a0), 0, 1), np.clip((pv[:, 2] - zf0) / (zf1 - zf0), 0, 1)], 1)
            puv = [tuple((float(fuv[i][0]), float(fuv[i][1])) for i in f) for f in pf]
            A("sleeve.R", (pv, pf, puv), m_flag, (1, 1, 1), {"upper_arm.R": 1}, ow=0.7)
        # ---- pelvis, legs, feet
        lk = S["leg"]; pw = max(0.150 * wt, hpx + 0.071 * lk * 0.93)
        A("pelvis", G.sellipsoid((0, 0, 0.800), (pw, 0.100 * dt, 0.105), n=32, k=14, p=2.8, q=2.5), F, C_TR, {"hips": 1})
        boot = S["feet"] == "boot"; bk = S["boot_k"]; zb = S["boot_top"]
        C_SHOE = T3.C_GEAR if boot else lin(S["shoe_col"]); C_SOLE = T3.C_DARK if boot else lin(S["sole_col"])
        for s, sx in (("L", 1), ("R", -1)):
            x = sx * hpx; z_end = 0.19 if boot else 0.082
            zz = np.concatenate([np.linspace(HIP_Z, KN_Z + 0.09, 6), np.linspace(KN_Z + 0.075, KN_Z - 0.075, 11), np.linspace(KN_Z - 0.09, z_end, 6)])
            rx = np.interp(zz, [0.19, KN_Z, HIP_Z], [0.060, 0.064, 0.071]) * lk; ry = np.interp(zz, [0.19, KN_Z, HIP_Z], [0.064, 0.068, 0.078]) * lk
            A("leg." + s, G.sweep([(x, 0, z) for z in zz], rx, ry, up=G.Y3, n=22, m=4), F, C_TR, T3.w_z(KN_Z - 0.07, KN_Z + 0.07, "shin." + s, "thigh." + s))
            if S["pouch"] and s == "R":
                A("leg." + s, G.sellipsoid((x + sx * 0.058 * lk, 0.004, 0.640), (0.022, 0.048, 0.060), n=18, k=10, p=3.5, q=3.5), F, T3.C_GEAR, {"thigh." + s: 1})
            if boot:
                zz = np.linspace(zb, 0.05, 9)
                A("foot." + s, G.sweep([(x, 0.006, z) for z in zz], np.interp(zz, [0.05, zb], [0.076, 0.078]) * bk, np.interp(zz, [0.05, zb], [0.084, 0.084]) * bk, up=G.Y3, n=22, m=3, round1=False),
                  F, C_SHOE, T3.w_z(0.07, 0.15, "foot." + s, "shin." + s))
                A("foot." + s, G.sweep([(x, 0.006, zb + 0.007), (x, 0.006, zb - 0.023)], 0.085 * bk, 0.091 * bk, up=G.Y3, n=22, p=2.2, m=2), F, C_SHOE, {"shin." + s: 1})
            hk_ = 1.0 if boot else 0.70                         # a low shoe: Kong's boot foot, flatter (the sole and its length stay: the solver's toe / heel pivots)
            ys = np.array([0.100, 0.080, 0.03, -0.04, -0.10, -0.16, -0.20, -0.225]); fr_ = []
            for yv in ys:
                wdt = float(np.interp(yv, [-0.225, -0.18, -0.07, 0.05, 0.100], [0.046, 0.074, 0.080, 0.074, 0.054])) * bk
                hgt = float(np.interp(yv, [-0.225, -0.17, -0.07, 0.02, 0.100], [0.036, 0.056, 0.070, 0.080, 0.056])) * hk_
                fr_.append(G.sring((x, yv, 0.026 + hgt), wdt, hgt, G.X3, G.Z3, 20, 2.7))
            A("foot." + s, G.loft(np.array(fr_)), F, C_SHOE, T3.w_toe(s))
            sr = [G.sring((x, yv, 0.017), float(np.interp(yv, [-0.235, -0.18, -0.07, 0.05, 0.110], [0.050, 0.082, 0.088, 0.082, 0.060])) * bk, 0.017, G.X3, G.Z3, 16, 3.4)
                  for yv in np.array([0.110, 0.08, 0.03, -0.04, -0.10, -0.16, -0.21, -0.235])]
            A("foot." + s, G.loft(np.array(sr)), F, C_SOLE, T3.w_toe(s))
        ba, bb = 0.158 * wt, 0.107 * dt; br = []
        ringb = G.sring((0, 0, 0.848), bb, ba, G.Y3, -G.X3, 44, T3.TORSO_P)
        for j in range(44):
            c = ringb[j]; o = G.nrm(np.array([c[0] / ba ** 2, c[1] / bb ** 2, 0])) * 0.010
            br.append([c - o + (0, 0, 0.022), c + o + (0, 0, 0.022), c + o + (0, 0, -0.022), c - o + (0, 0, -0.022)])
        A("belt", G.loft(np.array(br), wrap=True), F, C_BELT, {"hips": 1})
        if S["buckle"]:
            A("belt", G.sellipsoid((0.008, -(bb + 0.016), 0.848), (0.036, 0.009, 0.030), n=16, k=8, p=5, q=4), F, T3.C_GREY, {"hips": 1}, ow=0.8)
            A("belt", G.sellipsoid((0.008, -(bb + 0.024), 0.848), (0.016, 0.004, 0.011), n=14, k=6, p=5, q=4), F, C_BELT, {"hips": 1}, ow=0.3)
        if S["radio"]:                                        # Kong's radio, clipped to the chest on the character's left
            rx0, rz0 = 0.132 * wt, 1.192; ry0 = self.torso_y(rx0, rz0) - 0.016; cw = {"chest": 1}
            A("radio", G.sellipsoid((rx0, ry0, rz0), (0.030, 0.018, 0.052), n=18, k=10, p=4.5, q=4.5), F, T3.C_DARK, cw)
            A("radio", G.sweep([(rx0 + 0.016, ry0, rz0 + 0.046), (rx0 + 0.018, ry0 - 0.003, rz0 + 0.110)], 0.0075, 0.0075, up=G.Y3, n=10, m=2), F, T3.C_DARK, cw, ow=0.7)
            A("radio", G.sellipsoid((rx0 - 0.003, ry0 - 0.018, rz0 + 0.022), (0.017, 0.004, 0.011), n=12, k=6, p=5, q=4), F, T3.C_BLUE, cw, ow=0.3)
        if S["box"]:                                          # the delivery rider's box on his back
            A("box", G.sellipsoid((0, self.torso_y(0, 1.10, False) + 0.150, 1.10), (0.190, 0.150, 0.200), n=28, k=14, p=7.0, q=7.0), F, lin(S["box"]), {"chest": 1})
        self.body = self._skin(B.build(self.coll))
        self._hair()

    # ------------------------------------------------------------------------------------------------------------ hair
    def _hair(self):
        S = self.spec; F = T3.mat_flat(); R = self.R; hc = np.array(T3.HEAD_C); style = S["hair"]; C_H = lin(S["hair_col"])
        B = G.MeshBuilder(self.name + "_hair"); A = lambda *a, **k: self._add(B, *a, **k)
        n = 44; k = 14; rings = []
        cc = hc + np.array(T3.HAIR_C) * R; Rc = R * (T3.HAIR_R if style == "crest" else 1.085)
        for i in range(k + 1):
            f = i / k; rg = []
            for j in range(n):
                az = 2 * math.pi * j / n
                th = max(0.02, f) * math.radians(_hairline(style, az, -6.0 if style in ("crest", "swept") else 0.0))
                rg.append(cc + Rc * np.array([math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th)]))
            rings.append(rg)
        last = np.array(rings[-1]); rings.append((hc + (last - hc) * 0.84).tolist())
        capv, capf, capuv = G.loft(np.array(rings)); nr = len(rings)
        ring_ow = [1.0 - 1.3 * float(G.smooth01((i / k - 0.70) / 0.30)) for i in range(nr)]; ring_ow[-1] = -0.3
        A("hair", (capv, capf, capuv), F, C_H, {"head": 1}, ow=np.concatenate([np.repeat(ring_ow, n), [1.0, -0.3]]))
        if style == "crest":
            for nm, bpos, tip, wd, th, bulge in CREST:
                fr = nm.startswith("fr")
                base = hc + G.nrm(bpos) * R * (1.0 if fr else 0.97); tp = hc + np.array(tip) * R
                mid = (base + tp) / 2; out = G.nrm(mid - hc)
                ctrl = hc + out * max(np.linalg.norm(mid - hc) + R * bulge, R * (1.06 if fr else 1.10))
                if np.linalg.norm(tp - hc) < R * 1.035: tp = hc + G.nrm(tp - hc) * R * 1.035
                path = G.bezier2(base, ctrl, tp, 8); sv = np.linspace(0, 1, 8); prof = np.clip(1 - sv, 0.0, 1) ** 0.85 * 0.95 + 0.05
                A("hair", G.sweep(path, wd * R * 0.5 * prof, th * R * 0.5 * prof, up=out, n=12, round0=True, round1=True, m=2), F, C_H, {"hair." + nm: 1},
                  ow=(-0.35 if nm[:2] in ("fr", "sr", "sl") else 1.0))
        else:
            # smooth masses on the cap (rigid on the head): (centre, radii in head radii, tilt of the long axis about Y in deg, exponents)
            lobes = {
                "swept": [((-0.06, -0.36, 0.83), (0.92, 0.50, 0.34), -9.0, 2.4, 2.2),        # the roll over the forehead, higher on his left
                          ((0.52, -0.30, 0.88), (0.46, 0.44, 0.30), 18.0, 2.2, 2.2),        # the quiff's high end by the parting
                          ((0.0, 0.16, 0.66), (1.00, 0.96, 0.56), 0.0, 2.2, 2.2),           # crown and back
                          ((-0.93, 0.14, 0.30), (0.16, 0.52, 0.40), 4.0, 2.2, 2.2), ((0.93, 0.14, 0.30), (0.16, 0.52, 0.40), -4.0, 2.2, 2.2)],   # above the ears
                "short": [((0.0, -0.30, 0.86), (0.80, 0.46, 0.26), 0.0, 2.4, 2.2), ((0.0, 0.14, 0.66), (1.00, 0.96, 0.54), 0.0, 2.2, 2.2)],
                "bob": [((0.0, -0.34, 0.80), (0.86, 0.48, 0.28), 0.0, 2.6, 2.2), ((0.0, 0.16, 0.50), (1.06, 1.00, 0.72), 0.0, 2.3, 2.3),
                        ((-0.94, 0.12, -0.30), (0.24, 0.52, 0.62), 0.0, 2.4, 2.4), ((0.94, 0.12, -0.30), (0.24, 0.52, 0.62), 0.0, 2.4, 2.4),
                        ((0.0, 0.70, -0.36), (0.80, 0.42, 0.56), 0.0, 2.4, 2.4)],
            }[style]
            for c, rad, tilt, p, q in lobes:
                ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
                A("hair", G.sellipsoid(hc + np.array(c) * R, tuple(np.array(rad) * R), ax=np.array([ca, 0, sa]), ay=G.Y3, az=np.array([-sa, 0, ca]), n=28, k=14, p=p, q=q),
                  F, C_H, {"head": 1}, ow=0.8)
        self.hair = self._skin(B.build(self.coll)); self.hair.visible_shadow = False


# ------------------------------------------------------------------------------------------------------------------ poses
def neutral_pose(a, expr=None):
    """the sheet's stance for a cast member: feet under its own hips, arms hanging, its default face."""
    P = T3.rest_pose(); st = a.spec["stance"] if hasattr(a, "spec") else T3.STANCE_X
    P["footL"] = (st, 0.0, 0.0, T3.STANCE_YAW, 0.0); P["footR"] = (-st, 0.0, 0.0, -T3.STANCE_YAW, 0.0)
    P["armL"] = T3.arm_fk(-1, 8, 12, side=1); P["armR"] = T3.arm_fk(-1, 8, 12, side=-1)
    P["face"] = dict(expr=expr or getattr(a, "default_expr", "determined"), mouth=0, blink=0, gaze=(0.0, 0.0))
    return P


def pose_call(a):
    """S17: the young worker shouts 'พี่ก้อง!' and waves: right arm up and out, left arm pointing down at the door."""
    P = neutral_pose(a, "call"); P["face"]["mouth"] = 3
    P["armR"] = T3.arm_fk(22, 128, 24, side=-1); P["armL"] = T3.arm_fk(30, 42, 8, side=1)
    P["fingR"] = (4.0, 6.0); P["fingL"] = (30.0, 40.0)
    P["chest"] = (-3.0, 0.0, -3.0); P["head"] = (-5.0, 0.0, 0.0); P["shrugR"] = 0.025
    return P


def pose_scared(a):
    """S21-S23: leaning back from the bite, forearms up as a guard."""
    P = neutral_pose(a, "scared"); P["face"]["mouth"] = 3
    P["hips"] = (0.0, 0.03, -0.02, -8.0, 0.0, 0.0); P["chest"] = (-6.0, 0.0, 0.0); P["head"] = (-8.0, 0.0, 4.0)
    P["armR"] = T3.arm_fk(18, 26, 104, side=-1); P["armL"] = T3.arm_fk(26, 32, 96, side=1); P["fingR"] = (6.0, 8.0); P["fingL"] = (6.0, 8.0)
    return P


def pose_lunge(a, expr="bite"):
    """S21: the driver's lunge: a long step, body pitched forward, both clawed hands reaching."""
    P = neutral_pose(a, expr); st = a.spec["stance"]
    P["hips"] = (0.0, -0.10, -0.075, 15.0, 0.0, 0.0); P["spine"] = (9.0, 0.0, 0.0); P["chest"] = (7.0, 0.0, 0.0); P["neck"] = (-8.0, 0.0, 0.0); P["head"] = (-14.0, 0.0, 5.0)
    P["footL"] = (st, -0.34, 0.0, 8.0, 0.0); P["footR"] = (-st, 0.30, 0.0, -14.0, 24.0)
    P["armR"] = T3.arm_fk(72, 16, 34, side=-1); P["armL"] = T3.arm_fk(98, 12, 22, side=1)
    P["fingR"] = (38.0, 52.0); P["fingL"] = (38.0, 52.0)
    return P


def pose_slumped(a):
    """S18 / S20 as a standing proof of the slack state: head hanging forward and to one side, shoulders dropped."""
    P = neutral_pose(a, "slack")
    P["spine"] = (5.0, 0.0, 0.0); P["chest"] = (6.0, 0.0, -2.0); P["neck"] = (10.0, 0.0, 3.0); P["head"] = (10.0, 0.0, 7.0); P["shrugL"] = -0.012; P["shrugR"] = -0.012
    return P


ACTION = {"crew": pose_call, "driver": pose_lunge}
