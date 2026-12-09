"""shade9.py -- LOOK TEST v2: light, shadow and dimension painted onto the flat paper puppets.  OFF until install().

Switch:  environment DZ09_LOOK2=1 (read at the end of v10/film/stage.py, which both the hook and the episode use), or
         import shade9; shade9.install()  after stage8 is importable.  Without it nothing in this file runs.

The puppet stays what it is: flat cards, the bold black outline, the same drawings.  Per layer, on the rastered sprite:
  1. cel shadow     a hard-edged shadow side on head, torso, limbs, pack and props, from a pseudo-volume (head = sphere,
                    hair = a cap on that sphere, the rest = the silhouette inflated by the layer's own radius), on the
                    side away from the shot's key light; cool and never darker than SH (ink lines stay readable on it)
  2. core gradient  a soft fall-off toward the shadow side inside the lit part (GRAD), so forms read round
  3. occlusion      a soft shadow cast by every layer onto the layers behind it: hair on the forehead, chin on the neck
                    and chest, near arm and props on the torso, torso on the legs, near leg on the far leg (AO)
  4. far limbs      the far arm / far leg a step darker and cooler (FAR)
  5. rim light      a band just inside the outline on the side facing the back light, in that light's colour, written
                    to a second sprite and ADDED as emission (so it can be brighter than the paint: blue night, red
                    tail lights, white headlights); strongest on the figure's outer silhouette
  6. contact        the stage's own contact decal, a tighter and darker core under the feet (CONTACT)
The face layer (eyes, brows, mouth) is never shaded, so features stay crisp ink on a light head.

Light per actor and frame (`light_for`): key = the actor's shadow light (the shot's dominant light, `Stage.shadows`)
or the strongest light; rim = the strongest light behind the card, else a cool night rim opposite the key.  Directions
are taken in the card's plane (the card faces the camera, so a turning character keeps its shading side).  Every
choice is continuous (weighted means, smooth thresholds; steps of 1 / 2 degrees), so the shading never jumps between
frames, and a frame stays a pure function of its own state (resumable renders).  A shot can fix it:
    shade9.set_light("kong", key_az=150, rim_az=20, rim_col=(1.0, 0.25, 0.2))      # None = every actor;  clear_lights()
    key_az / rim_az: degrees in the picture, 0 = from screen-right, 90 = from above, 180 = from screen-left.

Pure-Python part (no bpy): shade_layers(), compose() -- used by look2/turnaround.py.
"""
import os, sys, math, json, hashlib
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if os.path.join(PROJ, "v8", "cast") not in sys.path:
    sys.path.append(os.path.join(PROJ, "v8", "cast"))
import draw8 as D
import raster8
import views9

VERSION = 8
LOOK = dict(
    T0=0.22, SOFT=0.03,                      # cel terminator (n.L) and its softness
    SH=(0.50, 0.56, 0.80), SH_HEAD=0.80, HEAD_K=0.50, FACE_KEEP=0.65, RED_T=0.62,     # shadow multiplier (cool); share of it on the head
    GRAD=0.10,                               # core-to-edge gradient inside the lit part
    # the head stays a light, neutral ball (v3): a thin soft crescent at the edge away from the key, never across the face
    SH_HEAD_COL=(0.80, 0.82, 0.87), HEAD_RING=(0.60, 0.92), FACE_ZONE=(0.26, 0.46), GRAD_HEAD=0.03, AO_HEAD=0.35, AO_HEAD_COL=(0.62, 0.64, 0.70),
    PALE=0.85, PALE_DEPTH=0.80,              # pale paint (white shirt, skin, bands): the shadow is a neutral cool grey, a little lighter
    RIM_DARK2=0.10, RIM_LEG=0.30, RIM_FRONT=0.07,   # rim on dark paint other than hair / pack; share on legs; no rim within this distance (D) of a layer in front
    AO=0.60, AO_COL=(0.44, 0.48, 0.62), AO_OFF=0.055, AO_DOWN=0.055, AO_BLUR=0.032,   # cast / occlusion shadows (D)
    FAR=(0.80, 0.83, 0.93),                  # far arm / far leg
    RIM=0.62, RIM_D1=0.080, RIM_INNER=0.20, RIM_INNER_HAIR=0.08,  # emission at exposure 1; band depth from the silhouette (D); share on inner edges
    RIM_DARK=0.20,                           # share of the rim that black paint (hair, vest) takes
    KEY_K=0.72,                              # how far the key sits to the side (0 = frontal, 1 = grazing)
    CONTACT=1.0,                             # the tighter contact core under the feet (0 = the stage's decal only)
)
COOL_RIM = (0.50, 0.68, 1.0)
DEFAULT_LIGHT = dict(key_az=135.0, key_k=LOOK["KEY_K"], rim_az=20.0, rim_wrap=0.0, rim_col=COOL_RIM, rim_amt=1.0)
OVERRIDE = {}
SKIP_LIGHTS = ("look_fill", "fill_", "pov_", "spark", "radio", "beacon")
INSTALLED = False


def set_light(actor=None, **kw):
    """fix the painted light of one actor (its Actor8 name) or of all (None) for the following frames."""
    OVERRIDE[actor] = dict(kw)


def clear_lights():
    OVERRIDE.clear()


# ====================================================================================================== 2D shading
def _ss(a, b, x):
    t = np.clip((x - a) / max(b - a, 1e-6), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _phone_in(fig):
    for k, v in fig.get("pose", {}).items():
        if k.startswith("prop_") and (v == "phone" or (isinstance(v, dict) and v.get("type") == "phone")):
            return True
    return False


def shade_layers(fig, canvas, ppd, layers, light=None, look=None):
    """layers: {name: dict(rgba=uint8 HxWx4 crop, box=(x0, y0, x1, y1) in D, z, kind)} -> {name: (rgba uint8, rim uint8 HxWx3)}"""
    K = dict(LOOK, **(look or {}))
    Lt = dict(DEFAULT_LIGHT, **(light or {}))
    rounds = {L["name"]: L["round"] for L in fig["layers"]}
    hc = fig["anchors"]["head"]
    top = 0.5 + fig["spec"]["hair"].get("top", 0.2)
    az = math.radians(Lt["key_az"]); kk = max(0.0, min(0.95, Lt["key_k"]))
    L3b = (kk * math.cos(az), kk * math.sin(az), math.sqrt(1.0 - kk * kk))         # x right, y up, z to the viewer
    kh = min(kk, K["HEAD_K"])                                                      # the head: a thinner shadow side, the face stays light
    fcen = None
    fc = layers.get("face")
    if fc is not None and fc["rgba"][..., 3].any():                                # features on the shadow side (profile turned away
        ys_, xs_ = np.nonzero(fc["rgba"][..., 3] > 40)                             # from the key): the shadow thins to a sliver
        fx = fc["box"][0] + xs_.mean() / ppd - hc[0]; fy = -(fc["box"][1] + ys_.mean() / ppd - hc[1])
        fcen = (fc["box"][0] + xs_.mean() / ppd, fc["box"][1] + ys_.mean() / ppd)
        away = -(fx * math.cos(az) + fy * math.sin(az)) / 0.22
        kh *= 1.0 - K["FACE_KEEP"] * max(0.0, min(1.0, away))
    L3h = (kh * math.cos(az), kh * math.sin(az), math.sqrt(1.0 - kh * kh))
    L3 = L3b
    raz = math.radians(Lt["rim_az"]); R2 = (math.cos(raz), -math.sin(raz))         # image coords (y down)
    no_prop = _phone_in(fig)
    # ---- low-resolution canvas alphas (occlusion, outer silhouette)
    q = min(1.0, 110.0 / ppd); ppl = ppd * q
    Wl = int(math.ceil((canvas[2] - canvas[0]) * ppl)) + 2; Hl = int(math.ceil((canvas[3] - canvas[1]) * ppl)) + 2
    low, pos = {}, {}
    for nm, Ly in layers.items():
        a = Ly["rgba"][..., 3].astype(np.float32) / 255.0
        h, w = a.shape
        wl, hl = max(1, int(round(w * q))), max(1, int(round(h * q)))
        x0 = int(round((Ly["box"][0] - canvas[0]) * ppl)); y0 = int(round((Ly["box"][1] - canvas[1]) * ppl))
        x0 = max(0, min(Wl - wl, x0)); y0 = max(0, min(Hl - hl, y0))
        full = np.zeros((Hl, Wl), np.float32)
        full[y0:y0 + hl, x0:x0 + wl] = cv2.resize(a, (wl, hl), interpolation=cv2.INTER_AREA)
        low[nm] = full; pos[nm] = (x0, y0, wl, hl)
    union = np.zeros((Hl, Wl), np.float32)
    for f_ in low.values():
        union = np.maximum(union, f_)
    d_un = cv2.distanceTransform((union > 0.5).astype(np.uint8), cv2.DIST_L2, 3) / ppl          # D inside the whole figure
    sx = -L3[0] * K["AO_OFF"] * ppl; sy = (L3[1] * K["AO_OFF"] * 0.6 + K["AO_DOWN"]) * ppl
    M = np.float32([[1, 0, sx], [0, 1, sy]])
    out = {}
    for nm, Ly in layers.items():
        rgba = Ly["rgba"]
        h, w = rgba.shape[:2]
        kind = Ly["kind"]
        if kind == "face" or (kind == "prop" and no_prop):
            out[nm] = (rgba, np.zeros((h, w, 3), np.uint8))
            continue
        a = rgba[..., 3].astype(np.float32) / 255.0
        c = rgba[..., :3].astype(np.float32) / 255.0
        x0p = (Ly["box"][0] - canvas[0]) * ppd; y0p = (Ly["box"][1] - canvas[1]) * ppd
        d_in = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)
        # ---- pseudo normal
        if kind in ("head", "hair"):
            r = (0.5 if kind == "head" else top + 0.16) * ppd
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            nx = (xx + x0p - (hc[0] - canvas[0]) * ppd) / r
            ny = -(yy + y0p - (hc[1] - canvas[1]) * ppd) / r
            rr = np.sqrt(nx * nx + ny * ny)
            sc_ = np.minimum(1.0, 0.985 / np.maximum(rr, 1e-6))
            nx *= sc_; ny *= sc_
            nz = np.sqrt(np.maximum(1.0 - nx * nx - ny * ny, 1e-4))
        else:
            r = max(2.0, rounds.get(nm, 0.2) * ppd)
            t = np.clip(d_in / r, 0, 1)
            hgt = r * np.sqrt(np.clip(1.0 - (1.0 - t) ** 2, 0, 1))
            k = max(1, int(round(r * 0.10))) * 2 + 1
            hgt = cv2.GaussianBlur(hgt, (k, k), 0)
            gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8.0
            gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8.0
            n_ = np.sqrt(gx * gx + gy * gy + 1.0)
            nx, ny, nz = -gx / n_, gy / n_, 1.0 / n_
        L3 = L3h if kind in ("head", "hair") else L3b
        dif = nx * L3[0] + ny * L3[1] + nz * L3[2]
        sh = 1.0 - _ss(K["T0"] - K["SOFT"], K["T0"] + K["SOFT"], dif)
        sh = cv2.GaussianBlur(sh, (0, 0), max(0.6, 0.006 * ppd))
        if kind == "head":
            sh = sh * _ss(K["HEAD_RING"][0], K["HEAD_RING"][1], rr)
            if fcen is not None:
                dfc = np.sqrt((xx + x0p - (fcen[0] - canvas[0]) * ppd) ** 2 + (yy + y0p - (fcen[1] - canvas[1]) * ppd) ** 2) / ppd
                sh = sh * _ss(K["FACE_ZONE"][0], K["FACE_ZONE"][1], dfc)
            mul = 1.0 - sh[..., None] * (1.0 - np.float32(K["SH_HEAD_COL"]))
            grad = K["GRAD_HEAD"]
        else:
            mul = 1.0 - sh[..., None] * (1.0 - np.float32(K["SH"]))
            grad = K["GRAD"]
        lam = np.clip((dif - K["T0"]) / (1.0 - K["T0"]), 0, 1)
        mul *= (1.0 - grad * (1.0 - lam) * (1.0 - sh))[..., None]
        # ---- occlusion by the layers in front
        occ_src = None
        for m2, L2 in layers.items():
            if L2["z"] > Ly["z"] + 1e-6 and L2["kind"] != "face" and m2 != nm:
                wgt = 0.6 if L2["kind"] == "prop" else 1.0
                occ_src = low[m2] * wgt if occ_src is None else np.maximum(occ_src, low[m2] * wgt)
        if occ_src is not None:
            oc = cv2.warpAffine(occ_src, M, (Wl, Hl), flags=cv2.INTER_LINEAR, borderValue=0)
            oc = cv2.GaussianBlur(oc, (0, 0), max(0.8, K["AO_BLUR"] * ppl))
            x0, y0, wl, hl = pos[nm]
            oc = cv2.resize(oc[y0:y0 + hl, x0:x0 + wl], (w, h), interpolation=cv2.INTER_LINEAR)
            ao_k, ao_c = (K["AO_HEAD"], K["AO_HEAD_COL"]) if kind == "head" else (K["AO"], K["AO_COL"])
            mul *= 1.0 - (np.clip(oc * 1.25, 0, 1) * ao_k)[..., None] * (1.0 - np.float32(ao_c))
        # ---- far limb
        if nm[:4] in ("arm_", "leg_"):
            oth = nm[:4] + ("L" if nm[4:] == "R" else "R")
            if oth in layers and layers[oth]["z"] - Ly["z"] >= 0.5:
                mul *= np.float32(K["FAR"])
        # pale paint: the shadow loses its blue (a white shirt in shadow is a cool grey, a face is never blue-grey)
        pale = (_ss(0.55, 0.80, c.min(-1)) * K["PALE"])[..., None]
        gm = (1.0 - K["PALE_DEPTH"] * (1.0 - (0.30 * mul[..., 0] + 0.59 * mul[..., 1] + 0.11 * mul[..., 2])))[..., None]
        mul = mul * (1.0 - pale) + (gm + (1.0 - gm) * np.float32((-0.03, -0.01, 0.04))) * pale
        # saturated reds (blood, the driver's tie, the flag's red) keep their hue in shadow: a neutral multiplier there
        red = np.clip(((c[..., 0] - np.maximum(c[..., 1], c[..., 2])) / (c[..., 0] + 1e-4) - K["RED_T"]) / 0.15, 0, 1) * _ss(0.20, 0.35, c[..., 0])
        neu = 0.5 * (mul.mean(-1) + mul.max(-1))
        mul = mul * (1.0 - red[..., None]) + (neu * red)[..., None]
        cs = np.clip(c * mul, 0, 1)
        # ---- rim (emission sprite)
        mx = c.max(-1)
        inkw = _ss(15 / 255.0, 26 / 255.0, mx)
        d1 = K["RIM_D1"] * ppd
        band = _ss(0.5, 2.0, d_in) * (1.0 - _ss(d1 - 1.5, d1 + 1.5, d_in))
        dsm = cv2.GaussianBlur(d_in, (0, 0), max(1.0, 0.02 * ppd))
        gx = cv2.Sobel(dsm, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(dsm, cv2.CV_32F, 0, 1, ksize=3)
        gn = np.sqrt(gx * gx + gy * gy) + 1e-6
        facing_ = (-gx * R2[0] - gy * R2[1]) / gn
        dirw = np.maximum(_ss(0.05, 0.60, facing_), Lt["rim_wrap"])
        x0, y0, wl, hl = pos[nm]
        outer = 1.0 - _ss(0.11, 0.20, cv2.resize(d_un[y0:y0 + hl, x0:x0 + wl], (w, h), interpolation=cv2.INTER_LINEAR))
        inner = K["RIM_INNER_HAIR"] if kind == "hair" else K["RIM_INNER"]
        wgt = inner + (1.0 - inner) * outer
        lum = np.clip(0.3 * c[..., 0] + 0.6 * c[..., 1] + 0.1 * c[..., 2], 0, 1)
        if kind in ("hair", "pack"):
            dk = K["RIM_DARK"] + (1.0 - K["RIM_DARK"]) * np.sqrt(lum)
        else:                                                                      # trousers, boots, gloves, the vest: a hint only
            dk = K["RIM_DARK2"] + (1.0 - K["RIM_DARK2"]) * _ss(0.15, 0.70, lum)
        rim = band * dirw * wgt * inkw * dk * a * Lt["rim_amt"]
        if nm[:4] == "leg_":
            rim *= K["RIM_LEG"]
        if occ_src is not None:                                                    # no rim beside a layer in front (the head's edge under the hair)
            kr = max(1, int(round(K["RIM_FRONT"] * ppl)))
            fr = cv2.dilate(occ_src, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * kr + 1, 2 * kr + 1)))
            fr = cv2.GaussianBlur(fr, (0, 0), max(0.8, 0.02 * ppl))
            rim *= 1.0 - np.clip(cv2.resize(fr[y0:y0 + hl, x0:x0 + wl], (w, h), interpolation=cv2.INTER_LINEAR), 0, 1)
        rim = cv2.GaussianBlur(rim, (0, 0), max(0.5, 0.004 * ppd))
        rim3 = np.clip(rim[..., None] * np.float32(Lt["rim_col"]), 0, 1)
        o8 = np.empty_like(rgba)
        o8[..., :3] = (cs * 255.0 + 0.5).astype(np.uint8); o8[..., 3] = rgba[..., 3]
        out[nm] = (o8, (rim3 * 255.0 + 0.5).astype(np.uint8))
    return out


def light_key(Lt):
    Lt = dict(DEFAULT_LIGHT, **Lt)
    return (round(Lt["key_az"], 1), round(Lt["key_k"], 2), round(Lt["rim_az"], 1), round(Lt["rim_wrap"], 2),
            tuple(round(c, 2) for c in Lt["rim_col"]), round(Lt["rim_amt"], 2))


def shade_cached(fig, canvas, ppd, infos, light):
    """infos = raster8.layer_pngs() result -> {name: (shaded colour png, rim png)} in the raster cache."""
    names = sorted(infos)
    sig = json.dumps([VERSION, sorted(LOOK.items()), light_key(light), ppd, [round(v, 4) for v in canvas], [round(v, 4) for v in fig["anchors"]["head"]],
                      fig["spec"]["hair"].get("top"), _phone_in(fig),
                      [(n, os.path.basename(infos[n]["color"]), infos[n]["z"], infos[n]["kind"], [round(v, 4) for v in infos[n]["box"]]) for n in names]], default=str)
    key = hashlib.sha1(sig.encode()).hexdigest()[:20]
    res = {n: (os.path.join(raster8.CACHE, "%s_%s_s.png" % (key, n)), os.path.join(raster8.CACHE, "%s_%s_r.png" % (key, n))) for n in names}
    if all(os.path.exists(p) for pr in res.values() for p in pr):
        return res
    layers = {n: dict(rgba=np.asarray(Image.open(infos[n]["color"]).convert("RGBA")), box=infos[n]["box"], z=infos[n]["z"], kind=infos[n]["kind"]) for n in names}
    sh = shade_layers(fig, canvas, ppd, layers, light)
    for n in names:
        for arr, p, mode in ((sh[n][0], res[n][0], "RGBA"), (sh[n][1], res[n][1], "RGB")):
            tmp = p + ".%d.tmp.png" % os.getpid()
            Image.fromarray(arr, mode).save(tmp)
            os.replace(tmp, p)
    return res


def compose(spec, pose, ppd=120, light=None, bg=(138, 141, 146), tint=(1.0, 1.0, 1.0), rim_gain=1.0, shaded=True, contact=True, look=None):
    """a flat 2D proof of one drawing (no Blender): layers shaded, stacked, rim added -> (RGB uint8, canvas, fig)."""
    fig = D.build(spec, dict(pose))
    cv = D.canvas_for(fig["spec"])
    infos = raster8.layer_pngs(fig, cv, ppd, os.path.join(raster8.CACHE, "..", "layers"), "proof")
    layers = {n: dict(rgba=np.asarray(Image.open(i["color"]).convert("RGBA")), box=i["box"], z=i["z"], kind=i["kind"]) for n, i in infos.items()}
    W = int(round((cv[2] - cv[0]) * ppd)); H = int(round((cv[3] - cv[1]) * ppd))
    img = np.empty((H, W, 3), np.float32); img[:] = np.float32(bg) / 255.0
    if contact:
        fx = [p[0] for p in (fig["anchors"].get("foot_R"), fig["anchors"].get("foot_L")) if p]
        cx = (sum(fx) / len(fx) - cv[0]) * ppd if fx else W / 2
        wd = ((max(fx) - min(fx)) if fx else 0.5) + 1.1
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = np.sqrt(((xx - cx) / (wd * 0.5 * ppd)) ** 2 + ((yy - (0.0 - cv[1]) * ppd) / (0.11 * ppd)) ** 2)
        img *= (1.0 - 0.55 * (1.0 - _ss(0.0, 1.0, rr)) * (1.0 if shaded else 0.6))[..., None]
    sh = shade_layers(fig, cv, ppd, layers, light, look) if shaded else {n: (L["rgba"], None) for n, L in layers.items()}
    for n in sorted(layers, key=lambda n: layers[n]["z"]):
        c8, r8 = sh[n]
        x0 = int(round((layers[n]["box"][0] - cv[0]) * ppd)); y0 = int(round((layers[n]["box"][1] - cv[1]) * ppd))
        h, w = c8.shape[:2]
        a = c8[..., 3:4].astype(np.float32) / 255.0
        col = c8[..., :3].astype(np.float32) / 255.0 * np.float32(tint)
        if r8 is not None:
            col = col + r8.astype(np.float32) / 255.0 * rim_gain
        img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - a) + col * a
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), cv, fig


# ====================================================================================================== bpy side
def _s1(a, b, x):
    t = max(0.0, min(1.0, (x - a) / max(b - a, 1e-6)))
    return t * t * (3.0 - 2.0 * t)


# a shot keeps its approved drawing where the anatomical rule would lose a picture element (pose keys added per actor).
# S10: Kong faces screen-left, so the raised phone arm is his LEFT arm; the big flag on that forearm is the approved
# picture, so this one shot draws the flag by the old label rule (near arm), not on the far arm.  Never on both.
SHOT_POSE = {"S10": {"kong": {"_label_sides": True}}}


def light_for(a):
    """the painted light of Actor8 `a` from the scene: dict(key_az, key_k, rim_az, rim_wrap, rim_col, rim_amt)."""
    ov = OVERRIDE.get(a.name, OVERRIDE.get(None))
    if ov is not None:
        return dict(DEFAULT_LIGHT, **ov)
    import bpy
    from mathutils import Vector
    p = Vector(a.root.location) + Vector((0, 0, 0.62 * a.height))
    ang = math.radians(a.facing) + a.pivot.rotation_euler[2]
    X = Vector((math.cos(ang), math.sin(ang), 0.0)); N = Vector((math.sin(ang), -math.cos(ang), 0.0))
    cand = []
    sl = a.shadow_light
    try:
        if sl is not None: sl.name
    except ReferenceError:
        sl = None
    for ob in bpy.data.objects:
        if ob.type != "LIGHT" or ob.hide_render or ob.name.startswith(SKIP_LIGHTS):
            continue
        d = ob.data
        mw = ob.matrix_world
        if d.type == "SUN":
            v = -(mw.to_3x3() @ Vector((0, 0, -1))); e = d.energy
        else:
            v = (mw.translation if ob.parent else Vector(ob.location)) - p
            e = d.energy / (4 * math.pi * max(v.length_squared, 0.25)) * 0.05
            if d.type == "SPOT":
                ch = math.cos(d.spot_size / 2)
                e *= _s1(ch - 0.04, ch + 0.04, (-v).normalized().dot(mw.to_3x3() @ Vector((0, 0, -1))))
        if e <= 0 or v.length < 1e-6:
            continue
        vn = v.normalized()
        cand.append((e, ob, vn.dot(X), vn.z, vn.dot(N)))
    Lt = dict(DEFAULT_LIGHT)
    if not cand:
        return Lt
    # v3: every choice below is CONTINUOUS in the positions of the actor, the camera and the lights (no pick of one lamp
    # over another, no threshold, steps of 1 / 2 degrees only), so the painted light never jumps between two frames.
    key = next((c for c in cand if c[1] == sl), None)
    if key is not None:
        lx, lz, ke = key[2], key[3], key[0]
    else:                                                                # no shadow light: the lamps' weighted mean direction
        ws = sum(c[0] ** 2 for c in cand)
        lx = sum(c[0] ** 2 * c[2] for c in cand) / ws; lz = sum(c[0] ** 2 * c[3] for c in cand) / ws; ke = sum(c[0] ** 3 for c in cand) / ws
    lz *= 0.6
    lx = math.tanh(lx / 0.15) * max(abs(lx), 0.58 * abs(lz))             # a lamp overhead still shades from its side
    d0 = math.radians(DEFAULT_LIGHT["key_az"])
    lx += 0.04 * math.cos(d0); lz += 0.04 * math.sin(d0)                 # never undefined
    Lt["key_az"] = float(round(math.degrees(math.atan2(lz, lx)))) % 360.0
    fb = (-math.cos(math.radians(Lt["key_az"])), 0.4)                    # no light behind: a cool night rim opposite the key
    fn = math.hypot(fb[0], fb[1]); fb = (fb[0] / fn, fb[1] / fn)
    wb = [(c[0] * _s1(0.10, 0.45, -c[4]), c) for c in cand]              # how much each lamp is a back light
    B = sum(w for w, _ in wb)
    b = _s1(0.06, 0.22, B / max(ke, 1e-9))
    rx, rz, col, wrap = fb[0], fb[1], COOL_RIM, 0.0
    if B > 0 and b > 0:
        bx = sum(w * c[2] for w, c in wb) / B; bz = sum(w * c[3] for w, c in wb) / B
        up = 1.0 - _s1(0.20, 0.50, math.hypot(bx, bz))                   # straight behind: a top / back light with a faint wrap
        vx, vz = bx * (1.0 - up), bz * (1.0 - up) + up
        vn = math.hypot(vx, vz) or 1.0
        rx = b * vx / vn + (1.0 - b) * fb[0]; rz = b * vz / vn + (1.0 - b) * fb[1]
        cb = [sum(w * c[1].data.color[k] for w, c in wb) / B for k in range(3)]
        mxc = max(max(cb), 1e-3)
        col = tuple(COOL_RIM[k] * (1.0 - b) + (cb[k] / mxc * 0.8 + 0.2) * b for k in range(3))
        wrap = 0.12 * up * b
    if math.hypot(rx, rz) < 1e-3:
        rx, rz = fb
    Lt["rim_az"] = round(math.degrees(math.atan2(rz, rx)) / 2.0) * 2.0 % 360.0
    Lt["rim_wrap"] = round(wrap, 2)
    Lt["rim_col"] = tuple(round(c * 32) / 32.0 for c in col)
    Lt["rim_amt"] = round(0.7 + 0.3 * b, 2)
    return Lt


def _apply(m, cpath, rpath, S8):
    import bpy
    nt = m.node_tree; N = nt.nodes
    N["col"].image = S8._img(cpath)
    if "l2_rim" not in N:
        out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
        src = out.inputs[0].links[0].from_socket
        uv = next((n for n in N if n.type == "UVMAP"), None)
        tc = N.new("ShaderNodeTexImage"); tc.name = "l2_rim"; tc.interpolation = "Linear"; tc.extension = "CLIP"
        if uv: nt.links.new(uv.outputs[0], tc.inputs[0])
        em = N.new("ShaderNodeEmission"); em.name = "l2_em"
        nt.links.new(tc.outputs["Color"], em.inputs["Color"])
        ad = N.new("ShaderNodeAddShader"); ad.name = "l2_add"
        nt.links.new(src, ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs[0])
    N["l2_rim"].image = S8._img(rpath)
    N["l2_em"].inputs["Strength"].default_value = LOOK["RIM"] / max(S8.FLAT["EXPO"], 1e-3)


def refresh(a, force=False):
    """(re)paint Actor8 `a` for its current light; cheap when nothing changed."""
    import stage8 as S8
    if not getattr(a, "layers", None) or a.fig is None:
        return
    Lt = light_for(a)
    key = (light_key(Lt), id(a.layers))
    if not force and getattr(a, "_l2_key", None) == key:
        return
    import bpy
    res = shade_cached(a.fig, D.canvas_for(a.spec), a.ppd, a.layers, Lt)
    for nm in a.layers:
        m = bpy.data.materials.get("%s_%s_m" % (a.name, nm))
        if m is not None and nm in res:
            _apply(m, res[nm][0], res[nm][1], S8)
    a._l2_key = key; a._l2_light = Lt
    _contact(a)


def _contact_material():
    import bpy
    m = bpy.data.materials.get("dz9_contact2")
    if m:
        return m
    m = bpy.data.materials.new("dz9_contact2"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links.new
    out = N.new("ShaderNodeOutputMaterial"); tc = N.new("ShaderNodeTexCoord")
    vm = N.new("ShaderNodeVectorMath"); vm.operation = "SUBTRACT"; L(tc.outputs["Generated"], vm.inputs[0]); vm.inputs[1].default_value = (0.5, 0.5, 0.5)
    mu = N.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"; L(vm.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = (2, 2, 0)
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L(mu.outputs[0], ln.inputs[0])
    rp = N.new("ShaderNodeValToRGB"); L(ln.outputs["Value"], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position = 0.25; e[0].color = (0.80, 0.80, 0.80, 1); e[1].position = 1.0; e[1].color = (0, 0, 0, 1)
    rp.color_ramp.interpolation = "EASE"
    tr = N.new("ShaderNodeBsdfTransparent"); df = N.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0, 0, 0, 1)
    mx = N.new("ShaderNodeMixShader"); L(rp.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(df.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0])
    return m


def _contact(a):
    """a tighter, darker core inside the stage's soft contact decal: the feet sit ON the ground."""
    if not LOOK["CONTACT"] or a.contact is None or a.fig is None:
        return
    import bpy
    c2 = getattr(a, "_l2_contact", None)
    if c2 is None:
        me = a.contact.data.copy()
        c2 = bpy.data.objects.new(a.name + "_contact2", me)
        for cl in a.contact.users_collection:
            cl.objects.link(c2)
        me.materials.clear(); me.materials.append(_contact_material())
        c2.parent = a.root; c2.location = (0, 0, 0.006)
        c2.visible_shadow = False; c2.visible_glossy = False
        a._l2_contact = c2
    c2.pass_index = a.contact.pass_index
    s = a.contact.scale
    c2.scale = (s[0] * 0.72, s[1] * 0.42, 1); c2.rotation_euler = a.contact.rotation_euler
    c2.hide_render = a.contact.hide_render


def _hook_film():
    st = sys.modules.get("stage")
    if st is None or not hasattr(st, "Act") or getattr(st.Act, "_l2", False):
        return
    ap0 = st.Act.apply

    def apply(self, cam):
        extra = SHOT_POSE.get(getattr(getattr(self.F, "shot", None), "ID", None), {}).get(self.name)
        if extra:
            if any(self.pose_d.get(k) != v for k, v in extra.items()):
                self.pose_d = dict(self.pose_d, **extra)
        elif "_label_sides" in self.pose_d:
            self.pose_d = {k: v for k, v in self.pose_d.items() if k != "_label_sides"}
        ap0(self, cam)
        if self.visible and self.posed:
            refresh(self.a)
        elif getattr(self.a, "_l2_contact", None) is not None:
            self.a._l2_contact.hide_render = True
    st.Act.apply = apply
    st.Act._l2 = True


def install():
    """switch the look on in this process (needs bpy: stage8)."""
    global INSTALLED
    if INSTALLED:
        return
    views9.install()
    import stage8 as S8
    pose0, ssl0, tune0, hide0 = S8.Actor8.pose, S8.Actor8.set_shadow_light, S8.tune_flat, S8.Actor8.hide

    def pose(self, pose_, camera=None, view=None):
        fig = pose0(self, pose_, camera=camera, view=view)
        _hook_film()
        refresh(self, force=True)
        return fig

    def set_shadow_light(self, light):
        ssl0(self, light)
        refresh(self)

    def hide(self, h=True):
        hide0(self, h)
        c2 = getattr(self, "_l2_contact", None)
        if c2 is not None: c2.hide_render = h

    def tune_flat(**kw):
        tune0(**kw)
        import bpy
        st = LOOK["RIM"] / max(S8.FLAT["EXPO"], 1e-3)
        for m in bpy.data.materials:
            if m.node_tree and "l2_em" in m.node_tree.nodes:
                m.node_tree.nodes["l2_em"].inputs["Strength"].default_value = st

    S8.Actor8.pose = pose
    S8.Actor8.set_shadow_light = set_shadow_light
    S8.Actor8.hide = hide
    S8.tune_flat = tune_flat
    S8.view_for = views9.view_for
    _hook_film()
    INSTALLED = True
    print("shade9: LOOK TEST v2 is ON (DZ09_LOOK2)", flush=True)
