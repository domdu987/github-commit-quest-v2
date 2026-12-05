"""cast_check.py -> out/checks.json + printed table: numbers on the built cast (no render except the outline measure, which
reads out/lineup_raw.png + out/lineup.json written by cast_proof.py lineup).

  heights (evaluated mesh, neutral pose) against Kong and against the puppets' stage heights;  head / height;  shoulder and
  leg width in head diameters against the puppet measurements (v8/cast/out/measure_table.md);  mesh interpenetration in the
  neutral and one action pose;  the motion library on each rig (walk + turn: floor penetration, reach errors);  outline px.
"""
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, T)
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import t3_studio as S, toon3d as T3, t3_motion as M, cast3d as C3

OUT = os.path.join(HERE, "out")
PUPPET = dict(  # stage heights (v10/film/stage.py) and measured ratios of the puppets (v8/cast/out/measure_table.md, "ours" columns)
    kong=dict(stage_h=2.86, head_d=0.232, shoulder_d=1.337, leg_d=0.456),
    crew=dict(stage_h=2.80, head_d=0.222, shoulder_d=0.964, leg_d=0.340),
    driver=dict(stage_h=2.70, head_d=0.235, shoulder_d=0.827, leg_d=0.303))


def eval_verts(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    V = np.array([tuple(v.co) for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear()
    return V, F


def dims(a, kong=False):
    """world-space measures in the pose of frame 1 (neutral)."""
    bpy.context.scene.frame_set(1); sc = a.scale
    Vb, _ = eval_verts(a.body); Vh, _ = eval_verts(a.hair)
    R = getattr(a, "R", T3.HEAD_R)
    H = max(Vb[:, 2].max(), Vh[:, 2].max()) * sc
    r = dict(height=H, head_d=2 * R * sc, head_ratio=2 * R * sc / H)
    r["hair_top_to_chin_ratio"] = (H - (T3.HEAD_C[2] - R) * sc) / H
    band = Vb[(Vb[:, 2] > T3.SH_Z - 0.10) & (Vb[:, 2] < T3.SH_Z + 0.03)]
    r["shoulder_w"] = (band[:, 0].max() - band[:, 0].min()) * sc; r["shoulder_d"] = r["shoulder_w"] / r["head_d"]
    kn = Vb[(np.abs(Vb[:, 2] - 0.50) < 0.02) & (Vb[:, 0] > 0) & (Vb[:, 0] < 0.30)]        # the left trouser leg above the knee, below Kong's pocket and every hand
    r["leg_w"] = (kn[:, 0].max() - kn[:, 0].min()) * sc; r["leg_d"] = r["leg_w"] / r["head_d"]
    return r


def clip(a, frame):
    """penetration of moving parts into trunk parts on the evaluated (posed) mesh: vertices of the hands, arms below the
    sleeve, feet inside head / torso / pelvis / legs / the other foot. Model mm."""
    bpy.context.scene.frame_set(frame)
    V, F = eval_verts(a.body); Fa = np.array([f + (f[-1],) * (4 - len(f)) for f in F])
    part = {}
    for tag, obn, v0, v1, f0, f1 in a.parts:
        if obn != a.body.name: continue
        part.setdefault(tag, []).append((v0, v1, f0, f1))
    # rest z of every vertex (to drop the shoulder end of the arm tube, which sits inside the sleeve and torso by construction)
    Vr = np.array([tuple(v.co) for v in a.body.data.vertices])
    def tree(tag):
        idx = []; faces = []
        for v0, v1, f0, f1 in part[tag]:
            base = len(idx); idx += list(range(v0, v1)); faces += [tuple(i - v0 + base for i in F[k]) for k in range(f0, f1)]
            break                                             # the first (main, closed) piece of the tag
        return BVHTree.FromPolygons([tuple(V[i]) for i in idx], faces)
    def verts(tag, sel=None):
        ii = []
        for v0, v1, f0, f1 in part[tag]: ii += list(range(v0, v1))
        ii = np.array(ii)
        return ii if sel is None else ii[sel(Vr[ii])]
    pairs = []
    for s in ("L", "R"):
        o = "R" if s == "L" else "L"
        mov = np.concatenate([verts("hand." + s), verts("arm." + s, lambda P: P[:, 2] < T3.SH_Z - 0.16)])
        for tg in ["head", "torso", "pelvis", "leg.L", "leg.R"] + (["box"] if "box" in part else []): pairs.append(("arm+hand." + s, mov, tg))
        pairs.append(("foot." + s, verts("foot." + s), "leg." + o))
        pairs.append(("leg." + s, verts("leg." + s, lambda P: P[:, 2] < T3.HIP_Z - 0.12), "leg." + o))
    pairs.append(("head", verts("head"), "torso"))
    trees = {}; res = []
    for name, ii, tg in pairs:
        if tg not in trees: trees[tg] = tree(tg)
        n_in = 0; dmax = 0.0
        for i in ii:
            p = Vector(V[i]); co, nrm, fi, dist = trees[tg].find_nearest(p)
            if co is not None and (p - co).dot(nrm) < -1e-5: n_in += 1; dmax = max(dmax, dist)
        if n_in: res.append(dict(part=name, inside=tg, verts=n_in, of=int(len(ii)), max_mm=round(dmax * 1000, 1)))
    # the two hands / forearms against each other, and feet against each other: closest vertex distance
    def mind(A, B):
        A = V[A]; B = V[B]; d = np.linalg.norm(A[:, None, :] - B[None, ::3, :], axis=2); return float(d.min())
    extra = dict(hands_min_gap_mm=round(mind(verts("hand.L"), verts("hand.R")) * 1000, 1), feet_min_gap_mm=round(mind(verts("foot.L"), verts("foot.R")) * 1000, 1))
    return res, extra


def motion(a):
    """the motion library on this rig: wait, walk 4 steps, turn 180, walk 2 (t3_motion.Steps), idle + blink layers."""
    st = M.Steps(center=(0.0, 0.0), heading=0.0, stance=a.spec["stance"] if hasattr(a, "spec") else T3.STANCE_X, cutter=False)
    st.wait(0.3); st.walk(4); st.wait(0.3); st.turn(180); st.wait(0.2); st.walk(2); st.wait(0.3)
    f1 = int(st.t * 24) + 1
    def pose_fn(t):
        P = st.pose(t); M.idle(P, t, 1.0); M.blink(P, t)
        P["face"] = dict(P.get("face", {}), expr=getattr(a, "default_expr", "determined"))
        return P
    a.bake(pose_fn, 100, 100 + f1)
    zmin = 1e9; reach = 0.0
    for f in range(100, 100 + f1 + 1, 2):
        bpy.context.scene.frame_set(f); V, _ = eval_verts(a.body); zmin = min(zmin, float(V[:, 2].min()))
        reach = max(reach, max(a.reach_log.get(f, {"L": 0, "R": 0}).values()))
    return dict(frames=f1, floor_min_mm=round(zmin * 1000, 2), max_leg_reach_error_mm=round(reach * 1000, 2))


def outline():
    """ink width on the head rim in out/lineup_raw.png: radial luminance profiles every 2 deg from 30 to 62 deg below the
    horizontal on both sides of each head; the width is the run of pixels darker than 90 / 255 that contains the darkest
    sample near the rim. Median = the line where nothing else touches it; p25 is given too because Kong's jaw stubble ticks
    join his outline at some angles (and hair or the collar can at others). px of the 1180-high lineup render."""
    from PIL import Image
    jp = os.path.join(OUT, "lineup.json")
    if not os.path.exists(jp): return None
    J = json.load(open(jp)); im = np.asarray(Image.open(os.path.join(OUT, "lineup_raw.png")).convert("RGB")).astype(float)
    lum = im @ np.array([0.299, 0.587, 0.114]); out = {}
    for A in J["actors"]:
        cx, cy = A["head_c_px"]; R = A["head_r_px"]; ws = []
        for sgn in (-1, 1):
            for ang in range(30, 63, 2):
                a = math.radians(ang); dx, dy = sgn * math.cos(a), math.sin(a)
                rs = np.arange(R * 0.90, R * 1.25, 0.1); xs = cx + dx * rs; ys = cy + dy * rs
                x0 = np.floor(xs).astype(int); y0 = np.floor(ys).astype(int); fx = xs - x0; fy = ys - y0
                L = lum[y0, x0] * (1 - fx) * (1 - fy) + lum[y0, x0 + 1] * fx * (1 - fy) + lum[y0 + 1, x0] * (1 - fx) * fy + lum[y0 + 1, x0 + 1] * fx * fy
                dark = L < 90.0
                near = np.where(dark & (np.abs(rs - R) < R * 0.08))[0]
                if not len(near): continue
                i = near[np.argmin(L[near])]; a0 = i; a1 = i
                while a0 > 0 and dark[a0 - 1]: a0 -= 1
                while a1 < len(L) - 1 and dark[a1 + 1]: a1 += 1
                if a0 == 0 or a1 == len(L) - 1: continue      # the run leaves the window: something else is there
                ws.append((a1 - a0 + 1) * 0.1)
        ws = np.array(ws)
        out[A["name"]] = dict(ink_px_median=round(float(np.median(ws)), 2), ink_px_p25=round(float(np.percentile(ws, 25)), 2), n=int(len(ws)), head_r_px=R,
                              expected_rel_kong=None)
    k = J["actors"][0]
    for A in J["actors"]:
        out[A["name"]]["expected_rel_kong"] = round(math.sqrt(A["height_m"] / k["height_m"] * 1.80 / 1.80), 3)
    return out


def main():
    S.reset(); S.setup(res=(64, 64)); S.studio()
    res = {}
    k = T3.Kong("kong"); k.pose(T3.rest_pose(), frame=1)
    dk = dims(k, True); res["kong"] = dict(dims=dk)
    for nm in ("crew", "driver", "extra_rider"):
        a = C3.Figure(nm, nm); a.pose(C3.neutral_pose(a), frame=1); a.pose(C3.ACTION.get(nm, C3.pose_scared)(a), frame=2)
        d = dims(a); r = dict(dims=d, h_model=a.h_model, scale=a.scale)
        r["height_vs_kong"] = d["height"] / dk["height"]
        if nm in PUPPET: r["puppet_height_vs_kong"] = PUPPET[nm]["stage_h"] / PUPPET["kong"]["stage_h"]
        r["clip_neutral"], r["gaps_neutral"] = clip(a, 1); r["clip_action"], r["gaps_action"] = clip(a, 2)
        if nm != "extra_rider":
            a.pose(C3.pose_scared(a) if nm == "crew" else C3.pose_slumped(a), frame=3); r["clip_pose3"], r["gaps_pose3"] = clip(a, 3)
        r["motion"] = motion(a)
        res[nm] = r
    res["kong"]["motion"] = motion(k)
    res["outline"] = outline()
    json.dump(res, open(os.path.join(OUT, "checks.json"), "w"), indent=1, default=float)
    print("\n== heights / proportions (3D | puppet)")
    for nm in ("kong", "crew", "driver", "extra_rider"):
        d = res[nm]["dims"]; p = PUPPET.get(nm, {})
        print("%-12s height %.3f m  vs Kong %.3f (puppet %s)  head D/H %.3f (puppet %s)  hairtop-chin/H %.3f  shoulders/D %.2f (puppet %s)  leg w/D %.2f (puppet %s)" % (
            nm, d["height"], d["height"] / dk["height"], ("%.3f" % (p["stage_h"] / 2.86)) if p else "-", d["head_ratio"], p.get("head_d", "-"), d["hair_top_to_chin_ratio"],
            d["shoulder_d"], p.get("shoulder_d", "-"), d["leg_d"], p.get("leg_d", "-")))
    print("\n== interpenetration (model mm)")
    for nm in ("crew", "driver", "extra_rider"):
        for kx in ("clip_neutral", "clip_action", "clip_pose3"):
            if kx in res[nm]: print(nm, kx, res[nm][kx] or "none", res[nm][kx.replace("clip", "gaps")])
    print("\n== motion library (walk 4, turn 180, walk 2 + idle + blink)")
    for nm in ("kong", "crew", "driver", "extra_rider"): print(nm, res[nm]["motion"])
    print("\n== outline", res["outline"])


if __name__ == "__main__":
    main()
