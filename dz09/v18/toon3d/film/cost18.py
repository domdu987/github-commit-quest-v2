"""cost.md from the render logs (out/final_720x1280/log_*.jsonl): measured CPU seconds per frame per shot and the
extrapolation to a 53.33 s hook (1280 frames) and a 74.0 s scene (1776 frames) on 4 cores."""
import os, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
rows = {}
for p in sorted(glob.glob(os.path.join(HERE, "out", "final_720x1280", "log_*.jsonl"))):
    for l in open(p):
        try: r = json.loads(l)
        except Exception: continue
        rows[r["g"]] = r                      # the last record of a frame wins (a frame rendered twice after a restart)
R = list(rows.values()); n = len(R)
def stat(sel, key): return float(np.mean([r[key] for r in sel])) if sel else float("nan")
L = []
L.append("# toon-3D test: measured render cost\n")
L.append("Machine: 4 CPU cores, no GPU, Blender 5.3 Cycles. Final tier, 720x1280, 24 fps, 4 workers x 1 thread.")
L.append("Every frame is two renders plus a composite: the set (5 samples + denoiser, bounces, Kong casting shadows and")
L.append("reflections but hidden from the lens), then Kong alone (toon shader, up to 64 samples, motion blur on, no bounces,")
L.append("no denoiser), then the join, grade, rain, bloom and foreground-only lens blur.\n")
L.append("CPU seconds are process CPU time measured per frame by the render script (%d of 240 frames logged).\n" % n)
L.append("| shot | frames | set pass | Kong pass | join + post | total CPU s / frame | min | max |")
L.append("|---|---|---|---|---|---|---|---|")
tot = {}
for s in ("A", "B", "C"):
    sel = [r for r in R if r["shot"] == s]
    if not sel: continue
    c = [r["cpu"] for r in sel]; tot[s] = np.mean(c)
    L.append("| %s | %d | %.1f | %.1f | %.1f | **%.1f** | %.1f | %.1f |" % (s, len(sel), stat(sel, "cpu_set"), stat(sel, "cpu_kong"), stat(sel, "cpu_post"), np.mean(c), min(c), max(c)))
allc = [r["cpu"] for r in R]; m = float(np.mean(allc))
L.append("| all | %d | %.1f | %.1f | %.1f | **%.1f** | %.1f | %.1f |\n" % (n, stat(R, "cpu_set"), stat(R, "cpu_kong"), stat(R, "cpu_post"), m, min(allc), max(allc)))
total = sum(allc)
L.append("This clip: %.0f CPU s for %d frames = %.2f CPU hours, plus about 15 s of start-up per worker (set build and the pose bake)." % (total, n, total / 3600))
wall = json.load(open(os.path.join(HERE, "out", "wall18.json"))) if os.path.exists(os.path.join(HERE, "out", "wall18.json")) else None
if wall: L.append("Measured wall time of the final render: %s.\n" % wall["text"])
L.append("\n## What longer pieces would take (estimate)\n")
L.append("Extrapolated from the mean above, 4 workers on 4 cores, one character on screen. These are estimates, not measurements.\n")
L.append("| piece | frames | CPU hours | wall hours on 4 cores |")
L.append("|---|---|---|---|")
eff = wall["eff"] if wall else 0.93
for name, fr in (("hook, 53.33 s", 1280), ("scene 02, 74.0 s", 1776)):
    ch = fr * m / 3600.0
    L.append("| %s | %d | %.1f | %.1f |" % (name, fr, ch, ch / (4 * eff)))
L.append("\nWall hours use the parallel efficiency measured on this render (%.2f of 4 cores)." % eff if wall else "\nWall hours assume 93 % use of the 4 cores.")
L.append("\nFor comparison the paper-puppet film costs about 65 to 68 CPU s per frame at the same size (figure from the hook and")
L.append("scene 02 notes, not re-measured here), so a toon-3D frame costs about %.2f times a puppet frame." % (m / 66.5))
L.append("\nWhat changes the estimate:\n")
L.append("- Each extra toon-3D character adds roughly one more Kong pass share (the Kong pass is %.0f CPU s of the %.0f); a shot with four characters would be near %.0f CPU s per frame." % (stat(R, "cpu_kong"), m, m + 3 * stat(R, "cpu_kong") * 0.7))
L.append("- Close shots cost more in the Kong pass (shot B against A and C above) because he covers more pixels.")
L.append("- The set pass is unchanged from the puppet film; rendering at 75 % and scaling up would cut it by about 40 %, at a cost in sharpness that was not tested here.")
open(os.path.join(ROOT, "cost.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
