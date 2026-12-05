import sys, os, time, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(T, "fast")); sys.path.insert(0, os.path.join(T, "film_b"))
import bpy
from mathutils import Vector
t0 = time.time()
import stageF as SF
F = SF.FastStage("preview", 540, 960, threads=4)
print("BUILD_S", time.time() - t0)
A = F.A
for k, v in A.items():
    s = repr(v)
    print("A", k, s[:200])
hc = A["hero_car"]
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.name.startswith(hc):
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [round(min(p[i] for p in bb), 2) for i in range(3)]; mx = [round(max(p[i] for p in bb), 2) for i in range(3)]
        print("HERO", o.name, o.type, mn, mx, [m.name for m in o.data.materials] if o.type == "MESH" else "", o.hide_render)
import toon3d as T3
for n in ("H_TOTAL", "HEAD_C", "HEAD_R", "SH_X", "SH_Z", "EL_Z", "WR_Z", "HAND_Z", "HIP_Z", "KN_Z", "AN_Z", "L_ARM", "STANCE_X", "STANCE_YAW", "FING_RELAX", "FING_GRIP", "REF_H", "OUTLINE_PX"):
    print("T3", n, getattr(T3, n, None))
print("J", {k: v for k, v in T3.J.items() if not k.startswith("hair")})
names = sorted(set(o.name.split(".")[0].rstrip("0123456789_") for o in bpy.data.objects))
print("NAMES", len(bpy.data.objects), names)
for nm in ("bike_a", "cutter3d", "pov_dash", "pov_dome", "work_lamp", "flood_key", "moon_key"):
    for o in bpy.data.objects:
        if o.name.startswith(nm): print("OBJ", o.name, o.type, tuple(round(x, 2) for x in o.matrix_world.translation), o.hide_render, o.parent.name if o.parent else None)
print("cy", {k: v for k, v in F.set_cy.items()})
