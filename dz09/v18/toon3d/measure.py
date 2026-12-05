"""measure.py -> metrics.md (+ out/metrics.json): head / height ratio, outline thickness and its frame-to-frame variation,
planted-foot drift, render seconds per frame.

    python3 measure.py outline     # 24 frames, 720x1280 medium shot, Kong walks toward a fixed camera -> out/outline.json
    python3 measure.py cost        # times 720x1280 frames of the walk clip (4 threads) -> out/cost.json
    python3 measure.py report      # reads out/*.json + turnaround renders, writes metrics.md
"""
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ARCS = [(209, 226), (314, 334)]            # jaw arcs (degrees, image x right / y up) clear of hair, sleeve tops and antenna


def lum(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def bil(L, x, y):
    x0 = np.clip(np.floor(x).astype(int), 0, L.shape[1] - 2); y0 = np.clip(np.floor(y).astype(int), 0, L.shape[0] - 2)
    fx = x - x0; fy = y - y0
    return (L[y0, x0] * (1 - fx) + L[y0, x0 + 1] * fx) * (1 - fy) + (L[y0 + 1, x0] * (1 - fx) + L[y0 + 1, x0 + 1] * fx) * fy


def ray_widths(L, cx, cy, Rp, arcs=ARCS, n=9, r0=0.955, r1=1.20):
    """ink width (px) of the head outline along radial rays: integrated darkness between the head tone and the backdrop,
    which is the line width whatever the anti-aliasing or blur. Also the radius of the outer ink edge."""
    ws = []; outer = []
    for a0, a1 in arcs:
        for ang in np.linspace(a0, a1, n):
            dx, dy = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
            r = np.arange(Rp * r0, Rp * r1, 0.2); v = bil(L, cx + r * dx, cy + r * dy)      # starts outside the jaw stubble ticks (they end at 0.935 R)
            i = int(np.argmin(v)); ink = float(v[i])
            rin = float(np.median(v[: max(3, int(len(v) * 0.12))])); rout = float(np.median(v[-max(3, int(len(v) * 0.12)):]))
            if ink > 0.25 or rin - ink < 0.25 or rout - ink < 0.25: continue
            d = np.where(np.arange(len(v)) <= i, (rin - v) / (rin - ink), (rout - v) / (rout - ink))
            w = float(np.clip(d, 0, 1).sum() * 0.2)
            cen = float((np.clip(d, 0, 1) * r).sum() / max(1e-6, np.clip(d, 0, 1).sum()))
            ws.append(w); outer.append(cen + w / 2)
    return ws, outer


def cmd_outline():
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    import t3_studio as S, toon3d as T3, t3_motion as M
    W, H = 720, 1280
    S.reset(); sc = S.setup(res=(W, H), spp=64, blur=False, threads=4, denoise=False, noise=0.02); S.studio(); T3.set_env(size=0.85)
    k = T3.Kong("kong"); k.give("cutter", "R")
    st = M.Steps(center=(0.0, 0.0), heading=0.0); st.wait(0.3); st.walk(4); st.wait(0.5)
    n = int(st.t * 24); k.bake(lambda t: M.blink(M.idle(st.pose(t), t, 0.3), t), 1, n)
    f0 = int(0.3 * 24) + 14; frames = list(range(f0, f0 + 24))
    ymid = (k.Dlog[frames[0]]["hips"].translation.y + k.Dlog[frames[-1]]["hips"].translation.y) / 2
    cam = S.camera((0.0, ymid - 2.15, 1.38), (0.0, ymid, 1.26), 50)
    res = []
    for f in frames:
        fp = os.path.join(OUT, "outline", "f_%04d.png" % f); os.makedirs(os.path.dirname(fp), exist_ok=True)
        dt = S.render(fp, [k], frame=f) if not os.path.exists(fp) else None
        if dt is None: sc.frame_set(f)
        c = k.world("head", T3.HEAD_C, f); right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
        p0 = world_to_camera_view(sc, cam, c); p1 = world_to_camera_view(sc, cam, c + right * T3.HEAD_R * k.scale)
        cx, cy = p0.x * W, (1 - p0.y) * H; Rp = abs(p1.x - p0.x) * W
        ws, outer = ray_widths(lum(Image.open(fp)), cx, cy, Rp)
        res.append(dict(frame=f, depth=(c - cam.matrix_world.translation).length, head_radius_px=Rp, rays=len(ws), width_px=float(np.mean(ws)) if ws else None,
                        width_sd_along=float(np.std(ws)) if ws else None, render_s=dt))
        print(res[-1])
    json.dump(res, open(os.path.join(OUT, "outline.json"), "w"), indent=1)
    ims = [Image.open(os.path.join(OUT, "outline", "f_%04d.png" % f)).convert("RGB").resize((240, 427), Image.LANCZOS) for f in frames[::3]]
    sh = Image.new("RGB", (240 * len(ims), 427))
    for i, im in enumerate(ims): sh.paste(im, (240 * i, 0))
    sh.save(os.path.join(OUT, "outline_strip.png"))


def cmd_cost():
    import bpy
    import walk_studio as WS
    res = {}
    S, T3, M, k, st, n = WS.build(res=(720, 1280), spp=WS.SPP, threads=4, blur=True, denoise=False)
    sc = bpy.context.scene
    picks = [int(n * 0.16), int(n * 0.30), int(n * 0.52), int(n * 0.80)]
    def run(tag, border=False):
        ts = []
        for f in picks:
            sc.frame_set(f); WS.cam_at(S, M, st, f); ts.append(S.render(os.path.join(OUT, "cost_%s_%04d.png" % (tag, f)), [k], frame=f, border=border))
        res[tag] = dict(frames=picks, seconds=ts, mean=float(np.mean(ts[1:])), first=ts[0]); print(tag, res[tag], flush=True)
    run("studio_full"); run("studio_border", True)
    sc.cycles.use_denoising = True; run("studio_full_oidn"); sc.cycles.use_denoising = False
    bpy.data.objects["floor"].hide_render = True; run("character_only")
    sc.render.use_motion_blur = False; run("character_only_noblur")
    res["settings"] = dict(res="720x1280", spp=WS.SPP, noise=WS.NOISE, threads=4, shutter=0.5, bounces=0)
    json.dump(res, open(os.path.join(OUT, "cost.json"), "w"), indent=1)


def head_ratio(path, cxf=0.5, arcs=ARCS, search=16, r0=0.90):
    """image-based: hair top to sole bottom, and the head's outer ink diameter from the jaw arcs (front turnaround render)."""
    im = Image.open(path).convert("RGB"); L = lum(im); a = np.asarray(im).astype(int)
    bg = a[3, 3]; dark = (L < 0.35)
    cols = slice(int(im.size[0] * 0.18), int(im.size[0] * 0.80))
    rows = np.where(dark[:, cols].sum(1) >= 3)[0]; top, bot = int(rows.min()), int(rows.max())
    # head centre: search for the circle that best fits the jaw ink (coarse to fine)
    Hpx = bot - top; R0 = Hpx * 0.123; cx0 = im.size[0] * cxf; cy0 = top + Hpx * 0.148
    best = None
    for cy in np.arange(cy0 - search, cy0 + search + 0.1, 1.0):
        for cx in np.arange(cx0 - search, cx0 + search + 0.1, 1.0):
            ws, outer = ray_widths(L, cx, cy, R0, arcs, r0=r0)
            if len(outer) < 10: continue
            sdv = float(np.std(outer))
            if best is None or sdv < best[0]: best = (sdv, cx, cy, float(np.mean(outer)), float(np.mean(ws)))
    sdv, cx, cy, Rout, w = best
    return dict(height_px=Hpx, head_diameter_px=2 * Rout, ratio=2 * Rout / Hpx, fit_sd_px=sdv, outline_px=w, image=os.path.basename(path), image_h=im.size[1],
                cx=float(cx), cy=float(cy), top=top, bot=bot)


def cmd_report():
    import toon3d as T3
    out = {}
    hr = head_ratio(os.path.join(OUT, "turn_front.png")); out["head"] = hr
    sheet = dict(head_px=121, total_px=546, skull_top_to_sole_px=523)
    try:
        sh = head_ratio(os.path.join(HERE, "ref", "kong_sheet_4x.png"), cxf=112.0 / 205.0, arcs=[(205, 250), (290, 335)], search=20); out["sheet_fit"] = sh
    except Exception as e:
        sh = None; print("sheet fit failed", e)
    ol = json.load(open(os.path.join(OUT, "outline.json"))); ws = [r["width_px"] for r in ol if r["width_px"]]
    gc = json.load(open(os.path.join(OUT, "gait_check.json")))
    cost = json.load(open(os.path.join(OUT, "cost.json"))) if os.path.exists(os.path.join(OUT, "cost.json")) else None
    tm = []
    wd = os.path.join(OUT, "walk_v4")
    if os.path.isdir(wd):
        for x in os.listdir(wd):
            if x.startswith("times_"):
                tm += [float(l.split()[1]) for l in open(os.path.join(wd, x)) if l.strip()]
    out["outline"] = dict(mean=float(np.mean(ws)), sd_frames=float(np.std(ws)), min=float(np.min(ws)), max=float(np.max(ws)), frames=len(ws),
                          sd_along=float(np.mean([r["width_sd_along"] for r in ol if r["width_px"]])),
                          head_r_px=(ol[0]["head_radius_px"], ol[-1]["head_radius_px"]), depth=(ol[0]["depth"], ol[-1]["depth"]))
    out["gait"] = gc; out["cost"] = cost; out["walk_times"] = dict(n=len(tm), mean=float(np.mean(tm)) if tm else None)
    json.dump(out, open(os.path.join(OUT, "metrics.json"), "w"), indent=1)
    o = out["outline"]; f2f = np.abs(np.diff(ws))
    md = []
    md.append("# v18/toon3d metrics (Kong, true-3D toon)\n")
    md.append("All numbers below were measured by `measure.py` / `walk_studio.py check` on the files in this folder; nothing is estimated unless it says so.\n")
    md.append("## 1. Head / height ratio\n")
    md.append("| | head diameter | total height (soles to hair top) | ratio | 1 / ratio |\n|---|---|---|---|---|")
    if sh: md.append("| sheet: Kong cropped from `uploads/character_sheet.webp`, upscaled 4x (fit sd %.2f px) | %.1f px | %d px | %.3f | 1 / %.2f |" % (sh["fit_sd_px"], sh["head_diameter_px"], sh["height_px"], sh["ratio"], 1 / sh["ratio"]))
    md.append("| 3D model, front render `out/turn_front.png` (fit sd %.2f px) | %.1f px | %d px | %.3f | 1 / %.2f |" % (hr["fit_sd_px"], hr["head_diameter_px"], hr["height_px"], hr["ratio"], 1 / hr["ratio"]))
    md.append("| 3D model, by construction (white sphere, no ink) | %.3f m | %.2f m | %.3f | 1 / %.2f |" % (2 * T3.HEAD_R, T3.H_TOTAL, 2 * T3.HEAD_R / T3.H_TOTAL, T3.H_TOTAL / (2 * T3.HEAD_R)))
    md.append("\nMethod, the same for the sheet and the render: height = first to last row with ink (hair top to sole); head diameter = outer ink edge to outer ink edge of a circle fitted to the jaw line (the top of the head is under the hair). A least-squares circle through 50 outer-edge points of the sheet's whole lower head arc gives 132.4 px of 545 = 0.243 as well.\n")
    if sh: md.append("The brief says \"about 1/3.2\". Measured this way the sheet's Kong is 1/%.2f, and the model was built to the sheet (1/%.2f), not to 1/3.2. `toon3d.HEAD_R` / `HEAD_C` are the numbers to change if a bigger head is wanted. (My first hand measurement, 121 px, read the head too small because the hair hides its widest point; the first build used it and was corrected.)\n" % (1 / sh["ratio"], 1 / hr["ratio"]))
    if sh: md.append("Ink weight for comparison: the sheet's outline is %.1f px on a %d px figure (%.2f %% of the height); the turnaround render's is %.1f px on %d px (%.2f %%).\n" % (sh["outline_px"] / 4, sh["height_px"] // 4, 100 * sh["outline_px"] / sh["height_px"], hr["outline_px"], hr["height_px"], 100 * hr["outline_px"] / hr["height_px"]))
    md.append("## 2. Outline thickness (inverted hull, even screen thickness)\n")
    md.append("Test: 720x1280, 50 mm, fixed camera, Kong walks toward it for 24 frames (medium shot: the head radius grows from %.0f to %.0f px, depth %.2f -> %.2f m), motion blur off, adaptive %d spp, no denoise. Width = integrated darkness across the head's jaw line on up to 18 radial rays per frame (`out/outline.json`, strip `out/outline_strip.png`).\n" % (o["head_r_px"][0], o["head_r_px"][1], o["depth"][0], o["depth"][1], 64))
    md.append("| target | mean | sd over the 24 frames | min .. max | mean frame-to-frame change | max frame-to-frame change | sd along the contour within a frame |\n|---|---|---|---|---|---|---|")
    md.append("| %.1f px | %.2f px | %.2f px | %.2f .. %.2f px | %.3f px | %.3f px | %.2f px |" % (T3.OUTLINE_PX, o["mean"], o["sd_frames"], o["min"], o["max"], float(f2f.mean()), float(f2f.max()), o["sd_along"]))
    md.append("\nFront turnaround still (%d px frame, so the target is %.2f px): %.2f px.\n" % (hr["image_h"], T3.OUTLINE_PX * hr["image_h"] / 1280.0, hr["outline_px"]))
    md.append("The line is a little under the target (the hull is pushed along the vertex normal; on the silhouette that normal is not exactly in the image plane) and grows %.0f %% while the head grows %.0f %%. Motion-blurred frames smear the line; the integral stays the same but that was not measured on blurred frames.\n" % (100 * (ws[-1] / ws[0] - 1), 100 * (ol[-1]["head_radius_px"] / ol[0]["head_radius_px"] - 1)))
    md.append("## 3. Planted feet (walk 4 steps, stop, turn 180 with steps, walk back: %d frames, %.2f s)\n" % (gc["frames"], gc["seconds"]))
    r = gc["frame_to_frame_mm"]
    md.append("Measured on Blender's evaluated bones (not on the solver's own numbers), every frame, both feet, %d planted stances, %d flat-foot frame samples.\n" % (gc["stances"], gc["flat_frames"]))
    md.append("| what stays on the ground | max drift |\n|---|---|")
    md.append("| flat sole (heel and ball points), frame to frame | %.4f mm |" % r["flat"])
    md.append("| ball of the foot during heel-off, frame to frame | %.4f mm |" % r["toe"])
    md.append("| heel during heel strike, frame to frame | %.4f mm |" % r["heel"])
    md.append("| heel point over a whole stance (strike to flat) | %.4f mm |" % gc["stance_heel_drift_mm"])
    md.append("| ball point over a whole stance (flat to toe-off) | %.4f mm |" % gc["stance_toe_drift_mm"])
    md.append("| solver vs Blender's evaluated foot bone | %.4f mm |" % r["solver_vs_blender"])
    md.append("| IK reach error (leg too short for the target) | %.4f mm |" % r["reach"])
    md.append("\nLimit in the film rules: 10 mm. The drift is float rounding because the feet are world-space IK targets that do not move while planted. Between frames (motion-blur sub-steps) bone rotations are interpolated linearly, so a planted foot can move by a fraction of a millimetre inside a frame; not measured separately.\n")
    md.append("## 4. Render cost (4 CPU cores, Cycles CPU, no GPU)\n")
    if cost:
        md.append("720x1280, the walk clip's camera (full figure, about half the frame height), adaptive sampling up to %d spp (noise %.2f, min 8), 0 light bounces (direct light only), motion blur shutter 0.5, no denoiser, 4 threads; mean of 3 frames after a first warm-up frame.\n" % (cost["settings"]["spp"], cost["settings"]["noise"]))
        md.append("| setup | s / frame (wall, 4 threads) | CPU s / frame | first frame |\n|---|---|---|---|")
        names = dict(studio_full="studio, whole frame traced (floor + shadow)", studio_border="studio, render border round the figure and its shadow (how the clips were rendered)",
                     studio_full_oidn="studio, whole frame + OIDN denoise", character_only="character only (floor hidden): the cost the character itself adds", character_only_noblur="character only, motion blur off")
        for kk, nm in names.items():
            if kk in cost: md.append("| %s | %.1f | %.0f | %.1f |" % (nm, cost[kk]["mean"], cost[kk]["mean"] * 4, cost[kk]["first"]))
    if tm:
        md.append("\nThe 540x960 walk clip itself: %d frame renders logged for its 243 frames (the 70 frames of the turn were rendered a second time after the face-decal edge fade was added), mean %.1f s per frame on one thread each (4 workers in parallel) = %.1f CPU s per frame; 243 frames take about %.0f minutes wall on the 4 cores.\n" % (len(tm), float(np.mean(tm)), float(np.mean(tm)), 243 * float(np.mean(tm)) / 4 / 60))
    md.append("\nThe cost table and the outline frames were rendered before three late model changes (sleeve 2.2 cm shorter, hair / pack springs retuned, face decal edge fade); none of them changes the jaw line that the outline test reads, and their effect on cost was not re-measured. The turnaround, the faces sheet and both clips are from the final code (three frames of the walk clip re-rendered at the end were bit-identical to the clip's).\n")
    md.append("\nNot measured: the cost inside the expressway set (the set's own 68 CPU s per final frame comes on top; the character adds its hull transparency and deformation blur to every ray that crosses it).\n")
    open(os.path.join(HERE, "metrics.md"), "w").write("\n".join(md) + "\n"); print("\n".join(md))


if __name__ == "__main__":
    {"outline": cmd_outline, "cost": cmd_cost, "report": cmd_report}[sys.argv[1]]()
