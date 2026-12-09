"""t_look.py -- quick look stills of the relit set with Kong standing (not part of the film)."""
import sys, os, math, json, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import stage3 as S3
from stage3 import *
size = (360, 640)
F = S3.Stage3("preview", size[0], size[1], threads=4, kong_spp=32)
k = F.kong; sc = F.sc
P0 = Vector((-4.5, 33.3, 0.0))
def m(p): return (p[0] / S3.SC, p[1] / S3.SC)
which = sys.argv[1:] or ["A", "B", "C"]
shots = dict(
    A=dict(head=180.0, cam=(P0 + Vector((3.1, 3.6, 1.55)), P0 + Vector((0.2, 0.2, 1.55)), 34.0)),
    B=dict(head=90.0, cam=(P0 + Vector((2.3, 2.0, 2.25)), P0 + Vector((0.0, 0.0, 2.05)), 44.0)),
    C=dict(head=270.0, cam=(P0 + Vector((4.6, -2.6, 1.6)), P0 + Vector((-0.6, 0.2, 1.5)), 36.0)),
)
F.lamp((-2.4, 37.6), (-4.8, 32.0, 1.2))
for nm in which:
    s = shots[nm]
    def pose(t, s=s):
        P = T3.rest_pose(); P["root"] = (m(P0)[0], m(P0)[1], 0.0, s["head"]); P["face"] = dict(expr="serious", mouth=0, blink=0, gaze=(0, 0))
        return M.cap_hips(P, 0.0)
    k.bake(pose, 1, 3)
    f = 2; sc.frame_set(f)
    F.key_camera(lambda g: F.camera(*s["cam"]), f)
    kp = P0 + Vector((0, 0, 1.6)); lamp = bpy.data.objects["work_lamp"].matrix_world.translation
    d = kp - lamp; d.z = -0.45 * d.length
    F.aim("key", d); fl = Vector(F.A["flood_head"]); d2 = kp - fl; d2.z = -0.35 * Vector((d2.x, d2.y, 0)).length; F.aim("rim", d2)
    a, bd = S3.sweep_at(f); ob = bpy.data.objects["beacon_sweep"]; ob.rotation_euler = bd.to_track_quat("-Z", "Y").to_euler()
    T3.sync(sc, [k], f)
    out = os.path.join(HERE, "out", "look", "look_%s" % nm); os.makedirs(os.path.dirname(out), exist_ok=True)
    r = F.render(out, f, post={"exposure": 1.6}, keep=True)
    print(nm, r, flush=True)
