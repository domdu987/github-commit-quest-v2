"""fast/mk_report.py -- writes speed_report.md from analysis.json (analyse.py) and the single-frame experiment numbers (exp/*.json, typed in below)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); A = json.load(open(os.path.join(HERE, "analysis.json")))
W = json.load(open(os.path.join(HERE, "wall.json"))) if os.path.exists(os.path.join(HERE, "wall.json")) else None
NOTES = open(os.path.join(HERE, "visual_notes.md")).read() if os.path.exists(os.path.join(HERE, "visual_notes.md")) else "(not written)"
mix = dict(A=92, B=81, C=67)
import glob, cv2, numpy as np
def _logs(d):
    L_ = {}
    for p in sorted(glob.glob(os.path.join(HERE, "exp", d, "log_*.jsonl"))):
        for l in open(p):
            r = json.loads(l); L_[r["g"]] = r
    return L_
PF, PR = _logs("t_fast"), _logs("t_ref")
PAIR = sorted(g for g in PF if g in PR)
ratio = {}
for s_ in "ABC":
    gs = [g for g in PAIR if PF[g]["shot"] == s_]
    if gs: ratio[s_] = sum(PF[g]["cpu"] for g in gs) / sum(PR[g]["cpu"] for g in gs)
def _mad(d, g):
    a = cv2.imread(os.path.join(HERE, "exp", d, "f_%04d.png" % (g + 1))); b = cv2.imread(os.path.join(HERE, "..", "film_b", "out", "final_720x1280_H_v2", "f_%04d.png" % (g + 1)))
    return float(np.abs(a.astype(np.float32) - b.astype(np.float32)).mean())
ref = sum(A[s]["ref_all"]["total"] * mix[s] for s in "ABC") / 240.0; fast = sum(A[s]["fast"]["total"] * mix[s] for s in "ABC") / 240.0
fastp = sum(A[s]["ref_all"]["total"] * ratio[s] * mix[s] for s in "ABC") / 240.0 if len(ratio) == 3 else None
eff = W["eff"] if W else 0.87
L = []; P = L.append
P("# toon-3D test clip: how much faster without a visible loss (measured 2026-12-03)\n")
P("Machine: 4 CPU cores, no GPU, Blender 5.3 bpy headless, Cycles CPU, 1 thread per process. All times are process CPU seconds (rusage) unless marked wall. Anything marked *estimate* is not measured.\n")
P("## Result\n")
P("| shot | frames compared | pass | before (runB, reference logs, all frames of the shot) | before (same frames only) | after (fast path) | change |\n|---|---|---|---|---|---|---|")
for s in "ABC":
    r = A[s]; ra = r["ref_all"]; rs = r["ref_same"]; f = r["fast"]
    for k, nm in (("set", "set"), ("kong", "Kong"), ("post", "join + post"), ("total", "**total**")):
        fv = f[k]; extra = ""
        P("| %s | %d | %s | %.1f | %.1f | %.1f | %+.0f %% |" % (s, r["n"], nm, ra[k], rs[k], fv, (fv / rs[k] - 1) * 100))
P("")
P("The fast total also contains the Python staging (pose, camera, lights, face decal): %.2f / %.2f / %.2f CPU s per frame in A / B / C; runB's logged total does not include it (it is outside its timers)." % tuple(A[s]["fast"]["stage"] for s in "ABC"))
P("")
P("Clip mix (92 A + 81 B + 67 C frames): **%.1f -> %.1f CPU s per frame, %.2fx faster (-%.0f %%)**. The A and B figures come from 12 frames each, C from all 67.\n" % (ref, fast, ref / fast, (1 - fast / ref) * 100))
P("**Load matters for these numbers.** The 91 fast frames above were rendered by 6 processes on the 4 cores (4 for C, 1 for A, 1 for B), the reference by 4 processes: the fast CPU seconds are inflated by the oversubscription. To get a like-for-like figure, 6 frames (2 per shot) were rendered again in 4 processes on 4 cores, two processes at the fast settings and two at the runB settings (`--reference`), at the same time:\n")
if PAIR:
    P("| g | shot | runB settings: set / Kong / post / total | fast: set / Kong / post / total | fast / runB | runB-settings frame vs approved frame (MAD) |\n|---|---|---|---|---|---|")
    for g in PAIR:
        r_, f_ = PR[g], PF[g]
        P("| %d | %s | %.1f / %.1f / %.1f / %.1f | %.1f / %.1f / %.1f / %.1f | %.2f | %.3f |" % (g, f_["shot"], r_["cpu_set"], r_["cpu_kong"], r_["cpu_post"], r_["cpu"], f_["cpu_set"], f_["cpu_kong"], f_["cpu_post"], f_["cpu"], f_["cpu"] / r_["cpu"], _mad("t_ref", g)))
    P("")
    P("Totals here include the Python staging for both columns. Per shot, fast / runB: " + ", ".join("%s %.2f" % (k, v) for k, v in sorted(ratio.items())) + ". Applied to the reference logs' per-shot means and the clip mix: **%.1f -> %.1f CPU s per frame, %.2fx faster (-%.0f %%)** (*estimate*: 2 frames per shot scaled to the shot means).\n" % (ref, fastp, ref / fastp, (1 - fastp / ref) * 100))
P("Two things to read from this table. (1) The six runB-settings frames are bit-identical to the approved frames, yet they cost 12-22 %% more CPU seconds here than the approved render logged for the same frames (g20 56.4, g60 59.3, g113 72.8, g134 70.1, g200 53.3, g220 56.8). I did not find out why (machine slower at this hour, or something in my wrapper; runB itself was not re-run because it writes into film_b). (2) Because of that, the first table (today's fast frames against the earlier logs) understates the gain; the ratio measured side by side is 0.70-0.73. The two reference processes ran their last frame (C) after the fast processes had finished, with two cores idle, which if anything flatters the runB column for C.\n")
P("### Wall time on 4 cores (*estimate*: frames x CPU s per frame of the clip mix / (4 cores x parallel efficiency) + start-up)\n")
if W: P("Parallel efficiency measured on this run: %.2f (%.0f CPU s of frame work + start-up in %.0f s wall on 4 cores; 6 processes ran on the 4 cores and two experiment processes were still finishing during the first minutes, so this is on the low side). cost.md measured 0.87 for the reference render; the table uses 0.87 for both columns so that they compare.\n" % (W["eff"], W["cpu"], W["wall"]))
P("| piece | frames | before, wall h | after, wall h (from the 91-frame run, 6 processes) | after, wall h (from the like-for-like run) | saved |\n|---|---|---|---|---|---|")
for nm, n in (("hook", 1280), ("scene 02", 1776)):
    b = n * ref / (4 * 0.87) / 3600; a_ = n * fast / (4 * 0.87) / 3600; a2 = n * (fastp or fast) / (4 * 0.87) / 3600
    P("| %s | %d | %.1f | %.1f | %.1f | %.1f to %.1f h |" % (nm, n, b, a_, a2, b - a_, b - a2))
P("\nThese assume the same shot mix and one character as this clip. Start-up (set build about 6.5 s + pose bake, about 15 s per worker process) is not in the table.\n")
P("## What the fast path changes (runFast.py defaults)\n")
P("1. **Set pass 4 samples instead of 6** (`--set-spp 4`). Cycles itself reports `Sample 0/6` for the set pass: the notes say 5, but `beauty.setup_render` leaves beauty6's 6 in place. Measured on single frames: C g200 43.5 -> 29.7 CPU s, B g134 35.6 -> 24.6.")
P("2. **Kong pass 32 samples instead of 64** (`--kspp 32`, adaptive threshold 0.02 and min 8 unchanged). B g134 38.7 -> 27.4, A g60 20.9 -> 17.2.")
P("3. **Tight border for the Kong pass** (`--tight 1`): the render border comes from his evaluated meshes (+ 3.5 %% margin + shutter travel) instead of padded bone boxes. Pixel-identical (g200: MAD 0.000 against the padded border at 64 spp), border area in C 0.67 -> 0.26 of the frame, Kong pass 12.5 -> 10.7 CPU s. The join checks that no alpha touches the border's inner edge (`border_clip` in the log; maximum over all 91 frames: %s)." % max(A[s]["fast"]["clip"] for s in "ABC"))
P("4. Nothing else: same resolution, same post18, same light, same motion blur, same denoiser.\n")
P("## Profile of one frame per shot (runB settings, CPU s)\n")
P("Cycles status callbacks (`bpy.app.handlers.render_stats`) were timestamped with process CPU time; the time between two callbacks is given to the earlier one.\n")
P("| | C g200 set | C g200 Kong | B g134 set | B g134 Kong | A g60 set | A g60 Kong |\n|---|---|---|---|---|---|---|")
P("| whole pass | 43.48 | 12.48 | 35.62 | 38.72 | 40.61 | 20.94 |")
P("| scene sync (depsgraph + object export) | 0.59 | 0.03 | 0.52 | 0.03 | 0.51 | 0.03 |")
P("| texture loading | 0.25 | 0.05 | 0.26 | n/m | 0.25 | n/m |")
P("| BVH build | 0.15 | 0.08 | 0.16 | 0.09 | 0.16 | 0.08 |")
P("| path tracing + denoise (one status step) | 41.66 | 11.91 | 33.84 | 38.07 | 38.88 | 20.33 |")
P("| compositor + EXR writing | 0.09 | 0.07 | n/m | n/m | n/m | n/m |")
P("| Python staging before the pass | 0.85 | 0.28 | 0.65 | 0.36 | 0.82 | 0.32 |")
P("\nJoin + post18 (EXR reads, composite, grade, rain, bloom, PNG write, not split further): 3.23 / 3.48 / 3.07 CPU s. Denoiser alone: 1.7 CPU s (g200 set pass with the denoiser off: 41.78 against 43.48). From 6 / 4 / 3 samples on g134 (35.6 / 24.6 / 19.0) one set sample costs about 5.6 CPU s and everything else in the pass about 2 s.\n")
P("**The suspicion is refuted.** Per-frame rebuild of static geometry (sync + BVH + textures) is about 1.0 CPU s of a 36-43 s set pass (2-3 %). The set pass is path tracing: about 96 %.\n")
P("## Tried, with what each gave\n")
P("| change | measured on | CPU s before -> after | MAD against the same frame at runB settings | verdict |\n|---|---|---|---|---|")
rows = [
 ("Persistent data, 4 consecutive frames per process, all set passes then all Kong passes", "C g200-203", "set 43.5 -> 44.2 / 44.1 / 44.3 (frames 2-4), Kong 12.5 -> 12.5 / 12.8 / 12.0", "0.18 (g200)", "REJECTED: no gain (sync 0.59 -> 0.24-0.36 s, textures 0.25 -> 0), and it changes pixels"),
 ("same", "A g60-63", "set 40.6 -> 40.0 / 42.0 / 40.8, Kong 20.9 -> 21.9 / 21.2 / 21.1", "0.15 (g60)", "REJECTED"),
 ("Several frames per Blender process without reloading", "-", "runB already does this (one set build + bake per worker, then every frame)", "-", "nothing to gain"),
 ("Shot C: render the set once, per frame only a crop", "C", "not built", "-", "REJECTED on evidence: the camera pans 4.9 deg (about 86 px) and moves 0.20 units over the shot (up to 3.5 px per frame at the end); between consecutive frames 10-11 % of the set pass pixels change by more than 10 % (rows 480-960: 23-35 % of pixels; top 480 rows 0-1 %): beacons (2.5 Hz), hazard lamps (1.5 Hz), fire light, rain ripples on the road (driver frame * 0.37)"),
 ("Set pass 5 samples", "C g200", "43.5 -> 36.9", "1.79", "works; smaller gain than 4"),
 ("Set pass 4 samples", "C g200 / B g134", "43.5 -> 29.7 / 35.6 -> 24.6", "1.95 / 0.95", "**USED**"),
 ("Set pass 3 samples", "B g134 / A g60", "35.6 -> 19.0 / 40.6 -> 22.0", "1.12 / 2.19", "REJECTED: number-plate text and car edges smear at 1.5x zoom (exp/crop_s_60.png, exp/crop_s_134.png)"),
 ("Set pass at 75 % size, Lanczos up", "C g200 / B g134 / A g60", "43.5 -> 25.4 / 35.6 -> 21.1 / 40.6 -> 24.3", "2.26 / 1.05 / 1.92", "REJECTED: fastest single change (-41 %), but the set is visibly softer (plate text, car edges) next to the full-size Kong"),
 ("Set pass denoiser off", "C g200", "43.5 -> 41.8", "-", "timing only (the denoiser is 1.7 s)"),
 ("Set pass adaptive sampling off", "A g60", "40.6 -> 42.2", "0.05", "no gain (adaptive never stops a pixel at 6 samples)"),
 ("Texture size limit 512 (simplify)", "A g60", "40.6 -> 42.5", "0.16", "REJECTED: no gain"),
 ("Kong pass 32 samples", "B g134 / A g60", "38.7 -> 27.4 / 20.9 -> 17.2", "0.62 / 0.52", "**USED**: differences sit on the outline's anti-aliasing (exp/diff_k_134.png)"),
 ("Kong pass 16 samples", "B g134 / A g60", "38.7 -> 20.6 / 20.9 -> 14.3", "0.72 / 0.60", "REJECTED: outline still clean, but grain shows on the orange vest at 1.2x zoom (exp/crop_k_60.png)"),
 ("Kong pass 16 samples, adaptive off", "B g134", "38.7 -> 21.2", "0.72", "same picture as adaptive 16, slower"),
 ("Kong pass 64 samples, adaptive threshold 0.05", "B g134", "38.7 -> 28.4", "0.16", "NOT USED but better than it looked: nearly the cost of 32 samples and four times closer to the reference. Only one frame measured. `--kspp 64 --knoise 0.05`"),
 ("Kong pass 32 samples, threshold 0.05", "B g134", "38.7 -> 23.8", "0.65", "not looked at closely"),
 ("Kong tight border (64 samples)", "C g200", "12.5 -> 10.7", "0.000", "**USED**"),
 ("Kong pass transparent bounces 24 -> 8", "C g200 (32 spp, tight)", "8.19 -> 8.18", "0.00 vs 32 spp tight", "no gain"),
 ("Kong pass adaptive min samples 8 -> 4", "C g200 (32 spp, tight)", "8.19 -> 8.20", "0.00 vs 32 spp tight", "no gain"),
 ("Camera / distance culling", "-", "not tried", "-", "BVH and sync are 1 s per frame; off-screen objects feed the wet-road reflections"),
]
for r in rows: P("| " + " | ".join(r) + " |")
P("\nMAD = mean absolute difference of the final 8-bit frames (0..255 scale), all pixels, all channels.\n")
P("## How far the fast frames are from the approved frames\n")
P("Yardstick first. runB is **not** a pure function of the frame number: `dress()` deletes and rebuilds the work lamp at every shot change (`beauty.place_work_lamp`), which changes Cycles' light order and with it the noise pattern of the set pass. The approved B and C frames were rendered by workers that had rendered A (and B) first; the approved A frames by fresh workers. Measured: a fresh process at runB settings reproduces g60 bit for bit (MAD 0.000) but differs from the approved g134 by MAD 0.355 and from g200 by MAD 0.969; after dressing A and B first, g200 is bit-identical (MAD 0.000). runFast.py therefore dresses the earlier shots first (`--history 1`), and `runFast.py --reference` reproduces the approved frames exactly. So MAD 0.4-1.0 is what the SAME settings give with a different noise pattern.\n")
P("| shot | frames | mean MAD | best | worst frame | its MAD | its 99th percentile pixel diff | its pixels differing by > 24 |\n|---|---|---|---|---|---|---|---|")
for s in "ABC":
    m = A[s]["mad"]; P("| %s | %d | %.2f | %.2f | g%d | %.2f | %.0f | %.2f %% |" % (s, A[s]["n"], m["mean"], m["best"], m["worst_g"], m["worst"]["mad"], m["worst"]["p99"], m["worst"]["gt24"]))
if "flicker_C" in A:
    f = A["flicker_C"]
    P("\nFlicker, shot C, all 67 frames, mean |f(t-1) - 2 f(t) + f(t+1)| / 2 on the final frames (0..255): reference %.3f, fast %.3f (%+.1f %%); on the road and cars at the lower left (x < 250, y > 640): reference %.3f, fast %.3f (%+.1f %%). Mean frame-to-frame difference: reference %.3f, fast %.3f." % (f["ref"]["flicker"], f["fast"]["flicker"], (f["fast"]["flicker"] / f["ref"]["flicker"] - 1) * 100, f["ref"]["flicker_road_left"], f["fast"]["flicker_road_left"], (f["fast"]["flicker_road_left"] / f["ref"]["flicker_road_left"] - 1) * 100, f["ref"]["frame_diff"], f["fast"]["frame_diff"]))
P("\n## What is visibly different (looked at, full resolution)\n")
P(NOTES)
P("\n## Commands\n")
P("```\ncd %s\n# any range, 4 workers; one invocation per shot is safest (see the yardstick paragraph); output: out/<tier>_<WxH>_H[_tag]/ or --out DIR\nfor w in 0 1 2 3; do python3 runFast.py --frames 173:240 --worker $w/4 --tier final --size 720x1280 --threads 1 --out out --tag C & done; wait\npython3 runFast.py --at 4,12,20,28,36,44,52,60,68,76,84,91 --tier final --size 720x1280 --threads 1 --out out --tag A\npython3 runFast.py --at 92,99,106,113,120,127,134,141,148,155,162,169 --tier final --size 720x1280 --threads 1 --out out --tag B\n# the reference settings through the same script (bit-identical to the approved frames): add --reference\n# compare / numbers / picture\npython3 cmp.py out; python3 analyse.py; python3 mk_side.py; python3 mk_report.py\n```" % HERE)
P("\nFlags: `--set-spp 4` `--kspp 32` `--tight 1` `--history 1` are the defaults. `--frames A:B` is half-open as in runB. Log: `log_<tag>_<worker>.jsonl` (cpu_set, cpu_kong, cpu_post, staging, border area, border_clip).\n")
P("## Not checked\n")
P("- The fast frames were not watched as moving video and no mp4 was made; flicker was judged from the number above and from neighbouring stills.\n- A and B: 12 frames each, not the whole shots. No second character, no other set, no other camera distance.\n- Wall hours are extrapolations from CPU s per frame; no long render was timed. 2 or 4 threads per process were not tried.\n- Every single-frame experiment is ONE frame per shot at most (g200, g134, g60), run while 3 other render processes shared the 4 cores.\n- The 64-sample / threshold 0.05 Kong setting was measured on g134 only and not rendered for the 91 frames.\n- Hiding from the set pass the pixels Kong will cover (he fills a large part of shot B) was not tried: it needs a matte that is safe on motion-blurred edges. Light tree on/off was not re-measured.\n- runB writes no f_XXXX_depth.png (it passes None to post18) and the reference folder has none; runFast.py does the same.\n- Nothing under film/, film_b/out/final_720x1280_H_v2 or the mp4 was written. film_b is imported read-only; texture caches it creates on first use were already present.")
open(os.path.join(HERE, "speed_report.md"), "w").write("\n".join(L) + "\n"); print("ok", ref, fast)
