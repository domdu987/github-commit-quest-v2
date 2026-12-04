"""look3.py -- LOOK 3 for EP.1: look2 + no card glow halo + a fixed lower-right lavender crescent on every head.
OFF unless the environment has DZ09_LOOK3=1 (which implies DZ09_LOOK2=1).  Without it nothing in this file runs and
every frame renders exactly as before.

Switch (render entry points only, never a shot file):
    ep1/pipe/run_ep.py               if DZ09_LOOK3=1: import look3; look3.install()   (2 lines after `import epcommon`)
    ep1/cast/look2/run_hook_v6.py    the hook runner (copy of run_hook_v5.py) with DZ09_LOOK3=1, frames to out_look3/
install() sets DZ09_LOOK2=1, imports v10/film/stage.py (which installs shade9 + views9 = look2) and then patches, in
this process only:

  1 no card glow    every actor's glow quad (stage8 Actor8.glow, the soft halo behind the figure) is hidden after the
                    shot's late(); bloom and halo in post get no source from the cast: a clean coverage matte of the
                    cast cards (a Cycles AOV "l3_cov" written by every card material = the card texture's alpha, summed
                    along the camera path until the first opaque surface; not the sample-0 object index) is taken out of
                    their source, except emitters: pixels whose linear HDR value is far above any card (CFG emit_t) and
                    object index 4 (phones, radios) keep blooming even where a card is behind them.
  2 crescent        look2's key-following head shade (LOOK SH_HEAD_COL / GRAD_HEAD) is replaced by a FIXED band on the
                    lower right of every head disc: head layer RGB x (1 - k t (1 - ratio)), t = 1 inside the band (width
                    by screen angle, CFG cresc_band, measured from the skin's own edge so it follows the drawn ellipse and
                    the head tilt; inner edge feathered), the production black head line untouched.  k fades with the
                    head's size on screen (CFG cresc_px / cresc_small: a 35 px head at 360 wide gets a lighter band, so
                    it never reads as a smudge) and the size is frozen per shot and actor at the shot's middle frame (the
                    frame every worker stages first), so the band does not step while a figure moves.
  3 authored glow   Actor8.set_glow(colour, strength) calls of the shots are recorded, never drawn.  Cool colours (blue
                    >= red) duplicate look2's own cool night rim: removed.  Warm / red / amber colours become look2 rim
                    light (rim colour, amount, a little wrap: light INSIDE the outline, never a halo) when they are
                    motivated: a saturated or flashing colour (alarm amber, beacon red, tail-light red), or a lamp of
                    that colour behind the card (light_for's back-light test).  A warm lamp tone whose lamp is in front
                    (the key, already painted by the real light) is removed.  Decision per actor and frame: `glow_eval`.
  4 face floor      the skin cards' (head, face) ambient floor x CFG skin_k: keeps the faces where look2 had them
                    without the glow.

Tests only: DZ09_LOOK3_CFG='{"cresc_k": 1.3}' overrides CFG; DZ09_LOOK3_LOG=<file.jsonl> logs every staged frame
(actors, crescent k, glow decisions); DZ09_LOOK3_DEBUG=1 writes <frame>_l3mask.png / _l3cov.png beside the frame.
"""
import os, sys, math, json, hashlib

VERSION = 1
ON = False
CFG = dict(
    cresc_k=1.4,                                  # crescent strength on a head >= cresc_px[1] px (at 360 px wide)
    cresc_ratio=(0.917, 0.891, 0.955),            # kit band / base ratio at k = 1 (lavender; grey-blue on green skin)
    cresc_band=((-60.0, 0.0), (0.0, 0.07), (50.0, 0.09), (90.0, 0.07), (135.0, 0.045), (180.0, 0.0)),   # width (D) by screen angle, 0 = 3 o'clock, + clockwise
    cresc_feather=0.02,                           # D, the band's inner edge
    cresc_px=(35.0, 110.0), cresc_small=0.55,     # k x cresc_small on a head of cresc_px[0] px or less, full from cresc_px[1]
    head_shade_off=True,                          # look2's key-following head shade off (the crescent replaces it)
    skin_k=1.0,                                   # skin (head / face) ambient floor factor
    emit_t=(2.0, 3.0),                            # linear HDR max channel: a card never gets there, a lamp / screen core does
    emit_dil=2.0,                                 # px at 1280 round an emitter core that keep blooming
    emit_idx=(4,),                                # object indices that always keep their bloom (phones, radios)
    glow_map=True,                                # authored warm / red glows -> look2 rim (motivated); False = all removed
    glow_wrap=0.20, glow_col=0.9,                 # rim wrap and colour share at full weight
)
AOV = "l3_cov"
_S = {}                                           # originals
CTX = {}                                          # the post of the frame being processed
SHOT = dict(n=0, mid=False)
AUDIT = []                                        # (shot, actor, colour, strength, decision) seen in this process


def _ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / max(b - a, 1e-9)))
    return t * t * (3.0 - 2.0 * t)


def _sig():
    keys = ("cresc_k", "cresc_ratio", "cresc_band", "cresc_feather", "cresc_px", "cresc_small", "head_shade_off")
    s = json.dumps([VERSION] + [CFG[k] for k in keys], default=list)
    return hashlib.sha1(s.encode()).hexdigest()[:10]


# ====================================================================================================== crescent
_LUT = {}


def _band_lut():
    key = json.dumps(CFG["cresc_band"], default=list)
    if _LUT.get("k") != key:
        import numpy as np
        nodes = [tuple(map(float, n)) for n in CFG["cresc_band"]]

        def bw(th):
            th = th % 360.0
            if th > 180.0: th -= 360.0
            if th < nodes[0][0] or th > nodes[-1][0]: return 0.0
            for (x0, y0), (x1, y1) in zip(nodes[:-1], nodes[1:]):
                if x0 <= th <= x1:
                    t = (th - x0) / max(x1 - x0, 1e-9); t = (1.0 - math.cos(math.pi * t)) / 2.0
                    return max(0.0, y0 + (y1 - y0) * t)
            return 0.0
        _LUT.update(k=key, lut=np.float32([bw(x / 10.0) for x in range(3600)]))
    return _LUT["lut"]


def crescent(rgba, k):
    """head layer (uint8 RGBA, the ink disc + skin inset) -> the band multiplied in.  The disc (always whole in the head
    layer, whatever the view) gives the centre and the scale; the band is measured inward from the skin's own edge."""
    import numpy as np, cv2
    a = rgba[..., 3]
    m = a > 127
    cnt = int(m.sum())
    if cnt < 50 or k <= 0:
        return rgba
    ys, xs = np.nonzero(m)
    cx, cy = float(xs.mean()), float(ys.mean())
    dpp = 0.5 / math.sqrt(cnt / math.pi)                                # D per pixel (the disc's radius is 0.5 D)
    c = rgba[..., :3].astype(np.float32)
    lum = 0.30 * c[..., 0] + 0.59 * c[..., 1] + 0.11 * c[..., 2]
    ref = float(np.percentile(lum[m], 75))
    skin = (m & (lum > 0.35 * ref)).astype(np.uint8)                    # the paper inset (the black line is far darker)
    d_in = cv2.distanceTransform(skin, cv2.DIST_L2, 5).astype(np.float32) * dpp   # D in from the skin's edge
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    th = np.degrees(np.arctan2(yy - cy, xx - cx)) % 360.0
    bw = _band_lut()[np.clip((th * 10.0).astype(np.int32), 0, 3599)]
    f = float(CFG["cresc_feather"])
    u = np.clip((d_in - (bw - f)) / max(2.0 * f, 1e-6), 0.0, 1.0)
    t = (1.0 - u * u * (3.0 - 2.0 * u)) * (bw > 1e-3) * skin           # 1 from the skin edge in to bw - f, 0 past bw + f
    mul = 1.0 - float(k) * t[..., None] * (1.0 - np.float32(CFG["cresc_ratio"]))
    o = rgba.copy()
    o[..., :3] = np.clip(c * mul + 0.5, 0, 255).astype(np.uint8)
    return o


def head_px360(A8):
    """head diameter of Actor8 A8 on screen, in px at 360 px wide (stage._auto_ppd's projection), steps of 5 px."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc = bpy.context.scene; cam = sc.camera
    if cam is None:
        return None
    try:
        z = w2c(sc, cam, A8.head_world()).z
    except Exception:
        return None
    if z <= 0.05:
        return None
    W, H = sc.render.resolution_x, sc.render.resolution_y
    d = A8.sc * cam.data.lens / 36.0 / z * max(W, H) * 360.0 / W
    return int(round(d / 5.0) * 5)


def cresc_k_for(A8):
    """the crescent k of this actor in this shot: frozen at the shot's middle frame (actors seen there), else this frame's."""
    fz = getattr(A8, "_l3_size", None)
    if fz is not None and fz[0] == SHOT["n"]:
        d = fz[1]
    else:
        d = head_px360(A8)
        if SHOT["mid"] and d is not None:
            A8._l3_size = (SHOT["n"], d)
    p0, p1 = CFG["cresc_px"]
    f = 1.0 if d is None else CFG["cresc_small"] + (1.0 - CFG["cresc_small"]) * _ss(p0, p1, d)
    A8._l3_px = d
    return round(CFG["cresc_k"] * f * 20.0) / 20.0


# ====================================================================================================== authored glow
def _norm(c):
    m = max(max(c), 1e-6)
    return tuple(float(x) / m for x in c)


def _cos(a, b):
    na = math.sqrt(sum(x * x for x in a)); nb = math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / max(na * nb, 1e-9)


def back_share(A8, cn):
    """share of the light of colour cn reaching the actor that comes from BEHIND its card (shade9.light_for's weights)."""
    import bpy
    from mathutils import Vector
    p = Vector(A8.root.location) + Vector((0, 0, 0.62 * A8.height))
    ang = math.radians(A8.facing) + A8.pivot.rotation_euler[2]
    N = Vector((math.sin(ang), -math.cos(ang), 0.0))
    tot = back = 0.0
    for ob in bpy.data.objects:
        if ob.type != "LIGHT" or ob.hide_render:
            continue
        d = ob.data
        hm = _ss(0.965, 0.99, _cos(cn, _norm(tuple(d.color))))
        if hm <= 0:
            continue
        mw = ob.matrix_world
        if d.type == "SUN":
            v = -(mw.to_3x3() @ Vector((0, 0, -1))); e = d.energy
        else:
            v = (mw.translation if ob.parent else Vector(ob.location)) - p
            e = d.energy / (4 * math.pi * max(v.length_squared, 0.25)) * 0.05
            if d.type == "SPOT":
                ch = math.cos(d.spot_size / 2)
                e *= _ss(ch - 0.04, ch + 0.04, (-v).normalized().dot(mw.to_3x3() @ Vector((0, 0, -1))))
        if e <= 0 or v.length < 1e-6:
            continue
        e *= hm
        tot += e; back += e * _ss(0.10, 0.45, -v.normalized().dot(N))
    return (back / tot) if tot > 0 else 0.0, tot


def glow_eval(A8, col, strength):
    """-> dict(kind, w, why): what an authored glow becomes in look3 (w = weight of the rim mapping, 0 = removed)."""
    if strength is None:
        return dict(kind="default", w=0.0, why="the default halo")
    if strength <= 0:
        return dict(kind="off", w=0.0, why="switched off")
    import stage8 as S8
    c = tuple(col) if col is not None else tuple(S8.FLAT["GLOW_COL"])
    cn = _norm(c)
    sat = 1.0 - min(c) / max(max(c), 1e-6)
    warm = cn[0] - cn[2]
    w_col = _ss(0.05, 0.25, warm)
    if w_col <= 0 or not CFG["glow_map"]:
        return dict(kind="generic", w=0.0, why="cool: look2's own night rim" if w_col <= 0 else "glow_map off")
    w_sat = _ss(0.62, 0.72, sat)
    wb, tot = back_share(A8, cn) if w_sat < 1.0 else (0.0, 0.0)
    w = w_col * max(w_sat, wb)
    why = ("saturated / flashing colour" if w_sat >= wb else "lamp of this colour behind the card (%.2f)" % wb) if w > 0.05 else \
          ("warm lamp tone, its lamp in front (key, painted by the real light)" if tot > 0 else "warm tone, no lamp of that colour")
    return dict(kind="motivated" if w > 0.05 else "generic", w=round(w, 3), why=why, sat=round(sat, 3), back=round(wb, 3))


def _map_rim(Lt, col, strength, w):
    cn = _norm(col)
    s_ = max(0.0, min(1.2, float(strength)))
    k = w * CFG["glow_col"]
    rc = tuple(round((Lt["rim_col"][i] * (1.0 - k) + cn[i] * k) * 32.0) / 32.0 for i in range(3))
    Lt["rim_col"] = rc
    Lt["rim_amt"] = round(Lt["rim_amt"] * (1.0 + w * (0.6 * s_ - 0.1)), 2)
    Lt["rim_wrap"] = round(max(Lt["rim_wrap"], CFG["glow_wrap"] * w * min(1.0, s_ / 0.3)), 2)
    return Lt


# ====================================================================================================== patches (shade9 / stage8)
def _light_for(a):
    Lt = _S["light_for"](a)
    if not ON:
        return Lt
    Lt = dict(Lt)
    g = getattr(a, "_l3_glow", None)
    dec = dict(kind="none", w=0.0)
    if g is not None:
        col, strength = g
        dec = glow_eval(a, col, strength)
        import shade9
        ov = shade9.OVERRIDE.get(a.name, shade9.OVERRIDE.get(None))
        if dec["w"] > 0 and not (ov and "rim_col" in ov):
            _map_rim(Lt, col if col is not None else (0.7, 0.82, 1.0), strength, dec["w"])
    a._l3_dec = dec
    a._l3_gv_used = getattr(a, "_l3_gv", 0)
    Lt["l3"] = (cresc_k_for(a), _sig())
    return Lt


def _light_key(Lt):
    k = _S["light_key"](Lt)
    l3 = Lt.get("l3") if isinstance(Lt, dict) else None
    return (k + (("l3",) + tuple(l3),)) if l3 else k


def _shade_layers(fig, canvas, ppd, layers, light=None, look=None):
    l3 = (light or {}).get("l3")
    if not ON or not l3:
        return _S["shade_layers"](fig, canvas, ppd, layers, light, look)
    lk = dict(look or {})
    if CFG["head_shade_off"]:
        lk.update(SH_HEAD_COL=(1.0, 1.0, 1.0), GRAD_HEAD=0.0)
    out = _S["shade_layers"](fig, canvas, ppd, layers, light, lk)
    for nm, Ly in layers.items():
        if Ly["kind"] == "head" and nm in out:
            c8, r8 = out[nm]
            out[nm] = (crescent(c8, l3[0]), r8)
    return out


def _aov_node(m):
    nt = m.node_tree
    if nt is None or "l3_aov" in nt.nodes or "col" not in nt.nodes:
        return
    o = nt.nodes.new("ShaderNodeOutputAOV"); o.name = "l3_aov"; o.aov_name = AOV
    nt.links.new(nt.nodes["col"].outputs["Alpha"], o.inputs["Value"])


def _apply(m, cpath, rpath, S8):
    _S["apply"](m, cpath, rpath, S8)
    if ON:
        _aov_node(m)


def _set_glow(self, color=None, strength=None):
    _S["set_glow"](self, color, strength)
    self._l3_glow = None if (color is None and strength is None) else (tuple(color) if color is not None else None, strength)
    self._l3_gv = getattr(self, "_l3_gv", 0) + 1


def _tune_skin():
    _S["tune_skin"]()
    if ON and CFG["skin_k"] != 1.0:
        import stage
        n = stage.skin_group().nodes
        n["amb"].inputs["Strength"].default_value = n["amb"].inputs["Strength"].default_value * CFG["skin_k"]


def glow_off():
    """hide every actor's glow quad (the halo card behind the figure); returns how many were showing."""
    import bpy
    n = 0
    for ob in bpy.data.objects:
        if ob.name.endswith("_glow") and ob.type == "MESH" and not ob.hide_render and ob.data.materials and \
                ob.data.materials[0] is not None and ob.data.materials[0].name.endswith("_glow_m"):
            ob.hide_render = True; n += 1
    return n


def _begin(self, shot):
    SHOT["n"] += 1
    return _S["begin"](self, shot)


def _stage(self, shot, g, log=True):
    SHOT["mid"] = not getattr(self, "_lamp_done", True)
    try:
        post = _S["stage"](self, shot, g, log)
    finally:
        SHOT["mid"] = False
    if not ON:
        return post
    import shade9
    acts = [a_ for a_ in self.cast + self.extras if a_.visible and a_.posed]
    for a_ in acts:                                      # a glow set in late() (after the cards were painted): repaint now
        if getattr(a_.a, "_l3_gv", 0) != getattr(a_.a, "_l3_gv_used", 0):
            shade9.refresh(a_.a)
    hidden = glow_off()
    rows = []
    for a_ in acts:
        A8 = a_.a; g_ = getattr(A8, "_l3_glow", None); d = getattr(A8, "_l3_dec", {}) or {}
        Lt = getattr(A8, "_l2_light", None) or {}
        try:
            hx, hy, hz = self.screen(a_.head())
            D = A8.sc * self.cam.data.lens / 36.0 / hz if hz > 0.05 else None
        except Exception:
            hx = hy = hz = D = None
        rows.append(dict(name=a_.name, px360=getattr(A8, "_l3_px", None), k=(Lt.get("l3") or [None])[0],
                         glow=[list(g_[0]) if g_ and g_[0] is not None else None, g_[1] if g_ else None], kind=d.get("kind"), w=d.get("w"),
                         rim=[list(Lt.get("rim_col", ())), Lt.get("rim_amt"), Lt.get("rim_wrap")], key_az=Lt.get("key_az"),
                         head=[round(hx, 4), round(hy, 4), round(hz, 3)] if hx is not None else None, D=round(D, 5) if D else None,
                         view=(getattr(A8, "fig", None) or {}).get("view"), pidx=getattr(a_, "pidx", None)))
        if g_ is not None and g_[1] is not None:
            key = (getattr(shot, "ID", "?"), a_.name, d.get("kind"))
            if key not in {tuple(x[:3]) for x in AUDIT}:
                AUDIT.append([key[0], key[1], key[2], list(g_[0]) if g_[0] is not None else None, g_[1], d.get("w"), d.get("why")])
    post["l3"] = dict(v=VERSION, sig=_sig(), glow_hidden=hidden, skin_k=CFG["skin_k"], actors=rows)
    lp = os.environ.get("DZ09_LOOK3_LOG")
    if lp and log:
        with open(lp, "a") as f:
            f.write(json.dumps(dict(shot=getattr(shot, "ID", "?"), g=g, l3=post["l3"], audit=AUDIT[-12:]), default=str) + "\n")
    return post


# ====================================================================================================== render / post
def _ensure_cov(sc):
    import expressway as X
    vl = sc.view_layers[0]
    if not any(a.name == AOV for a in vl.aovs):
        av = vl.aovs.add(); av.name = AOV; av.type = "VALUE"
    ng = X._compositor(sc)
    fo = ng.nodes["XW_file"]
    rl = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeRLayers")
    if "cov" not in [it.name for it in fo.file_output_items]:
        fo.file_output_items.new("FLOAT", "cov")
    if not fo.inputs["cov"].links and AOV in rl.outputs:
        ng.links.new(rl.outputs[AOV], fo.inputs["cov"])


def _render_still(out_noext, frame=7, post=True, scene=None, post_opts=None):
    import bpy
    sc = scene or bpy.context.scene
    if ON:
        _ensure_cov(sc)
    out = _S["render_still"](out_noext, frame=frame, post=post, scene=scene, post_opts=post_opts)
    if ON:
        d, base = os.path.dirname(out_noext), os.path.basename(out_noext)
        want = os.path.join(d, base + "_cov.exr")
        if not os.path.exists(want):
            cands = sorted(f for f in os.listdir(d) if f.startswith(base + "_cov") and f.endswith(".exr"))
            if cands:
                os.replace(os.path.join(d, cands[-1]), want)
        out["cov"] = want if os.path.exists(want) else None
    return out


def cast_mask(rgb, idx, cov):
    """-> float32 HxW, 1 = a cast card covers the pixel and it is not an emitter."""
    import numpy as np, cv2
    H, W = rgb.shape[:2]
    s = max(H, W) / 1280.0
    if cov is None:                                      # no coverage pass (repost of old EXRs): the object index, softened
        m = cv2.GaussianBlur((np.abs(idx - 2.0) < 0.5).astype(np.float32), (0, 0), max(0.6, s))
    else:
        m = np.clip(cov, 0.0, 1.0).astype(np.float32)
    t0, t1 = CFG["emit_t"]
    hdr = rgb.max(-1)
    prot = np.clip((hdr - t0) / max(t1 - t0, 1e-6), 0, 1)
    prot = prot * prot * (3 - 2 * prot)
    for i in CFG["emit_idx"]:
        prot = np.maximum(prot, (np.abs(idx - float(i)) < 0.5).astype(np.float32))
    r = max(1, int(round(CFG["emit_dil"] * s)))
    prot = cv2.dilate(prot, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    mask = m * (1.0 - np.clip(prot, 0, 1))
    return mask.astype(np.float32), dict(cov_px=int((m > 0.5).sum()), prot_px=int(((prot > 0.5) & (m > 0.5)).sum()), mask_px=int((mask > 0.5).sum()))


def _process(rgb, z, idx, info, out_png, out_depth=None, alpha=None, env=None, out_raw=None):
    if not ON or not info.get("l3"):
        return _S["process"](rgb, z, idx, info, out_png, out_depth, alpha, env, out_raw)
    import numpy as np, cv2
    covp = out_png[:-4] + "_cov.exr"
    cov = None
    if os.path.exists(covp):
        import expressway as X
        cov = X._read_exr(covp)[..., 0]
        H, W = rgb.shape[:2]
        if cov.shape[:2] != (H, W):
            cov = cv2.resize(cov, (W, H), interpolation=cv2.INTER_LINEAR)
        if os.environ.get("DZ09_LOOK3_KEEP_COV") != "1":
            os.remove(covp)
    mask, st = cast_mask(np.asarray(rgb, np.float32), np.asarray(idx, np.float32), cov)
    CTX.clear(); CTX.update(mask=mask, stats=st)
    if os.environ.get("DZ09_LOOK3_DEBUG") == "1":
        from PIL import Image
        Image.fromarray((mask * 255 + 0.5).astype(np.uint8)).save(out_png[:-4] + "_l3mask.png")
        if cov is not None:
            Image.fromarray((np.clip(cov, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out_png[:-4] + "_l3cov.png")
        json.dump(dict(st, cov=cov is not None), open(out_png[:-4] + "_l3mask.json", "w"))
    try:
        return _S["process"](rgb, z, idx, info, out_png, out_depth, alpha, env, out_raw)
    finally:
        CTX.clear()


def _bloom(rgb, s, strength=0.55, wide=0.10, rk=1.0):
    m = CTX.get("mask")
    if m is None or m.shape != rgb.shape[:2]:
        return _S["bloom"](rgb, s, strength, wide, rk)
    src = rgb * (1.0 - m)[..., None]
    return rgb + (_S["bloom"](src, s, strength, wide, rk) - src)


def _halo(rgb, s, gain=0.30, px=95.0):
    m = CTX.get("mask")
    if m is None or gain <= 0 or m.shape != rgb.shape[:2]:
        return _S["halo"](rgb, s, gain, px)
    src = rgb * (1.0 - m)[..., None]
    return rgb + (_S["halo"](src, s, gain, px) - src)


# ====================================================================================================== switch
def install():
    """switch LOOK 3 on in this process (implies look2).  Call before any frame is staged."""
    global ON
    if ON:
        return
    over = os.environ.get("DZ09_LOOK3_CFG")
    if over:
        CFG.update({k: (tuple(v) if isinstance(v, list) and k != "cresc_band" else v) for k, v in json.loads(over).items()})
    os.environ["DZ09_LOOK2"] = "1"
    import stage                                         # v10/film: installs shade9 + views9 (look2) at import
    import shade9, stage8 as S8, post11, expressway as X
    if not shade9.INSTALLED:
        shade9.install()
    _S.update(light_for=shade9.light_for, light_key=shade9.light_key, shade_layers=shade9.shade_layers, apply=shade9._apply,
              set_glow=S8.Actor8.set_glow, tune_skin=stage.tune_skin, begin=stage.Stage.begin, stage=stage.Stage._stage,
              render_still=X.render_still, process=post11.process, bloom=post11.bloom, halo=post11.halo)
    shade9.light_for = _light_for
    shade9.light_key = _light_key
    shade9.shade_layers = _shade_layers
    shade9._apply = _apply
    S8.Actor8.set_glow = _set_glow
    stage.tune_skin = _tune_skin
    stage.Stage.begin = _begin
    stage.Stage._stage = _stage
    X.render_still = _render_still
    post11.process = _process
    post11.bloom = _bloom
    post11.halo = _halo
    ON = True
    print("look3: LOOK 3 is ON (DZ09_LOOK3; look2 + no card glow + crescent) sig %s k %.2f skin_k %.3f" % (_sig(), CFG["cresc_k"], CFG["skin_k"]), flush=True)
