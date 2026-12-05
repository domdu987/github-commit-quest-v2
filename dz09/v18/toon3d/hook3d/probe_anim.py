import sys, os, time, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import stageH, shots3d as SH, poses3d as PZ
from mathutils import Vector
import bpy, toon3d as T3
F = stageH.HookStage("preview", 360, 640, threads=1, extras=False)
b = F.DM0()
def cf(p): d = Vector(p) - b; return (round(d.dot(F.fwd), 3), round(d.dot(F.right), 3), round(p[2], 3))
S = SH.S16; F.begin(S)
ob = bpy.data.objects.get(F.A["hero_car"] + "_door_fr"); F.door(0.0)
M0, h = F._door0; pts = [M0 @ Vector(c) for c in ob.bound_box]
print("door bbox f", min(cf(p)[0] for p in pts), max(cf(p)[0] for p in pts), "r", min(cf(p)[1] for p in pts), max(cf(p)[1] for p in pts), "z", min(p.z for p in pts), max(p.z for p in pts), "hinge", cf(Vector((h.x, h.y, 0))))
print("crew_at_door", cf(SH.crew_at_door(F)), "K", cf(F.K), "PM", cf(F.PM), "seat", cf(F.seat), "kshift45", cf(F.K + SH.kshift(F, 45.0)))
for g in (730, 770):
    d = S.cast(F, float(g))["crew"]
    for sd in ("L", "R"):
        sx = 1 if sd == "L" else -1
        print("S16 g", g, "palm", sd, cf(F.solve_entry("crew", d, "prop." + sd, (sx * T3.SH_X, 0, T3.HAND_Z))), "sh", cf(F.solve_entry("crew", d, "upper_arm." + sd, F.actors["crew"].rest["upper_arm." + sd])))
a = F.actors["crew"]; print("crew scale", a.scale, "h_model", a.h_model, "rest foot", tuple(a.rest["foot.L"]), "kong rest foot", tuple(F.kong.rest["foot.L"]), "kong scale", F.kong.scale, "SC", stageH.S3.SC)
print("bones", sorted(F.kong.rest.keys())[:60])
# kong left palm vs tool axis in prop.R space
for rz in (1.0, 0.55, 0.25):
    e = SH.opened(SH.A(F.K, SH.door_dir(F), PZ.kong_cutter(lean=10.0, raise_=rz)), 45.0)
    k = F.kong; sc_ = F._scale("kong", e); D = k.solve(F._pose(e, sc_))
    pl = D["prop.L"] @ Vector((T3.SH_X, 0, T3.HAND_Z)); rel = D["prop.R"].inverted() @ pl
    print("raise", rz, "left palm in prop.R rest space", tuple(round(x, 3) for x in rel), "tool axis x", -T3.SH_X, "handle z", T3.HAND_Z)
t0 = time.time()
for i in range(200): D = k.solve(F._pose(e, sc_))
print("solve ms", (time.time() - t0) / 200 * 1000)
# S21 camera numbers
from bpy_extras.object_utils import world_to_camera_view as w2c
S = SH.S21; F.begin(S)
for g in (1049, 1058, 1080):
    F.cam_at(S, g); bpy.context.view_layer.update(); c = S.cast(F, float(g))
    for nm in ("crew", "driver"):
        hp = F.solve_entry(nm, c[nm], "head", T3.HEAD_C); v = w2c(F.sc, F.cam, hp); print("S21", g, nm, "loc", cf(Vector(c[nm]["loc"])), "head", cf(hp), "screen", round(v.x, 3), round(v.y, 3), "depth", round(v.z, 2))
print("cam", cf(F.cam.matrix_world.translation))
