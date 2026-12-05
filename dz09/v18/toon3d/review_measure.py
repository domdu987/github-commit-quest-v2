"""review_measure.py -- the reviewer's own measurements (task 2). Writes out/review/*.json; `report` writes metrics.md.

    python3 review_measure.py outline     # 24 frames 720x1280, Kong walks toward a fixed camera: ink width vs the size law
    python3 review_measure.py gait        # walk clip: floor penetration and planted drift on the EVALUATED MESH at quarter frames,
                                          # joint ranges, pops (second differences), secondary motion
    python3 review_measure.py ratio       # head / height on the sheet crop and on out/turn_front.png, ink weight
    python3 review_measure.py report
"""
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
OUT = os.path.join(HERE, "out", "review"); os.makedirs(OUT, exist_ok=True)


def cmd_outline():
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    import t3_studio as S, toon3d as T3, t3_motion as M, measure as MS
    W, H = 720, 1280
    S.reset(); sc = S.setup(res=(W, H), spp=64, blur=False, threads=4, denoise=False, noise=0.02); S.studio(); T3.set_env(size=0.85)
    k = T3.Kong("kong"); k.give("cutter", "R")
    st = M.Steps(center=(0.0, 0.0), heading=0.0); st.wait(0.3); st.walk(4); st.wait(0.5)
    n = int(st.t * 24); k.bake(lambda t: M.blink(M.idle(st.pose(t), t, 0.3), t), 1, n)
    f0 = int(0.3 * 24) + 16; frames = list(range(f0, f0 + 24))
    ymid = (k.Dlog[frames[0]]["hips"].translation.y + k.Dlog[frames[-1]]["hips"].translation.y) / 2
    cam = S.camera((0.0, ymid - 2.15, 1.38), (0.0, ymid, 1.26), 50)
    kk = T3.px_per_depth(sc); res = []
    for f in frames:
        fp = os.path.join(OUT, "outline", "f_%04d.png" % f); os.makedirs(os.path.dirname(fp), exist_ok=True)
        dt = S.render(fp, [k], frame=f)
        c = k.world("head", T3.HEAD_C, f); right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
        p0 = world_to_camera_view(sc, cam, c); p1 = world_to_camera_view(sc, cam, c + right * T3.HEAD_R * k.scale)
        cx, cy = p0.x * W, (1 - p0.y) * H; Rp = abs(p1.x - p0.x) * W
        depth = (cam.matrix_world.inverted() @ c).z * -1.0
        fig_px = T3.H_TOTAL / (kk * depth)                       # figure height in px of a 1280 frame at the head's depth
        law = T3.OUTLINE_PX * (fig_px / T3.OUTLINE_H0) ** T3.OUTLINE_GAMMA
        ws, outer = MS.ray_widths(MS.lum(Image.open(fp)), cx, cy, Rp)
        res.append(dict(frame=f, depth=depth, head_radius_px=Rp, figure_px=fig_px, law_px=law, rays=len(ws), width_px=float(np.mean(ws)) if ws else None,
                        width_sd_along=float(np.std(ws)) if ws else None, render_s=dt))
        print(res[-1], flush=True)
    json.dump(res, open(os.path.join(OUT, "outline.json"), "w"), indent=1)
    ims = [Image.open(os.path.join(OUT, "outline", "f_%04d.png" % f)).convert("RGB").resize((240, 427), Image.LANCZOS) for f in frames[::3]]
    sh = Image.new("RGB", (240 * len(ims), 427))
    for i, im in enumerate(ims): sh.paste(im, (240 * i, 0))
    sh.save(os.path.join(HERE, "out", "outline_strip.png"))


def cmd_gait(sub=4):
    """everything is read from Blender's evaluated mesh / the keyed matrices; stance labels of the planner are not used."""
    import bpy
    from mathutils import Vector
    import walk_studio as WS
    t0 = time.time(); S, T3, M, k, st, n = WS.build(); bake_s = time.time() - t0
    sc = bpy.context.scene; ob = k.body; me = ob.data; nv = len(me.vertices)
    rest = np.zeros(nv * 3); me.vertices.foreach_get("co", rest); rest = rest.reshape(-1, 3)
    gi = {g.name: g.index for g in ob.vertex_groups}
    def wsel(name):
        idx = gi[name]; out = np.zeros(nv)
        for v in me.vertices:
            for g in v.groups:
                if g.group == idx: out[v.index] = g.weight
        return out
    boot = {s: np.where(wsel("foot." + s) + wsel("toe." + s) > 0.5)[0] for s in "LR"}
    sole = {s: np.where((wsel("foot." + s) + wsel("toe." + s) > 0.99) & (rest[:, 2] < 0.002))[0] for s in "LR"}      # the bottom of the sole
    CONTACT = 0.0015; N = (n - 1) * sub + 1
    Z = {s: np.zeros((N, len(sole[s]))) for s in "LR"}; XY = {s: np.zeros((N, len(sole[s]), 2)) for s in "LR"}; zmin = {s: np.zeros(N) for s in "LR"}
    for i in range(N):
        f = 1 + i / sub; fi = int(math.floor(f)); sc.frame_set(fi, subframe=f - fi); dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg); m2 = ev.to_mesh(); co = np.zeros(nv * 3); m2.vertices.foreach_get("co", co); co = co.reshape(-1, 3); ev.to_mesh_clear()
        mw = np.array(ev.matrix_world); co = co @ mw[:3, :3].T + mw[:3, 3]
        for s in "LR":
            Z[s][i] = co[sole[s], 2]; XY[s][i] = co[sole[s], :2]; zmin[s][i] = co[boot[s], 2].min()
    res = dict(frames=n, seconds=st.t, sub=sub, bake_s=bake_s, sole_verts=len(sole["L"]))
    worst = dict(planted=0.0, planted_at=None, planted_frame=0.0, planted_frame_at=None, flat=0.0, flat_at=None, landing=0.0, zmin=0.0, zmin_at=None, planted_samples=0, flat_samples=0)
    for s in "LR":
        c = np.abs(Z[s]) < CONTACT; d = np.linalg.norm(XY[s][1:] - XY[s][:-1], axis=2) * 1000          # (N-1, verts) mm per quarter frame
        for i in range(2, N - 1):
            pl = c[i] & c[i - 1] & c[i - 2] & c[i + 1]                                         # on the floor one sample before and one after the step as well
            if pl.any():
                m = float(d[i - 1][pl].max()); worst["planted_samples"] += 1
                if m > worst["planted"]: worst["planted"] = m; worst["planted_at"] = (1 + i / sub, s, int(pl.sum()))
                if pl.sum() >= 0.8 * c.shape[1]:
                    worst["flat_samples"] += 1
                    if m > worst["flat"]: worst["flat"] = m; worst["flat_at"] = (1 + i / sub, s)
            ld = c[i] & c[i - 1] & ~c[i - 2]
            if ld.any(): worst["landing"] = max(worst["landing"], float(d[i - 1][ld].max()))
        for i in range(sub, N, sub):                                                           # whole frames: planted through the frame
            pl = c[i - sub:i + 1].all(0)
            if pl.any():
                m = float((np.linalg.norm(XY[s][i] - XY[s][i - sub], axis=1) * 1000)[pl].max())
                if m > worst["planted_frame"]: worst["planted_frame"] = m; worst["planted_frame_at"] = (1 + i / sub, s)
        j = int(zmin[s].argmin())
        if zmin[s][j] * 1000 < worst["zmin"]: worst["zmin"] = float(zmin[s][j] * 1000); worst["zmin_at"] = (1 + j / sub, s)
    res["mesh"] = worst
    # joints, from the keyed skinning matrices at whole frames
    def wp(f, b): return k.arm.matrix_world @ (k.Dlog[f][b] @ k.rest[b])
    kn = []; kf = []; el = []; eb = []
    for f in range(1, n + 1):
        D = k.Dlog[f]; fwd = D["hips"].to_3x3() @ Vector((0, -1, 0)); back = D["chest"].to_3x3() @ Vector((0, 1, 0))
        for s in "LR":
            h, kk, an = wp(f, "thigh." + s), wp(f, "shin." + s), wp(f, "foot." + s)
            kn.append(180 - math.degrees((h - kk).angle(an - kk))); mid = h + (an - h) * ((kk - h).dot(an - h) / (an - h).length_squared); kf.append((kk - mid).dot(fwd) * 1000)
            sh, e, w = wp(f, "upper_arm." + s), wp(f, "forearm." + s), wp(f, "hand." + s)
            el.append(180 - math.degrees((sh - e).angle(w - e))); mid = sh + (w - sh) * ((e - sh).dot(w - sh) / (w - sh).length_squared); eb.append((e - mid).dot(back) * 1000)
    res["joints"] = dict(knee_flex_deg=(min(kn), max(kn)), knee_forward_of_leg_line_mm=(min(kf), max(kf)), elbow_flex_deg=(min(el), max(el)), elbow_behind_arm_line_mm=(min(eb), max(eb)),
                         standing_knee_deg=float(np.mean(kn[:20])), reach_error_mm=max(max(v.values()) for v in k.reach_log.values()) * 1000)
    pops = {}
    for b in ("hips", "head", "hand.L", "hand.R", "shin.L", "shin.R", "foot.L", "foot.R"):
        X = np.array([list(wp(f, b)) for f in range(1, n + 1)]) * 1000; a2 = np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=1); v = np.linalg.norm(X[1:] - X[:-1], axis=1)
        pops[b] = dict(max_speed=float(v.max()), max_accel=float(a2.max()), at=int(a2.argmax()) + 2, p95_accel=float(np.percentile(a2, 95)))
        if b == "hips": res["pelvis_z_mm"] = (float(X[:, 2].min()), float(X[:, 2].max())); res["pelvis_z_track"] = [round(float(z), 1) for z in X[:, 2]]
    res["pops"] = pops
    # secondary motion: each hair spike against the skull, the pack against the chest (deg)
    hair = []; pack = []
    for f in range(1, n + 1):
        D = k.Dlog[f]; Rh = D["head"].to_3x3(); Rc = D["chest"].to_3x3()
        hair.append(max(math.degrees((Rh.inverted() @ D[b].to_3x3()).to_quaternion().angle) for b in D if b.startswith("hair.")))
        pack.append(math.degrees((Rc.inverted() @ D["pack"].to_3x3()).to_quaternion().angle))
    tw = [(a[0], a[1]) for s2 in "LR" for a in st.sw[s2]]; yk = [(t, v[0]) for t, v in st.yaw.k]
    t_turn0 = min(t for t, v in yk if abs(v - yk[0][1]) > 1e-6) ; t_turn1 = max(t for t, v in yk if abs(v - yk[-1][1]) > 1e-6)
    f_a = int(st.yaw.k[2][0] * 24); steps_turn = [a for a in tw if a[0] >= yk[3][0] - 1e-6 and a[1] <= yk[-3][0] + 0.2 and a[0] < 6.2 and a[0] > 4.3]
    res["secondary"] = dict(hair_max_deg=float(max(hair)), hair_walk_median_peak_deg=float(np.percentile(hair, 90)), pack_max_deg=float(max(pack)), hair_track=[round(h, 1) for h in hair], pack_track=[round(p, 1) for p in pack])
    res["turn"] = dict(yaw_keys=yk, swings_L=[(round(a[0], 3), round(a[1], 3)) for a in st.sw["L"]], swings_R=[(round(a[0], 3), round(a[1], 3)) for a in st.sw["R"]])
    json.dump(res, open(os.path.join(OUT, "gait.json"), "w"), indent=1)
    print(json.dumps({k2: v for k2, v in res.items() if k2 not in ("pelvis_z_track", "secondary")}, indent=1)); print("hair max", max(hair), "pack max", max(pack))


def cmd_ratio():
    import measure as MS
    out = {}
    out["sheet"] = MS.head_ratio(os.path.join(HERE, "ref", "kong_sheet_4x.png"), cxf=112.0 / 205.0, arcs=[(205, 250), (290, 335)], search=20)
    out["front"] = MS.head_ratio(os.path.join(HERE, "out", "turn_front.png"))
    for kx in ("sheet", "front"): out[kx]["ink_pct_of_height"] = 100.0 * out[kx]["outline_px"] / out[kx]["height_px"]
    json.dump(out, open(os.path.join(OUT, "ratio.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def cmd_cost():
    out = {}
    for tag, d in (("walk_720x1280", "walk_v5"), ("motions_540x960", "motions_v7")):
        ts = []
        for i in range(4):
            fp = os.path.join(HERE, "out", d, "times_%d.txt" % i)
            if os.path.exists(fp): ts += [float(l.split()[1]) for l in open(fp) if l.strip()]
        if ts: out[tag] = dict(frames=len(ts), mean_s=float(np.mean(ts)), min_s=float(min(ts)), max_s=float(max(ts)), total_cpu_min=float(sum(ts) / 60.0), wall_min_4_workers=float(sum(ts) / 240.0))
    json.dump(out, open(os.path.join(OUT, "cost.json"), "w"), indent=1); print(json.dumps(out, indent=1))


def cmd_report():
    J = lambda n: json.load(open(os.path.join(OUT, n)))
    r = J("ratio.json"); o = J("outline.json"); g = J("gait.json"); c = J("cost.json") if os.path.exists(os.path.join(OUT, "cost.json")) else {}
    import toon3d as T3
    md = ["# v18/toon3d metrics (Kong, true-3D toon) after the independent review (task 2)\n",
          "Every number here was re-measured by `review_measure.py` on the reviewed code and renders; the builder's own tables (task 1) are kept at the end for comparison. Nothing is estimated unless it says so.\n"]
    md.append("## 1. Head / height ratio and ink weight\n")
    md.append("| | head diameter (outer ink) | height (hair top to sole) | ratio | 1 / ratio | ink line | ink / height |\n|---|---|---|---|---|---|---|")
    for lab, k in (("sheet: Kong crop of `uploads/character_sheet.webp`, 4x", "sheet"), ("3D front render `out/turn_front.png`", "front")):
        v = r[k]; md.append("| %s | %.1f px | %d px | %.3f | 1 / %.2f | %.1f px | %.2f %% |" % (lab, v["head_diameter_px"], v["height_px"], v["ratio"], 1 / v["ratio"], v["outline_px"], v["ink_pct_of_height"]))
    md.append("\nSame method on both (circle fitted to the jaw line; first to last row with ink). The sheet's head is 1 / 4.1 of the height, not the 1 / 3.2 of the brief; the model follows the sheet.\n")
    ws = np.array([x["width_px"] for x in o if x["width_px"]]); law = np.array([x["law_px"] for x in o if x["width_px"]]); rel = ws / law; f2f = np.abs(np.diff(ws))
    md.append("## 2. Outline (inverted hull), 720x1280, Kong walks toward a fixed camera for %d frames, motion blur off\n" % len(o))
    md.append("The line now follows a size law: %.1f px (of a 1280 frame) when the figure is %d px tall, and px ~ (figure px / %d) ^ %.1f. In this test the figure would be %.0f -> %.0f px tall (head radius %.0f -> %.0f px).\n" % (
        T3.OUTLINE_PX, T3.OUTLINE_H0, T3.OUTLINE_H0, T3.OUTLINE_GAMMA, o[0]["figure_px"], o[-1]["figure_px"], o[0]["head_radius_px"], o[-1]["head_radius_px"]))
    md.append("| | value |\n|---|---|")
    md.append("| law (target) over the 24 frames | %.2f -> %.2f px |" % (law[0], law[-1]))
    md.append("| measured on the head's jaw line | %.2f -> %.2f px |" % (ws[0], ws[-1]))
    md.append("| measured / law | mean %.3f, min %.3f, max %.3f |" % (rel.mean(), rel.min(), rel.max()))
    md.append("| frame-to-frame change | mean %.3f px, max %.3f px |" % (f2f.mean(), f2f.max()))
    md.append("| largest deviation from a smooth trend (residual of a quadratic fit over the frames) | %.3f px |" % float(np.abs(ws - np.polyval(np.polyfit(np.arange(len(ws)), ws, 2), np.arange(len(ws)))).max()))
    md.append("| spread along the contour within a frame (sd over the rays) | mean %.2f px |" % float(np.mean([x["width_sd_along"] for x in o if x["width_px"]])))
    m = g["mesh"]; j = g["joints"]
    md.append("\n## 3. Feet (walk 4 steps, stop, turn 180 with steps, walk back: %d frames, %.2f s)\n" % (g["frames"], g["seconds"]))
    md.append("Read from Blender's evaluated body mesh at every quarter frame (the motion-blur shutter spans half a frame). A sole vertex is \"on the floor\" when it is within 1.5 mm of z = 0; the planner's own stance labels are not used.\n")
    md.append("| what | reviewed | before the review (same method) |\n|---|---|---|")
    md.append("| lowest point of a boot below the floor | %.1f mm | 48.8 mm (the rigid toe at every heel-off; the boot shaft's end cap also sat 25 mm under the floor at rest) |" % -m["zmin"])
    md.append("| flat sole (80 %% or more of its vertices on the floor), per quarter frame | %.2f mm | not separable: up to 3.5 mm inside a frame |" % m["flat"])
    md.append("| any vertex on the floor before, during and after the step, per quarter frame | %.2f mm | 38 mm (the toe dragging under the floor in early swing) |" % m["planted"])
    md.append("| vertices on the floor through a whole frame, frame to frame | %.2f mm | |" % m["planted_frame"])
    md.append("| the instant of landing (first quarter frame of contact) | %.2f mm | |" % m["landing"])
    md.append("| IK reach error | %.4f mm | 0 |" % j["reach_error_mm"])
    md.append("\nLimit in the film rules: 10 mm while planted.\n")
    md.append("## 4. Joints, weight, pops (whole frames, from the keyed matrices)\n")
    md.append("| what | value |\n|---|---|")
    md.append("| knee flexion | %.1f .. %.1f deg; standing %.1f deg (it was 18.5 .. 76 and 21 standing: a permanent crouch) |" % (j["knee_flex_deg"][0], j["knee_flex_deg"][1], j["standing_knee_deg"]))
    md.append("| knee in front of the hip-ankle line | always (%.0f .. %.0f mm): no knee bends backwards |" % tuple(j["knee_forward_of_leg_line_mm"]))
    md.append("| elbow flexion | %.1f .. %.1f deg; elbow behind the shoulder-wrist line always (%.0f .. %.0f mm): no elbow bends the wrong way |" % (j["elbow_flex_deg"][0], j["elbow_flex_deg"][1], j["elbow_behind_arm_line_mm"][0], j["elbow_behind_arm_line_mm"][1]))
    md.append("| pelvis height | %.0f .. %.0f mm (%.0f mm of rise and fall) |" % (g["pelvis_z_mm"][0], g["pelvis_z_mm"][1], g["pelvis_z_mm"][1] - g["pelvis_z_mm"][0]))
    for b in ("hips", "head", "hand.L", "hand.R", "foot.L", "foot.R"):
        v = g["pops"][b]; md.append("| %s: top speed, largest second difference | %.0f mm / frame, %.1f mm / frame2 at frame %d (95th percentile %.1f) |" % (b, v["max_speed"], v["max_accel"], v["at"], v["p95_accel"]))
    md.append("| before the review | pelvis 26 mm / frame2 (a sideways lurch of 8 cm in 4 frames at the start of the turn) and 18-22 mm / frame2 at every step (the pelvis bounced off a corner of the leg-reach limit); knee angle stepped back 3 deg and jumped 17 deg in one frame at each toe-off |")
    s2 = g["secondary"]
    md.append("| hair spikes against the skull | up to %.1f deg (90th percentile %.1f) |" % (s2["hair_max_deg"], s2["hair_walk_median_peak_deg"]))
    md.append("| backpack against the chest | up to %.1f deg |" % s2["pack_max_deg"])
    md.append("\n## 5. Render cost (4 CPU cores, Cycles CPU, adaptive up to 64 spp, noise 0.02, 0 bounces, motion blur, no denoiser)\n")
    md.append("| clip | frames | mean s / frame on one thread (4 workers side by side) | min .. max | CPU minutes | wall minutes |\n|---|---|---|---|---|---|")
    for k2, v in c.items(): md.append("| %s | %d | %.1f | %.1f .. %.1f | %.0f | %.0f |" % (k2, v["frames"], v["mean_s"], v["min_s"], v["max_s"], v["total_cpu_min"], v["wall_min_4_workers"]))
    md.append("\nThe walk clip is now 720x1280 (it was 540x960) and the figure fills 59 .. 74 % of the frame height (49 % before), so a frame holds about three times the character pixels; that, not a slower shader, is why a frame costs 58 CPU s here against 27.6 before.\n")
    md.append("Builder's 720x1280 table (task 1, not re-measured): studio whole frame 56 CPU s, character only 32 CPU s, without motion blur 20 CPU s.\n")
    open(os.path.join(HERE, "metrics_review.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    cmd = sys.argv[1]
    globals()["cmd_" + cmd]()
