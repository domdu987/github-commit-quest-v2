"""film/run18.py -- render the 10 s toon-3D test in the relit expressway set.

    python3 run18.py --frames 0:240 --worker 0/4 [--tier final --size 720x1280 --threads 1] [--force] [--tag x]
    python3 run18.py --at 20,60,100,150,200,236 --tier preview --size 360x640 --threads 4 --tag look     # stills
Frames are a pure function of the clip frame number g (Blender frame g + 1): any range, any order, resumable.
Output: out/<tier>_<W>x<H>[_tag]/f_####.png (#### = g + 1), log_<worker>.jsonl (CPU s per pass).
"""
import sys, os, math, json, time, argparse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser()
ap.add_argument("--frames", default=""); ap.add_argument("--at", default=""); ap.add_argument("--worker", default="0/1")
ap.add_argument("--tier", default="final"); ap.add_argument("--size", default="720x1280"); ap.add_argument("--threads", type=int, default=1)
ap.add_argument("--force", action="store_true"); ap.add_argument("--tag", default=""); ap.add_argument("--kspp", type=int, default=64); ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--keep", action="store_true"); ap.add_argument("--noblur", action="store_true")
a = ap.parse_args()
W, H = [int(x) for x in a.size.split("x")]
wi, wn = [int(x) for x in a.worker.split("/")]
if a.at: frames = [int(x) for x in a.at.split(",")]
else:
    f0, f1 = [int(x) for x in (a.frames or "0:240").split(":")]; frames = list(range(f0, f1))
frames = [g for g in frames if g % wn == wi]
OUT = os.path.join(HERE, "out", "%s_%dx%d%s" % (a.tier, W, H, ("_" + a.tag) if a.tag else "")); os.makedirs(OUT, exist_ok=True)
todo = [g for g in frames if a.force or not os.path.exists(os.path.join(OUT, "f_%04d.png" % (g + 1)))]
if not todo: print("nothing to do"); sys.exit(0)

import bpy
from mathutils import Vector
import stage3 as S3, perf
from stage3 import T3, B

F = S3.Stage3(a.tier, W, H, threads=a.threads, pct=a.pct, kong_spp=a.kspp)
sc = F.sc; k = F.kong; tk = perf.Take(); L = S3.KONG_LOOK
t0 = time.time(); k.bake(lambda t: tk.pose(t), 1, perf.NF, fps=perf.FPS); print("baked in %.1f s" % (time.time() - t0), flush=True)
LAMP = (-0.9, 31.6); F.lamp(LAMP, (-4.9, 32.4, 0.6))
PS = Vector((perf.P_STOP[0], perf.P_STOP[1], 0.0))
# foreground dressing (soft, low or at a frame edge; never over Kong's face or feet)
S3.fg_cone("fgA_cone0", (-2.95, 34.0)); S3.fg_cone("fgA_cone1", (-2.75, 35.9), h=0.55)
FG_B = S3.fg_pole("fgB_pole", (-2.784, 34.503), h=3.3, r=0.032)
FG_C = S3.fg_cone("fgC_cone", (-3.99, 31.05), h=1.05)
POST = dict(exposure=1.6, streak=0.26, fg_k=10.0, fg_max=16.0, halo=0.34, bloom=0.62)
# shot C only: the cyan billboard's pool light mirrors in the wet road exactly behind Kong's legs from this camera (scene-linear
# 28): it shone through the gap between his thighs and bloomed into a cyan flame on his trousers. In C the pool light is
# diffuse only and a copy at CYAN_GLOSS of its energy makes the mirror image (the same split stage3 uses for the truck flood).
CYAN_GLOSS = 0.15
CY_POOL = bpy.data.objects["sign_cyan_pool"]
_l2 = CY_POOL.data.copy(); _l2.name = "sign_cyan_pool_gloss"; _l2.energy = CY_POOL.data.energy * CYAN_GLOSS
CY_GLOSS = bpy.data.objects.new("sign_cyan_pool_gloss", _l2); (bpy.data.collections.get("LIGHTS") or sc.collection).objects.link(CY_GLOSS)
CY_GLOSS.matrix_world = CY_POOL.matrix_world.copy(); CY_GLOSS.visible_camera = False
CY_GLOSS.visible_diffuse = False; CY_GLOSS.visible_transmission = False; CY_GLOSS.visible_volume_scatter = False
F.set_objs.append(CY_GLOSS); F.set_lights.append(CY_GLOSS)


def stage(g):
    """everything for clip frame g that is not baked: camera (keyed for the blur), props, the rotating beacon, Kong's suns."""
    f = g + 1; t = g / float(perf.FPS); shot = perf.shot_of(t)
    sc.frame_set(f)
    def cam_fn(ff):
        loc, look, lens, foc = perf.camera_of(tk, shot, (ff - 1) / float(perf.FPS)); F.camera(loc, look, lens, focus=foc)
    F.key_camera(cam_fn, f)
    bpy.context.view_layer.update()      # the camera's world matrix must be THIS frame's before it is read below and by the lens blur:
    #                                      without it the first frame of every process took the rim side and the focus depth from the
    #                                      camera's start-up pose (Kong lit from the wrong side, foreground props sharp) and every other
    #                                      frame took them from the frame rendered before it
    for o in FG_B: o.hide_render = shot != "B"
    for o in FG_C: o.hide_render = shot != "C"
    CY_POOL.visible_glossy = shot != "C"; CY_GLOSS.hide_render = shot != "C"
    perf.apply_props(k, F.extra, tk.props(t), F.buzz_mat)
    # rotating red beacon (set light) and its cone in the rain
    ang, bd = S3.sweep_at(f); sw = bpy.data.objects["beacon_sweep"]; sw.rotation_euler = bd.to_track_quat("-Z", "Y").to_euler()
    B.add_cone("cone_beacon_sweep", sw.location, sw.location + bd * 16.0, 16.0, 0.25, 4.5, [x * 0.045 for x in S3.RELIGHT["sweep"]["color"]])
    # Kong's rig
    kp = k.arm.matrix_world @ (k.Dlog[f]["chest"] @ k.rest["chest"]); cp = F.cam.matrix_world.translation
    lamp = Vector((LAMP[0], LAMP[1], 2.25)); kd = kp - lamp; hl = Vector((kd.x, kd.y, 0)).length; kd.z = -0.36 * hl
    v = Vector((kp.x - cp.x, kp.y - cp.y, 0.0)).normalized(); kdh = Vector((kd.x, kd.y, 0)).normalized()
    side = 1.0 if (v.x * kdh.y - v.y * kdh.x) > 0 else -1.0                     # which side of the lens the key comes from
    e_key = L["key"]; e_rim = L["rim"]; c_rim = Vector(L["rim_color"])
    if shot == "C":
        fl = Vector(F.A["flood_head"]); rd = kp - fl; rd.z = -0.30 * Vector((rd.x, rd.y, 0)).length
        u = perf.smooth(perf.seg(t, 8.6, 9.9))                                # walking into the truck's flood: its warm light grows on him
        e_rim = L["rim"] * (1.05 + 0.75 * u); c_rim = c_rim.lerp(Vector(S3.RELIGHT["flood_color"]), 0.55 + 0.35 * u); e_key = L["key"] * (1.0 - 0.22 * u)
    else:
        a_r = math.radians(132.0) * side                                        # from behind, on the side away from the key
        rd = Vector((v.x * math.cos(a_r) - v.y * math.sin(a_r), v.x * math.sin(a_r) + v.y * math.cos(a_r), -0.42))
    F.aim("key", kd, e_key); F.aim("rim", rd, e_rim, tuple(c_rim))
    bp = Vector(sw.location); to_k = (kp - bp).normalized(); hit = max(0.0, (bd.dot(to_k) - math.cos(math.radians(20.0))) / (1 - math.cos(math.radians(20.0))))
    F.aim("red", Vector((to_k.x, to_k.y, -0.12)), L["red"] * hit ** 1.5)
    T3.sync(sc, [k], f)
    post = dict(POST)
    return f, post


log = open(os.path.join(OUT, "log_%d.jsonl" % wi), "a")
for g in todo:
    fp = os.path.join(OUT, "f_%04d" % (g + 1))
    if os.path.exists(fp + ".png") and not a.force: continue
    f, post = stage(g)
    if a.noblur: pass
    rec = F.render(fp + ".tmp%d" % wi, f, post=post, keep=a.keep)
    os.replace(fp + ".tmp%d.png" % wi, fp + ".png")
    rec.update(g=g, shot=perf.shot_of(g / 24.0), tier=a.tier, size=a.size); log.write(json.dumps(rec) + "\n"); log.flush()
    print("frame", g, rec, flush=True)
