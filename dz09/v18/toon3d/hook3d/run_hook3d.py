"""hook3d/run_hook3d.py -- render frames of the hook (53 s, 1,280 frames, 24 shots) with the toon-3D cast in look H.

    python3 run_hook3d.py --reps --tier preview --size 540x960 --worker 0/4          # the 24 staging stills (one per shot)
    python3 run_hook3d.py --frames 303:346 --tier final --size 720x1280 --worker 0/4  # film frames g in [A, B)
    python3 run_hook3d.py --at 335,870 --tier preview --size 540x960 --threads 4      # single frames
    python3 run_hook3d.py --shots S07,S21 --tier preview --size 540x960 --worker 1/4  # whole shots

A frame is a pure function of the film frame number g (Blender frame g + 1): any range, any order, resumable (existing
frames are skipped unless --force). Output: out/<tier>_<W>x<H>[_tag]/f_####.png (#### = g + 1, as the puppet film's frames),
log_<worker>.jsonl (CPU s per pass). Run 4 workers with --threads 1 (or 1 worker with --threads 4): never more than 4 cores.
"""
import sys, os, json, time, argparse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser()
ap.add_argument("--frames", default=""); ap.add_argument("--at", default=""); ap.add_argument("--shots", default=""); ap.add_argument("--reps", action="store_true")
ap.add_argument("--worker", default="0/1"); ap.add_argument("--tier", default="preview"); ap.add_argument("--size", default="540x960")
ap.add_argument("--threads", type=int, default=1); ap.add_argument("--force", action="store_true"); ap.add_argument("--tag", default="")
ap.add_argument("--kspp", type=int, default=32); ap.add_argument("--set-spp", type=int, default=4); ap.add_argument("--out", default="")
ap.add_argument("--keep", action="store_true"); ap.add_argument("--no-extras", action="store_true")
ap.add_argument("--no-finish", action="store_true")          # skip the puppet film's finish flashes (finish3d.py: lunge frame, bite flash, draining red cast of S21)
a = ap.parse_args()
W, H = [int(x) for x in a.size.split("x")]; wi, wn = [int(x) for x in a.worker.split("/")]
assert a.threads * 1 <= 4, "at most 4 cores"

import stageH                      # (sets the import paths)
import shots3d as SH
import finish3d
import common as C

if a.reps: frames = [s.REP for s in SH.SHOTS if not a.shots or s.ID in a.shots.split(",")]
elif a.at: frames = [int(x) for x in a.at.split(",")]
elif a.shots: frames = [g for sid in a.shots.split(",") for g in range(*SH.BY_ID[sid].RANGE)]
else:
    f0, f1 = [int(x) for x in (a.frames or "0:%d" % C.NF).split(":")]; frames = list(range(f0, f1))
frames = [g for i, g in enumerate(frames) if i % wn == wi]
OUT = a.out or os.path.join(HERE, "out", "%s_%dx%d%s" % (a.tier, W, H, ("_" + a.tag) if a.tag else "")); os.makedirs(OUT, exist_ok=True)
todo = [g for g in frames if a.force or not os.path.exists(os.path.join(OUT, "f_%04d.png" % (g + 1)))]
if not todo: print("nothing to do"); sys.exit(0)

t00 = time.time()
F = stageH.HookStage(a.tier, W, H, threads=a.threads, kspp=a.kspp, set_spp=a.set_spp, extras=not a.no_extras)
LOG = open(os.path.join(OUT, "log_%d.jsonl" % wi), "a")
LOG.write(json.dumps(dict(event="start", tier=a.tier, size=a.size, threads=a.threads, build_wall=round(time.time() - t00, 1), frames=len(todo))) + "\n"); LOG.flush()

# group the frames by shot and by runs of consecutive frames (one bake per run)
runs = []
for g in sorted(todo):
    s = SH.shot_of(g)
    if runs and runs[-1][0] is s and runs[-1][1][-1] == g - 1: runs[-1][1].append(g)
    else: runs.append((s, [g]))
cur = None
for shot, gs in runs:
    if cur is not shot: F.begin(shot); cur = shot
    tb = F.bake(shot, gs[0], gs[-1])
    for g in gs:
        w0 = time.time(); out = os.path.join(OUT, "f_%04d" % (g + 1))
        post = F.stage(shot, g)
        rec = F.render(out, shot, g, post, keep=a.keep)
        if not a.no_finish: rec["finish"] = bool(finish3d.apply(out + ".png", g))
        rec.update(g=g, shot=shot.ID, wall=round(time.time() - w0, 2), bake=round(tb, 2), actors=len(F.on)); tb = 0.0
        LOG.write(json.dumps(rec) + "\n"); LOG.flush()
        print("%s g%d  cpu %.1f s (set %.1f + cast %.1f + post %.1f)  wall %.1f s" % (shot.ID, g, rec["cpu"], rec["cpu_set"], rec["cpu_kong"], rec["cpu_post"], rec["wall"]), flush=True)
print("done: %d frames in %.0f s" % (len(todo), time.time() - t00), flush=True)
