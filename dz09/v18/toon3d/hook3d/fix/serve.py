"""hook3d/fix/serve.py -- review tool of the v2 fix pass: builds the HookStage ONCE and then renders the frames of job files
(fix/jobs/w<id>_*.json: {"at": [g, ...], "out": dir, "probe": optional .py run with F / SH in scope}), reloading poses3d,
fixes3d and shots3d before every job, so a staging change is seen in the time of one frame instead of a stage build.
    python3 fix/serve.py <worker id> <threads>
"""
import sys, os, json, time, glob, importlib, traceback
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(HERE); sys.path.insert(0, H)
wid = int(sys.argv[1]); threads = int(sys.argv[2])
import stageH, poses3d, fixes3d, shots3d as SH, finish3d
import bpy
F = stageH.HookStage("preview", 540, 960, threads=threads)
print("READY", flush=True)
JOBS = os.path.join(HERE, "jobs")
while True:
    js = sorted(glob.glob(os.path.join(JOBS, "w%d_*.json" % wid)))
    if os.path.exists(os.path.join(JOBS, "stop%d" % wid)) or os.path.exists(os.path.join(JOBS, "stop")): break
    if not js: time.sleep(0.5); continue
    jp = js[0]
    try:
        job = json.load(open(jp))
        for m in (poses3d, fixes3d, SH, finish3d): importlib.reload(m)
        for k in ("_ks", "_jaw", "_g9", "_hc18", "_hc20", "_s18", "_s06"): F.__dict__.pop(k, None)
        fixes3d.ensure(F)
        if job.get("probe"): exec(compile(open(job["probe"]).read(), job["probe"], "exec"), dict(F=F, SH=SH, bpy=bpy, stageH=stageH))
        out = job.get("out") or os.path.join(HERE, "t"); os.makedirs(out, exist_ok=True)
        for g in job.get("at", []):
            w0 = time.time(); shot = SH.shot_of(g); F.begin(shot); F.bake(shot, g, g); post = F.stage(shot, g)
            o = os.path.join(out, "f_%04d" % (g + 1)); rec = F.render(o, shot, g, post); finish3d.apply(o + ".png", g)
            print("%s g%d cpu %.1f (set %.1f cast %.1f post %.1f) wall %.1f" % (shot.ID, g, rec["cpu"], rec["cpu_set"], rec["cpu_kong"], rec["cpu_post"], time.time() - w0), flush=True)
    except Exception:
        traceback.print_exc(); sys.stdout.flush()
    os.replace(jp, jp[:-5] + ".done"); print("DONE", os.path.basename(jp), flush=True)
