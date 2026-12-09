"""vtest.py -- render one frame of a shot under several look variants in ONE Blender process (one stage build).
    DZ09_LOOK2=1 python3 vtest.py --scene sc03 --jobs jobs.json --out vt [--size 360x640] [--loc CAB]
jobs.json: [[shot, u (0..1) or k (int), name, {"post": {...}, "expo_mul": 1.2, "flat": {...}, "skin": {"tint": [r,g,b], "amb": 1.4, "dir": 0.5}}], ...]
"""
import os, sys, json, time, argparse, subprocess
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PROJ, "ep1", "pipe"))
import epcommon as E

ap = argparse.ArgumentParser()
ap.add_argument("--scene", required=True); ap.add_argument("--jobs", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--size", default="360x640"); ap.add_argument("--loc", default=""); ap.add_argument("--tier", default="draft")
a = ap.parse_args()
W, H = [int(x) for x in a.size.split("x")]
S = E.activate(a.scene)
jobs = json.load(open(a.jobs))
os.makedirs(a.out, exist_ok=True)
mods = {}
for sid, *_ in jobs:
    if sid not in mods: mods[sid] = E.load_shot(S.name, sid, a.tier)
import stage_ep
lkey = lambda m: stage_ep.ALIASES.get(m.LOC, m.LOC)
locs = sorted(set(lkey(m) for m in mods.values() if m.CLASS != "C1"))
if not a.loc:
    for loc in locs:
        subprocess.call([sys.executable, os.path.abspath(__file__)] + sys.argv[1:] + ["--loc", loc])
    sys.exit(0)
jobs = [j for j in jobs if lkey(mods[j[0]]) == a.loc]
cast = sorted(set(c for j in jobs for c in getattr(mods[j[0]], "CAST", [])))
t0 = time.time()
F = stage_ep.build(a.loc, a.tier, W, H, threads=1, cast=cast)
print("build %.1f s" % (time.time() - t0), flush=True)
import stage
OV = {}
tune_skin0 = stage.tune_skin


def tune_skin():
    tune_skin0()
    sk = OV.get("skin")
    if sk:
        n = stage.skin_group().nodes
        if "tint" in sk: n["amb_tint"].inputs[7].default_value = tuple(sk["tint"]) + (1.0,)
        if "amb" in sk: n["amb"].inputs["Strength"].default_value *= sk["amb"]
        if "dir" in sk:
            v = n["dir_k"].inputs[7].default_value[0] * sk["dir"]; n["dir_k"].inputs[7].default_value = (v, v, v, 1.0)
stage.tune_skin = tune_skin
cur = None
for sid, uk, name, ov in jobs:
    mod = mods[sid]; row = S.by_id[sid]; n = row["f1"] - row["f0"]
    k = uk if isinstance(uk, int) else min(n - 1, int(round(float(uk) * (n - 1))))
    g = S.g_base + row["f0"] + k
    if not hasattr(mod, "_f0"): mod._f0 = mod.frame
    def frame(F_, g_, t_, u_, mod=mod):
        r = dict(mod._f0(F_, g_, t_, u_) or {})
        po = OV.get("post", {})
        for kk, vv in po.items():
            if kk == "flat": r["flat"] = dict(r.get("flat", {}), **vv)
            else: r[kk] = vv
        if "expo_mul" in OV: r["exposure"] = r.get("exposure", 1.6) * OV["expo_mul"]
        if "flat" in OV: r["flat"] = dict(r.get("flat", {}), **OV["flat"])
        return r
    mod.frame = frame
    OV.clear(); OV.update(ov)
    if not hasattr(mod, "_mod0"): mod._mod0 = {}
    for kk, vv in mod._mod0.items(): setattr(mod, kk, vv)
    for kk, vv in ov.get("mod", {}).items():
        if kk not in mod._mod0: mod._mod0[kk] = getattr(mod, kk, None)
        setattr(mod, kk, tuple(vv) if isinstance(vv, list) else vv)
    F.begin(mod); cur = sid                                  # every job: takes are cached per begin
    c0 = time.process_time(); w0 = time.time()
    post = F.frame(mod, g)
    out = os.path.join(a.out, "%s_k%03d_%s" % (sid, k, name))
    F.render(out, g, post)
    for suf in ("_rgb.exr", "_z.exr", "_idx.exr", "_env.exr", "_shafts.pkl", "_info.json", "_raw.png", "_depth.png"):
        if os.path.exists(out + suf): os.remove(out + suf)
    print("%s k%d %s: %.1f s wall  exposure %s" % (sid, k, name, time.time() - w0, post.get("exposure")), flush=True)
