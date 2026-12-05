"""render_frames.py -- LOOK TEST v2: render hook frames through the film's own Stage (v10/film), no log files written.
    DZ09_LOOK2=1 python3 render_frames.py --frames 292,452 --out tmp/ba_on [--tier final --size 720x1280 --threads 1]
Without DZ09_LOOK2=1 the frames come out as the film renders them today."""
import os, sys, json, time, argparse, importlib, resource
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FILM = os.path.join(PROJ, "v10", "film")
sys.path.insert(0, FILM)
os.chdir(FILM)
import common as C

ap = argparse.ArgumentParser()
ap.add_argument("--frames", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--tier", default="final"); ap.add_argument("--size", default="720x1280"); ap.add_argument("--threads", type=int, default=1)
a = ap.parse_args()
W, H = [int(x) for x in a.size.split("x")]
out_d = os.path.abspath(os.path.join(HERE, a.out)) if not os.path.isabs(a.out) else a.out
os.makedirs(out_d, exist_ok=True)
import stage
F = stage.Stage(a.tier, W, H, threads=a.threads)
cur = None; log = []
for g in [int(x) for x in a.frames.split(",")]:
    sid = C.shot_of(g)
    if sid != cur:
        mod = importlib.import_module("shots." + sid.lower()); F.begin(mod); cur = sid
    r0 = resource.getrusage(resource.RUSAGE_SELF); rc0 = resource.getrusage(resource.RUSAGE_CHILDREN); w0 = time.time()
    post = F.frame(mod, g); w_stage = time.time() - w0
    spp = getattr(mod, "SPP", {}).get(a.tier)
    if spp: F.sc.cycles.samples = spp
    out = os.path.join(out_d, "%s_g%04d" % (sid, g))
    r = F.render(out, g, post)
    r1 = resource.getrusage(resource.RUSAGE_SELF); rc1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = (r1.ru_utime + r1.ru_stime) - (r0.ru_utime + r0.ru_stime); cpu_c = (rc1.ru_utime + rc1.ru_stime) - (rc0.ru_utime + rc0.ru_stime)
    for suf in ("_rgb.exr", "_z.exr", "_idx.exr", "_env.exr", "_shafts.pkl", "_info.json", "_raw.png"):
        if os.path.exists(out + suf): os.remove(out + suf)
    heads = {}
    for a_ in F.cast:
        if a_.visible and a_.posed:
            x_, y_, z_ = F.screen(a_.head())
            if z_ > 0.05: heads[a_.name] = [round(x_, 4), round(y_, 4), round(0.5 * a_.a.sc * F.cam.data.lens / 36.0 / z_ * max(W, H) / W, 4)]
    rec = dict(g=g, shot=sid, heads=heads, look2=os.environ.get("DZ09_LOOK2", "0"), stage_wall=round(w_stage, 2), cpu=round(cpu, 2), cpu_children=round(cpu_c, 2), cpu_render=r.get("cpu_render_total"), wall=round(time.time() - w0, 2))
    if os.environ.get("DZ09_LOOK2") == "1":
        import shade9
        rec["lights"] = {x.name: getattr(x.a, "_l2_light", None) for x in F.cast if x.visible and x.posed}
    log.append(rec); print("FRAME", json.dumps(rec, default=str), flush=True)
json.dump(log, open(os.path.join(out_d, "log_%s.json" % a.frames.replace(",", "_")), "w"), indent=1, default=str)
