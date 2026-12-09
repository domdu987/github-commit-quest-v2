"""hook3d/run_anim3d.py -- render the ANIMATED hook (anim3d.py over shots3d.py). Resumable: existing frames are skipped.

    python3 run_anim3d.py --worker 0/4                      # the draft: 360x640, cast 8 spp, set 2 spp -> out/draft_v1_360x640/
    python3 run_anim3d.py --worker 0/4 --pick 8             # first 8 evenly spaced frames per shot (review strips), then the rest
    python3 run_anim3d.py --shots S21 --at 1049,1058 --out out/_t --force
    python3 run_anim3d.py --tier final --size 720x1280 --kspp 32 --set-spp 4 --out out/final_720x1280 --worker 0/4   # the final

Every worker bakes the WHOLE shot once (same springs in every worker, whatever frames it renders) and takes every n-th of the
shot's missing frames. Frame g -> f_%04d.png with number g + 1.
"""
import sys, os, json, time, argparse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser()
ap.add_argument("--shots", default=""); ap.add_argument("--at", default=""); ap.add_argument("--pick", type=int, default=0); ap.add_argument("--step", type=int, default=1)
ap.add_argument("--worker", default="0/1"); ap.add_argument("--tier", default="preview"); ap.add_argument("--size", default="360x640")
ap.add_argument("--threads", type=int, default=1); ap.add_argument("--force", action="store_true")
ap.add_argument("--kspp", type=int, default=8); ap.add_argument("--set-spp", type=int, default=2); ap.add_argument("--out", default="")
ap.add_argument("--no-extras", action="store_true"); ap.add_argument("--no-finish", action="store_true")
a = ap.parse_args()
W, H = [int(x) for x in a.size.split("x")]; wi, wn = [int(x) for x in a.worker.split("/")]
import stageH, shots3d as SH, anim3d, finish3d
OUT = a.out or os.path.join(HERE, "out", "draft_v1_%dx%d" % (W, H)); os.makedirs(OUT, exist_ok=True)
at = set(int(x) for x in a.at.split(",")) if a.at else None
jobs = []
for s in SH.SHOTS:
    if a.shots and s.ID not in a.shots.split(","): continue
    g0, g1 = s.RANGE; gs = list(range(g0, g1, a.step))
    if a.pick: gs = sorted(set(g0 + int(round((i + 0.5) * (g1 - g0) / a.pick - 0.5)) for i in range(a.pick)))
    if at is not None: gs = [g for g in range(g0, g1) if g in at]
    gs = [g for g in gs if a.force or not os.path.exists(os.path.join(OUT, "f_%04d.png" % (g + 1)))]
    gs = [g for i, g in enumerate(gs) if i % wn == wi]
    if gs: jobs.append((s, gs))
if not jobs: print("nothing to do"); sys.exit(0)
t00 = time.time()
F = stageH.HookStage(a.tier, W, H, threads=a.threads, kspp=a.kspp, set_spp=a.set_spp, extras=not a.no_extras)
LOG = open(os.path.join(OUT, "log_%d.jsonl" % wi), "a")
LOG.write(json.dumps(dict(event="start", tier=a.tier, size=a.size, threads=a.threads, kspp=a.kspp, set_spp=a.set_spp, build_wall=round(time.time() - t00, 1), frames=sum(len(g) for _, g in jobs))) + "\n"); LOG.flush()
for shot, gs in jobs:
    F.begin(shot); g0, g1 = shot.RANGE; tb = F.bake(shot, g0, g1 - 1)
    for g in gs:
        out = os.path.join(OUT, "f_%04d" % (g + 1))
        if os.path.exists(out + ".png") and not a.force: continue           # another worker (or a rerun) made it meanwhile
        w0 = time.time(); post = F.stage(shot, g)
        if hasattr(shot, "late"): shot.late(F, g)
        rec = F.render(out, shot, g, post)
        if not a.no_finish: rec["finish"] = bool(finish3d.apply(out + ".png", g))
        rec.update(g=g, shot=shot.ID, wall=round(time.time() - w0, 2), bake=round(tb, 2), actors=len(F.on)); tb = 0.0
        LOG.write(json.dumps(rec) + "\n"); LOG.flush()
        print("%s g%d  cpu %.1f s (set %.1f + cast %.1f + post %.1f)  wall %.1f s" % (shot.ID, g, rec["cpu"], rec["cpu_set"], rec["cpu_kong"], rec["cpu_post"], rec["wall"]), flush=True)
print("done in %.0f s" % (time.time() - t00), flush=True)
