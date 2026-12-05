"""film_b/stills_h.py -- comparison STILLS of variant H (the hook's set light and grade + the toon-3D Kong) for the three moments
of the test take. The performance is film/perf.py's, untouched (perf.Take is a pure function of time); only cameras, lights and
set dressing are chosen here.

    nice -n 10 python3 stills_h.py --jobs jobs.json [--only A1,B2] --tier preview --size 360x640 --threads 2 --tag r1
    nice -n 10 python3 stills_h.py --final                      # H_A / H_B / H_C at the final tier, 720x1280 -> out/H_A.png ...
A job (JOBS below or a json list): name, g (clip frame; Blender frame g + 1), cam = dict(loc | off, look | look_off, lens,
track=bool) where off / look_off are relative to Kong's smoothed pelvis ground point (track: the camera follows him over the
shutter, as the clip's tracking shots do), lamp = dict(base, aim, energy), optional post = {...}, show = [object name
prefixes to un-hide], hide = [...], move = {name: (dx, dy, dz)}, fg = [("cone" | "pole", (x, y), h)].
Output: out/<tier>_<W>x<H>_<tag>/<name>.png + log.jsonl (CPU s per pass).
"""
import sys, os, math, json, time, argparse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser()
ap.add_argument("--jobs", default=""); ap.add_argument("--only", default=""); ap.add_argument("--final", action="store_true")
ap.add_argument("--tier", default="preview"); ap.add_argument("--size", default="360x640"); ap.add_argument("--threads", type=int, default=2)
ap.add_argument("--tag", default="h"); ap.add_argument("--kspp", type=int, default=64); ap.add_argument("--keep", action="store_true")
a = ap.parse_args()

LAMP = dict(base=(-0.9, 31.6), aim=(-4.9, 32.4, 0.6), energy=9000.0)
JOBS = json.load(open(os.path.join(HERE, "jobs_final.json"))) if os.path.exists(os.path.join(HERE, "jobs_final.json")) else []
if a.jobs: JOBS = json.load(open(a.jobs))
if a.final: a.tier, a.size, a.tag = "final", "720x1280", "H"
if a.only: JOBS = [j for j in JOBS if j["name"] in a.only.split(",")]
W, H = [int(x) for x in a.size.split("x")]
OUT = os.path.join(HERE, "out", "%s_%dx%d_%s" % (a.tier, W, H, a.tag)); os.makedirs(OUT, exist_ok=True)

import bpy
from mathutils import Vector
import stage3 as S3, perf
from stage3 import T3, B

F = S3.Stage3(a.tier, W, H, threads=a.threads, kong_spp=a.kspp)
sc = F.sc; k = F.kong; tk = perf.Take(); L = S3.KONG_LOOK
t0 = time.time(); k.bake(lambda t: tk.pose(t), 1, perf.NF, fps=perf.FPS); print("baked in %.1f s" % (time.time() - t0), flush=True)
POST = dict(exposure=1.6)                                   # the hook: Stage.begin() -> {"exposure": 1.6}; every other option = post11 default
_state = dict(hid=[], moved=[], fg=[], dim=[])


def reset():
    for o, h in _state["hid"]:
        if S3._alive(o): o.hide_render = h
    for o, m in _state["moved"]:
        if S3._alive(o): o.matrix_world = m
    for o in _state["fg"]:
        if S3._alive(o): bpy.data.objects.remove(o, do_unlink=True)
    for sock, v in _state.get("dim", []): sock.default_value = v
    _state.update(hid=[], moved=[], fg=[], dim=[])
    F.set_objs = [o for o in F.set_objs if S3._alive(o)]


def dress(job):
    reset(); bpy.context.view_layer.update()
    for key, val in (("show", False), ("hide", True)):
        for pre in job.get(key, ()):
            for o in bpy.data.objects:
                if o.name.startswith(pre): _state["hid"].append((o, o.hide_render)); o.hide_render = val
    S3.flood_split(bool(job.get("flood_split", S3.RELIGHT.get("flood_split", False))))
    for nm, d in job.get("move", {}).items():
        for o in bpy.data.objects:
            if o.name.startswith(nm) and o.parent is None:
                _state["moved"].append((o, o.matrix_world.copy())); o.location = o.location + Vector(d)
    for nm, kk in job.get("dim", {}).items():                  # emission of an object's materials x kk (a poster, a lamp lens)
        o = bpy.data.objects.get(nm)
        for m in (o.data.materials if o is not None else ()):
            for nd in (m.node_tree.nodes if m and m.node_tree else ()):
                sock = nd.inputs.get("Emission Strength") if nd.type == "BSDF_PRINCIPLED" else (nd.inputs.get("Strength") if nd.type == "EMISSION" else None)
                if sock is not None and not sock.is_linked: _state["dim"].append((sock, sock.default_value)); sock.default_value *= kk
    for i, (kind, xy, h) in enumerate(job.get("fg", ())):
        obs = S3.fg_cone("fgH_%d" % i, tuple(xy), h=h) if kind == "cone" else S3.fg_pole("fgH_%d" % i, tuple(xy), h=h, r=0.032)
        _state["fg"] += obs; F.set_objs += obs                # set objects: lit by the set, holdouts in the Kong pass


def stage(job):
    g = int(job["g"]); f = g + 1; t = g / float(perf.FPS); shot = perf.shot_of(t)
    dress(job)
    sc.frame_set(f)
    lamp = dict(LAMP); lamp.update(job.get("lamp", {}))
    F.lamp(tuple(lamp["base"]), tuple(lamp["aim"]), lamp["energy"])
    c = job["cam"]

    def cam_fn(ff):
        tt = (ff - 1) / float(perf.FPS)
        p = tk.pel_world(tt if c.get("track", False) else t, 0.36)
        loc = Vector(c["loc"]) if "loc" in c else p + Vector(c["off"])
        look = Vector(c["look"]) if "look" in c else p + Vector(c["look_off"])
        F.camera(loc, look, c["lens"], focus=p + Vector((0, 0, 1.6)), roll=c.get("roll", 0.0))
    F.key_camera(cam_fn, f)
    sc.frame_set(f); bpy.context.view_layer.update()         # the camera's matrix_world must be THIS job's before it is read below and by
                                                             # T3.sync (face cheat toward the lens); without this it is the previous render's
    perf.apply_props(k, F.extra, tk.props(t), F.buzz_mat)
    # Kong's rig: warm key from the work lamp's side, cool rim from behind on the other side (no red sun: the sweep is gone)
    kp = k.arm.matrix_world @ (k.Dlog[f]["chest"] @ k.rest["chest"]); cp = F.cam.matrix_world.translation
    lp = Vector((lamp["base"][0], lamp["base"][1], 2.25)); kd = kp - lp; hl = Vector((kd.x, kd.y, 0)).length; kd.z = -0.36 * hl
    if "key_az" in job:                                      # explicit key direction (deg from the lens axis, + = from camera left)
        v0 = Vector((kp.x - cp.x, kp.y - cp.y, 0.0)).normalized(); az = math.radians(job["key_az"])
        kd = Vector((v0.x * math.cos(az) + v0.y * math.sin(az), -v0.x * math.sin(az) + v0.y * math.cos(az), -job.get("key_el", 0.36)))
    v = Vector((kp.x - cp.x, kp.y - cp.y, 0.0)).normalized(); kdh = Vector((kd.x, kd.y, 0)).normalized()
    side = 1.0 if (v.x * kdh.y - v.y * kdh.x) > 0 else -1.0
    e_key = L["key"] * job.get("key_gain", 1.0); e_rim = L["rim"] * job.get("rim_gain", 1.0); c_rim = Vector(L["rim_color"])
    if shot == "C" and not job.get("rim_az"):
        fl = Vector(F.A["flood_head"]); rd = kp - fl; rd.z = -0.30 * Vector((rd.x, rd.y, 0)).length
        u = perf.smooth(perf.seg(t, 8.6, 9.9))                                # walking into the truck's flood (cool white in H)
        e_rim *= (1.05 + 0.75 * u); c_rim = c_rim.lerp(Vector(S3.RELIGHT["flood_color"]), 0.55 + 0.35 * u); e_key *= (1.0 - 0.22 * u)
    else:
        a_r = math.radians(job.get("rim_az", 132.0)) * side                     # from behind, on the side away from the key
        rd = Vector((v.x * math.cos(a_r) - v.y * math.sin(a_r), v.x * math.sin(a_r) + v.y * math.cos(a_r), -0.42))
    F.aim("key", kd, e_key); F.aim("rim", rd, e_rim, tuple(c_rim)); F.rig["red"].data.energy = 0.0
    T3.sync(sc, [k], f)
    post = dict(POST); post.update(job.get("post", {}))
    return f, post


log = open(os.path.join(OUT, "log.jsonl"), "a")
for job in JOBS:
    fp = os.path.join(OUT, job["name"])
    f, post = stage(job)
    rec = F.render(fp + ".tmp", f, post=post, keep=a.keep)
    os.replace(fp + ".tmp.png", fp + ".png")
    rec.update(name=job["name"], g=job["g"], shot=perf.shot_of(job["g"] / 24.0), tier=a.tier, size=a.size, threads=a.threads)
    log.write(json.dumps(rec) + "\n"); log.flush()
    print("still", rec, flush=True)
    if a.final:
        import shutil
        shutil.copyfile(fp + ".png", os.path.join(HERE, "out", "H_%s.png" % job["name"]))
