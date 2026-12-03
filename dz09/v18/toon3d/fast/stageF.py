"""fast/stageF.py -- FastStage: film_b/stage3.Stage3 with the frame split into set_pass / kong_pass / comp so that a chunk of
consecutive frames can be rendered as: all set passes (persistent data), then all Kong passes (persistent data), then the join.
Also a Cycles phase profiler (render_stats handler timestamps). film_b is imported read-only; nothing is written there."""
import os, sys, time, re, resource
HERE = os.path.dirname(os.path.abspath(__file__)); FB = os.path.join(os.path.dirname(HERE), "film_b")
if FB not in sys.path: sys.path.insert(0, FB)
import numpy as np
import bpy
import stage3 as S3
from stage3 import B, T3, post18, KONG_LOOK, _alive, _cpu, _seg_dist

# ------------------------------------------------------------------------------------------------------- profiler
_EV = []
def _on_stats(*a):
    s = a[0] if a and isinstance(a[0], str) else ""
    _EV.append((time.time(), _cpu(), s))
def _mark(tag):
    def h(*a): _EV.append((time.time(), _cpu(), "@" + tag))
    return h
def install_profiler():
    H = bpy.app.handlers
    if _on_stats not in H.render_stats: H.render_stats.append(_on_stats)
    for nm in ("render_init", "render_pre", "render_post", "render_complete", "render_write"):
        getattr(H, nm).append(_mark(nm))

def _cat(s):
    if s.startswith("@"): return s
    s = s.split("|")[-1].strip()
    if re.search(r"Sample \d+/\d+", s): return "sampling"
    if "Rendering" in s and "Sample" not in s: return "sampling"
    if "enois" in s: return "denoise"
    if "BVH" in s or "Building" in s: return "bvh"
    if "Synchronizing" in s or "Sync" in s: return "sync objects"
    if "Loading" in s or "image" in s.lower() or "Image" in s: return "images/textures"
    if "Shader" in s or "shader" in s: return "shaders"
    if "Light" in s or "light" in s: return "lights"
    if "Finish" in s: return "finish"
    return "other: " + re.sub(r"[\d.]+", "#", s)[:40]

def profile_take():
    """-> {category: cpu seconds} since the last call (time between two status events goes to the earlier event's category)."""
    out = {}
    for (w0, c0, s0), (w1, c1, s1) in zip(_EV[:-1], _EV[1:]):
        k = _cat(s0); out[k] = out.get(k, 0.0) + (c1 - c0)
    raw = [(round(c, 2), s) for w, c, s in _EV]
    del _EV[:]
    return {k: round(v, 2) for k, v in out.items() if v >= 0.005}, raw


class FastStage(S3.Stage3):
    def __init__(self, *a, **kw):
        self.set_pct = kw.pop("set_pct", 100)
        S3.Stage3.__init__(self, *a, **kw)
        self.infos = {}
        self.tight = False         # Kong pass border from his evaluated meshes (not the padded bone boxes)
        self._kong_state = None

    def _put(self, o, attr, v):
        if getattr(o, attr) != v: setattr(o, attr, v)

    # ---- set pass (as Stage3.render, first half)
    def set_pass(self, out, f, post=None):
        sc = self.sc; cy = sc.cycles; k = self.kong; rec = dict(f=f)
        hulls = set(k.hulls) | {o["t3_hull"] for o, h in k.props.values()}
        kobjs = [o for o in self.kong_objs if _alive(o)]
        vis0 = {o.name: o.hide_render for o in kobjs}
        for kk, v in self.set_cy.items(): self._put(cy, kk, v)
        self._put(sc.render, "use_motion_blur", False); self._put(sc.render, "resolution_percentage", self.set_pct)
        self._put(sc.render, "use_border", False)
        if sc.world != self.world_set: sc.world = self.world_set
        for o in kobjs:
            if o.type == "MESH":
                self._put(o, "visible_camera", False)
                if o in hulls or o is self.buzz: self._put(o, "hide_render", True)
        for o in self.rig.values(): self._put(o, "hide_render", True)
        c0 = _cpu(); w0 = time.time(); r = B.X.render_still(out + "_set", frame=f, post=False, scene=sc); c1 = _cpu()
        rec["cpu_set"] = round(c1 - c0, 2); rec["wall_set"] = round(time.time() - w0, 2)
        for o in kobjs: self._put(o, "hide_render", vis0[o.name])
        self.make_info(f, post)
        return r, rec

    def make_info(self, f, post=None):
        """what the join needs from the set's state (camera, light shafts): taken while the set is staged (not in the Kong pass)."""
        sc = self.sc
        shl = None
        if B.X._STATE.get("shafts", "post") == "post":
            import shafts as SH
            cones = [o for o in bpy.data.objects if o.get("fx") == "cone" and not o.hide_render]
            shl = SH.collect(sc, sc.camera, cones)
        info = dict(shafts=shl, frame=f, **B.render11.cam_info(sc)); info.update(post or {})
        info["sharp_idx"] = sorted(set(list(info.get("sharp_idx", ())) + [2]))
        self.infos[f] = info
        return info

    def _bbox_tight(self, f, margin=0.035):
        """screen box (0..1, y up) of Kong's evaluated meshes at frame f, grown by the largest bone travel inside the shutter and a
        margin (outline, springs, camera move). None if it cannot be computed."""
        from bpy_extras.object_utils import world_to_camera_view as w2c
        sc = self.sc; cam = self.cam; k = self.kong
        dg = bpy.context.evaluated_depsgraph_get()
        P = np.array(cam.calc_matrix_camera(dg, x=sc.render.resolution_x, y=sc.render.resolution_y) @ cam.matrix_world.inverted())
        lo = np.array([1e9, 1e9]); hi = -lo; behind = False
        for o in self.kong_objs:
            if not _alive(o) or o.type != "MESH" or o.hide_render: continue
            ev = o.evaluated_get(dg); me = ev.data; n = len(me.vertices)
            if n == 0: continue
            co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
            M = np.array(ev.matrix_world); w = co @ M[:3, :3].T + M[:3, 3]
            h = np.c_[w, np.ones(n)] @ P.T
            if (h[:, 3] <= 1e-4).any(): behind = True; continue
            xy = h[:, :2] / h[:, 3:4] * 0.5 + 0.5
            lo = np.minimum(lo, xy.min(0)); hi = np.maximum(hi, xy.max(0))
        if behind or hi[0] < lo[0]: return None
        mv = 0.0
        D0, D1 = k.Dlog.get(f - 1), k.Dlog.get(f + 1)
        if D0 and D1:
            for n_ in D0:
                if n_ not in D1: continue
                a = w2c(sc, cam, k.arm.matrix_world @ (D0[n_] @ k.rest[n_])); b = w2c(sc, cam, k.arm.matrix_world @ (D1[n_] @ k.rest[n_]))
                mv = max(mv, abs(a.x - b.x), abs(a.y - b.y))
        m = margin + 0.25 * mv
        return (max(0.0, lo[0] - m), max(0.0, lo[1] - m), min(1.0, hi[0] + m), min(1.0, hi[1] + m))

    # ---- kong pass
    def kong_enter(self):
        """remember the set's state once; kong_pass then only touches what differs (so persistent data sees few changes)."""
        if self._kong_state is None:
            self._kong_state = [(o, o.hide_render, o.is_holdout) for o in self.set_objs if _alive(o)]

    def kong_leave(self):
        if self._kong_state is None: return
        sc = self.sc; cy = sc.cycles
        for o, h, ho in self._kong_state:
            if _alive(o): self._put(o, "hide_render", h); self._put(o, "is_holdout", ho)
        self._kong_state = None
        self._put(sc.render, "use_border", False)
        for kk, v in self.set_cy.items(): self._put(cy, kk, v)
        self._put(sc.render, "use_motion_blur", False)
        if sc.world != self.world_set: sc.world = self.world_set

    def kong_pass(self, out, f, near=2.4, shutter=0.5):
        sc = self.sc; cy = sc.cycles; k = self.kong; rec = {}
        self.kong_enter()
        kobjs = [o for o in self.kong_objs if _alive(o)]
        for kk, v in self.kong_cy.items(): self._put(cy, kk, v)
        self._put(sc.render, "use_motion_blur", True); self._put(sc.render, "motion_blur_shutter", shutter)
        self._put(sc.render, "resolution_percentage", 100)
        if sc.world != self.world_black: sc.world = self.world_black
        for o in kobjs:
            if o.type == "MESH": self._put(o, "visible_camera", True)
        for o in self.rig.values(): self._put(o, "hide_render", o.data.energy <= 0.0)
        kp = k.arm.matrix_world @ (k.Dlog[f]["chest"] @ k.rest["chest"]); cp = self.cam.matrix_world.translation
        nh = 0
        for o, h0, ho0 in self._kong_state:
            if not _alive(o): continue
            if o.type == "LIGHT": self._put(o, "hide_render", True); continue
            if h0 or o.type not in ("MESH", "CURVE", "EMPTY"): continue
            if o.type == "EMPTY" and o.instance_type != "COLLECTION": continue
            p = o.matrix_world.translation
            big = max(o.dimensions) if o.type != "EMPTY" else 8.0
            nm = o.name
            if big > 40.0 or _seg_dist(p, cp, kp) > near + 0.5 * big or nm.startswith(("steam", "smoke", "haze", "fog", "rain", "decal", "glow", "flood_beam", "fire", "puddle", "splash", "pool")):
                self._put(o, "hide_render", True); self._put(o, "is_holdout", ho0)
            else:
                self._put(o, "hide_render", False); self._put(o, "is_holdout", True); nh += 1
        bb = self._bbox(f)
        if self.tight and bb:
            bt = self._bbox_tight(f)
            if bt: bb = (max(bb[0], bt[0]), max(bb[1], bt[1]), min(bb[2], bt[2]), min(bb[3], bt[3]))
        self._bb = bb
        self._put(sc.render, "use_border", bb is not None); self._put(sc.render, "use_crop_to_border", False)
        if bb: sc.render.border_min_x, sc.render.border_min_y, sc.render.border_max_x, sc.render.border_max_y = bb
        c2 = _cpu(); w0 = time.time(); rk = B.X.render_still(out + "_kong", frame=f, post=False, scene=sc); c3 = _cpu()
        rec["cpu_kong"] = round(c3 - c2, 2); rec["wall_kong"] = round(time.time() - w0, 2); rec["holdouts"] = nh
        rec["bbox_frac"] = round((bb[2] - bb[0]) * (bb[3] - bb[1]), 3) if bb else 1.0
        return rk, rec

    # ---- join + post (as Stage3.render, second half)
    def comp(self, out, r, rk, f, keep=False):
        c3 = _cpu(); W, H = self.W, self.H
        rgb, alpha, env, z, idx = B.render11.load_passes(r, W, H)
        ka = B.X._read_exr(rk["rgb"]); kz = B.X._read_exr(rk["z"])[..., 0]
        if ka.shape[1] != W:
            import cv2
            ka = cv2.resize(ka, (W, H), interpolation=cv2.INTER_AREA); kz = cv2.resize(kz, (W, H), interpolation=cv2.INTER_NEAREST)
        bb = getattr(self, "_bb", None); clip = 0.0
        if bb and self.tight:                                # the border must not cut him: alpha on the border's inner edge (frame edges excepted)
            x0, x1 = int(round(bb[0] * W)), int(round(bb[2] * W)) - 1; y1, y0 = H - 1 - int(round(bb[1] * H)), H - int(round(bb[3] * H))
            A_ = ka[..., 3]
            if x0 > 2: clip = max(clip, float(A_[:, min(x0 + 1, W - 1)].max()))
            if x1 < W - 3: clip = max(clip, float(A_[:, max(x1 - 1, 0)].max()))
            if y0 > 2: clip = max(clip, float(A_[min(y0 + 1, H - 1), :].max()))
            if y1 < H - 3: clip = max(clip, float(A_[max(y1 - 1, 0), :].max()))
        self._clip = round(clip, 4)
        a = np.clip(ka[..., 3], 0, 1); krgb = np.maximum(ka[..., :3], 0) * KONG_LOOK["gain"]
        rgb = krgb + rgb * (1 - a[..., None]); env = env * (1 - a[..., None]); alpha = a + alpha * (1 - a)
        m = a > 0.5; z = np.where(m, kz, z).astype(np.float32); idx = np.where(m, 2.0, idx).astype(np.float32)
        info = self.infos.pop(f) if not keep else self.infos[f]
        post18.process(rgb, z, idx, info, out + ".png", None, alpha=alpha, env=env, kong_a=a)
        if not keep:
            for d_ in (r, rk):
                for kk in ("rgb", "z", "idx", "env"):
                    try: os.remove(d_[kk])
                    except Exception: pass
        return dict(cpu_post=round(_cpu() - c3, 2), border_clip=self._clip)
