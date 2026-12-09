"""fast/runFast.py (copy of film_b/runB.py with the fast path; film_b is imported read-only, output goes to fast/out) -- render clip frames of the take in LOOK H (the hook's set light and grade + the toon-3D Kong).

    python3 runB.py --frames 91:173 --worker 0/4 [--tier final --size 720x1280 --threads 1] [--tag x] [--force]
    python3 runB.py --at 92,116,134,158 --tier preview --size 360x640 --threads 4 --tag p1          # look tests
    python3 runB.py --at 134 --cam '{"off": [2.2, 2.6, 1.9], "look": [0.1, 0.1, 2.0], "lens": 40}'  # camera B override (staging tests)
    python3 runB.py --jobs tests.json --tier preview --size 360x640 --threads 4 --tag r1             # staging tests, any shot: a list of
        {"name", "g", "cam": {"off" | "loc", "look", "lens"}, "job": {overrides of perf.H_JOBS[shot]: lamp, hide, show, dim, light, move, post, key_az ...}} -> <name>.png
A frame is a pure function of the clip frame number g (Blender frame g + 1): any range, any order, resumable.
Output: out/<tier>_<W>x<H>_H[_tag]/f_####.png (#### = g + 1), log_<worker>.jsonl (CPU s per pass).
Staging per shot = jobs_final.json's (lamp, hides, flood split) + perf.camera_of; the per-frame order is stills_h.py's (camera keyed,
frame_set, THEN everything that reads the camera: lights by lens side, T3.sync's face cheat and outline width).
"""
import sys, os, math, json, time, argparse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); FB = os.path.join(os.path.dirname(HERE), "film_b")
sys.path.insert(0, FB); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser()
ap.add_argument("--frames", default=""); ap.add_argument("--at", default=""); ap.add_argument("--worker", default="0/1")
ap.add_argument("--tier", default="final"); ap.add_argument("--size", default="720x1280"); ap.add_argument("--threads", type=int, default=1)
ap.add_argument("--force", action="store_true"); ap.add_argument("--tag", default=""); ap.add_argument("--kspp", type=int, default=32)        # FAST PATH: Kong pass 32 spp (runB: 64)
ap.add_argument("--keep", action="store_true"); ap.add_argument("--cam", default=""); ap.add_argument("--job", default="")
ap.add_argument("--jobs", default="")      # staging tests: json list of {name, g, cam: {off | loc, look, lens} (off / look relative to the shot's anchor unless "loc" is given), job: {overrides of H_JOBS[shot]}}
ap.add_argument("--chunk", type=int, default=1)       # frames per chunk: all set passes, then all Kong passes, then the joins
ap.add_argument("--persist", type=int, default=0)     # Cycles persistent data inside a chunk phase (static set geometry / textures are kept)
ap.add_argument("--set-pct", type=int, default=100)   # set pass resolution % (Lanczos up to full size in the join)
ap.add_argument("--set-spp", type=int, default=4)     # FAST PATH: set pass 4 spp (runB renders 6: Cycles reports "Sample 0/6"); 0 = the tier's
ap.add_argument("--knoise", type=float, default=0.02) # Kong pass adaptive threshold
ap.add_argument("--kmin", type=int, default=8)        # Kong pass adaptive min samples
ap.add_argument("--out", default="")                  # output folder (default fast/out/<tier>_<WxH>_H[_tag])
ap.add_argument("--plan", default="")                 # experiments: exec this python file instead of the frame loop
ap.add_argument("--tight", type=int, default=1)       # FAST PATH: Kong pass border from his evaluated meshes (pixel-identical, fewer empty pixels)
ap.add_argument("--history", type=int, default=1)     # dress the earlier shots first, as a runB worker that rendered the clip in order did (the approved B and C frames were rendered that way)
ap.add_argument("--reference", action="store_true")   # the runB settings (64 spp Kong, set as built, padded border): reproduces the approved frames bit for bit
ap.add_argument("--profile", action="store_true")     # log Cycles phase times per pass
a = ap.parse_args()
if a.reference: a.kspp = 64; a.set_spp = 0; a.tight = 0; a.set_pct = 100; a.knoise = 0.02; a.kmin = 8; a.persist = 0
TESTS = json.load(open(a.jobs)) if a.jobs else None
W, H = [int(x) for x in a.size.split("x")]
wi, wn = [int(x) for x in a.worker.split("/")]
if a.at: frames = [int(x) for x in a.at.split(",")]
else:
    f0, f1 = [int(x) for x in (a.frames or "91:173").split(":")]; frames = list(range(f0, f1))
if TESTS: frames = list(range(len(TESTS)))
frames = [g for i, g in enumerate(frames) if i % wn == wi]
OUT = a.out or os.path.join(HERE, "out", "%s_%dx%d_H%s" % (a.tier, W, H, ("_" + a.tag) if a.tag else "")); os.makedirs(OUT, exist_ok=True)
todo = [g for g in frames if a.force or TESTS or not os.path.exists(os.path.join(OUT, "f_%04d.png" % (g + 1)))]
if not todo and not a.plan: print("nothing to do"); sys.exit(0)

import bpy
from mathutils import Vector
import stage3 as S3, perf
from stage3 import T3, B

import stageF as SF
F = SF.FastStage(a.tier, W, H, threads=a.threads, kong_spp=a.kspp, kong_noise=a.knoise, set_pct=a.set_pct)
F.kong_cy["adaptive_min_samples"] = min(a.kmin, a.kspp)
if a.set_spp: F.set_cy["samples"] = a.set_spp; F.set_cy["adaptive_min_samples"] = min(F.set_cy["adaptive_min_samples"], a.set_spp)
F.tight = bool(a.tight)
if a.profile or a.plan: SF.install_profiler()
sc = F.sc; k = F.kong; tk = perf.Take(); L = S3.KONG_LOOK
t0 = time.time(); k.bake(lambda t: tk.pose(t), 1, perf.NF, fps=perf.FPS); print("baked in %.1f s" % (time.time() - t0), flush=True)
POST = dict(exposure=1.6)
LAMP = dict(base=(-0.9, 31.6), aim=(-4.9, 32.4, 0.6), energy=9000.0)
JOBS = dict(perf.H_JOBS)
if a.job: JOBS["B"] = dict(JOBS["B"], **json.loads(a.job))
CAMO_ARG = json.loads(a.cam) if a.cam else None
_hid = []; _undo = []; _cur = [None]


def dress(shot, job=None):
    """per-shot set dressing of look H (hides, flood split, dims, light gains, moves): applied when the shot changes (always in --jobs tests)."""
    if _cur[0] == shot and job is None: return
    for o, h in _hid:
        if S3._alive(o): o.hide_render = h
    for kind, o, v in _undo:
        try:
            if kind == "sock": o.default_value = v
            elif kind == "energy": o.energy = v
            elif kind == "loc": o.location = v
            elif kind == "glossy": o.visible_glossy = v
        except ReferenceError: pass
    del _hid[:]; del _undo[:]
    job = job or JOBS[shot]
    for key, val in (("show", False), ("hide", True)):
        for pre in job.get(key, ()):
            for o in bpy.data.objects:
                if o.name.startswith(pre): _hid.append((o, o.hide_render)); o.hide_render = val
    S3.flood_split(bool(job.get("flood_split", False)))
    lamp = dict(LAMP); lamp.update(job.get("lamp", {}))
    F.lamp(tuple(lamp["base"]), tuple(lamp["aim"]), lamp["energy"])
    for nm, kk in job.get("dim", {}).items():                  # emission of the materials of objects (name prefix) x kk
        seen = set()
        for o in bpy.data.objects:
            if not o.name.startswith(nm) or o.type != "MESH": continue
            for m in o.data.materials:
                if m is None or m.name in seen or not m.node_tree: continue
                seen.add(m.name)
                for nd in m.node_tree.nodes:
                    sock = nd.inputs.get("Emission Strength") if nd.type == "BSDF_PRINCIPLED" else (nd.inputs.get("Strength") if nd.type == "EMISSION" else None)
                    if sock is not None and not sock.is_linked: _undo.append(("sock", sock, sock.default_value)); sock.default_value *= kk
    for nm, kk in job.get("light", {}).items():                # energy of light objects (name prefix) x kk; applied AFTER F.lamp (so "work_lamp" / "pool_lamp" can be scaled)
        seen = set()
        for o in bpy.data.objects:
            if o.type == "LIGHT" and o.name.startswith(nm) and o.data.name not in seen:
                seen.add(o.data.name); _undo.append(("energy", o.data, o.data.energy)); o.data.energy *= kk
    for nm, d in job.get("move", {}).items():                  # root objects (name prefix) moved by (dx, dy, dz)
        for o in bpy.data.objects:
            if o.name.startswith(nm) and o.parent is None: _undo.append(("loc", o, o.location.copy())); o.location = o.location + Vector(d)
    for key in job.get("noglossy", ()):                        # Kong's props (key of k.props) that the wet road must not mirror
        if key in k.props:
            ob = k.props[key][0]
            for o in [ob] + list(ob.children_recursive): _undo.append(("glossy", o, o.visible_glossy)); o.visible_glossy = False
    _cur[0] = shot


def stage(g, test=None):
    f = g + 1; t = g / float(perf.FPS); shot = perf.shot_of(t); job = JOBS[shot]
    CAMO = CAMO_ARG
    if test is not None:
        job = dict(job, **test.get("job", {})); CAMO = test.get("cam"); dress(shot, job)
    else: dress(shot)
    sc.frame_set(f)
    lamp = dict(LAMP); lamp.update(job.get("lamp", {}))

    def cam_fn(ff):
        tt = (ff - 1) / float(perf.FPS)
        if CAMO and (shot == "B" or test is not None):
            p = Vector((perf.P_STOP[0], perf.P_STOP[1], 0.0)) if shot == "B" else tk.pel_world(tt, 0.36)
            if "loc" in CAMO: F.camera(Vector(CAMO["loc"]), Vector(CAMO["look"]), CAMO["lens"], focus=tk.pel_world(tt, 0.36) + Vector((0, 0, 1.8)))
            else: F.camera(p + Vector(CAMO["off"]), p + Vector(CAMO["look"]), CAMO["lens"], focus=p + Vector((0, 0, 2.0 if shot == "B" else 1.5)))
        else:
            loc, look, lens, foc = perf.camera_of(tk, shot, tt); F.camera(loc, look, lens, focus=foc)
    F.key_camera(cam_fn, f)
    sc.frame_set(f); bpy.context.view_layer.update()         # the camera's matrix_world must be THIS frame's before anything reads it
    perf.apply_props(k, F.extra, tk.props(t), F.buzz_mat)
    kp = k.arm.matrix_world @ (k.Dlog[f]["chest"] @ k.rest["chest"]); cp = F.cam.matrix_world.translation
    lp = Vector((lamp["base"][0], lamp["base"][1], 2.25)); kd = kp - lp; hl = Vector((kd.x, kd.y, 0)).length; kd.z = -0.36 * hl
    v = Vector((kp.x - cp.x, kp.y - cp.y, 0.0)).normalized()
    if "key_az" in job:                                      # explicit key direction (deg from the lens axis, + = from camera left)
        az = math.radians(job["key_az"])
        kd = Vector((v.x * math.cos(az) + v.y * math.sin(az), -v.x * math.sin(az) + v.y * math.cos(az), -job.get("key_el", 0.36)))
    kdh = Vector((kd.x, kd.y, 0)).normalized()
    side = 1.0 if (v.x * kdh.y - v.y * kdh.x) > 0 else -1.0
    e_key = L["key"] * job.get("key_gain", 1.0); e_rim = L["rim"] * job.get("rim_gain", 1.0); c_rim = Vector(L["rim_color"])
    if shot == "C" and not job.get("rim_az"):
        fl = Vector(F.A["flood_head"]); rd = kp - fl; rd.z = -0.30 * Vector((rd.x, rd.y, 0)).length
        u = perf.smooth(perf.seg(t, 8.6, 9.9))
        e_rim *= (1.05 + 0.75 * u); c_rim = c_rim.lerp(Vector(S3.RELIGHT["flood_color"]), 0.55 + 0.35 * u); e_key *= (1.0 - 0.22 * u)
    else:
        a_r = math.radians(job.get("rim_az", 132.0)) * side
        rd = Vector((v.x * math.cos(a_r) - v.y * math.sin(a_r), v.x * math.sin(a_r) + v.y * math.cos(a_r), -0.42))
    F.aim("key", kd, e_key); F.aim("rim", rd, e_rim, tuple(c_rim)); F.rig["red"].data.energy = 0.0
    if hasattr(T3, "set_key"): T3.set_key(k, kd, e_key, L["key_color"])        # the head's flat tone and its rim band follow the key
    T3.sync(sc, [k], f)
    post = dict(POST); post.update(job.get("post", {}))
    return f, post


log = open(os.path.join(OUT, "log_%s%d.jsonl" % ((a.tag + "_") if a.tag and a.out else "", wi)), "a")


def render_chunk(gs, persist=True, keep=False, profile=False, out=None, force=True):
    """gs: clip frames of ONE shot. Phase 1: every set pass; phase 2: every Kong pass + the join. With persist, Cycles keeps the
    scene between the renders of a phase (only what changed is synced again)."""
    out = out or OUT; recs = {}; R = {}
    sc.render.use_persistent_data = bool(persist)
    for g in gs:
        fp = os.path.join(out, "f_%04d" % (g + 1)); c0 = SF._cpu()
        f, post = stage(g); c1 = SF._cpu()
        if profile: SF.profile_take()
        r, rec = F.set_pass(fp + ".tmp%d" % wi, f, post=post)
        if profile: rec["prof_set"], rec["raw_set"] = SF.profile_take()
        rec["cpu_stage_set"] = round(c1 - c0, 2); recs[g] = rec; R[g] = r
    for g in gs:
        fp = os.path.join(out, "f_%04d" % (g + 1)); c0 = SF._cpu()
        f, post = stage(g) if len(gs) > 1 else (g + 1, None); c1 = SF._cpu()      # one frame per chunk: staged once, as runB
        if profile: SF.profile_take()
        rk, rec = F.kong_pass(fp + ".tmp%d" % wi, f)
        if profile: rec["prof_kong"], rec["raw_kong"] = SF.profile_take()
        rec["cpu_stage_kong"] = round(c1 - c0, 2); recs[g].update(rec)
        recs[g].update(F.comp(fp + ".tmp%d" % wi, R[g], rk, f, keep=keep))
        os.replace(fp + ".tmp%d.png" % wi, fp + ".png")
        rec = recs[g]; rec["cpu"] = round(rec["cpu_set"] + rec["cpu_kong"] + rec["cpu_post"] + rec["cpu_stage_set"] + rec["cpu_stage_kong"], 2)
        rec.update(g=g, shot=perf.shot_of(g / 24.0), tier=a.tier, size=a.size, threads=a.threads, chunk=len(gs), persist=int(bool(persist)), kspp=F.kong_cy["samples"], set_spp=F.set_cy["samples"], set_pct=F.set_pct, tight=int(F.tight))
        log.write(json.dumps({k_: v for k_, v in rec.items() if not k_.startswith("raw_")}) + "\n"); log.flush()
        print("frame", g, {k_: v for k_, v in rec.items() if not k_.startswith("raw_")}, flush=True)
    F.kong_leave()
    return recs


if a.plan:
    exec(compile(open(a.plan).read(), a.plan, "exec"))
else:
    chunks = []
    for g in todo:
        s = perf.shot_of(g / 24.0)
        if chunks and len(chunks[-1]) < a.chunk and perf.shot_of(chunks[-1][0] / 24.0) == s: chunks[-1].append(g)
        else: chunks.append([g])
    t_all = time.time()
    if a.history and todo:                                   # runB is not a pure function of g: a process that dressed A (and B) before renders B (and C) slightly differently
        for s_, g_ in (("A", 88), ("B", 100)):
            if s_ < perf.shot_of(todo[0] / 24.0): stage(g_)
    for gs in chunks: render_chunk(gs, persist=a.persist, keep=a.keep, profile=a.profile)
    print("done %d frames in %.1f s wall, %.1f CPU s (process total, start-up included)" % (len(todo), time.time() - t_all, SF._cpu()), flush=True)
