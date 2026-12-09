import os, sys, json, time, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "v11", "set"))
import bpy
import beauty as B
A = B.build()
from mathutils import Vector
bpy.context.view_layer.update()
K = Vector((-4.5, 33.3, 0))
roots = {}
for ob in bpy.data.objects:
    p = ob.matrix_world.translation
    if abs(p.x) > 60 or p.y < -80 or p.y > 260: continue
    root = ob
    while root.parent: root = root.parent
    r = roots.setdefault(root.name, dict(n=0, lo=[1e9]*3, hi=[-1e9]*3, types=set(), inst=None))
    r["n"] += 1; r["types"].add(ob.type)
    if ob.type == "EMPTY" and ob.instance_type == "COLLECTION" and ob.instance_collection: r["inst"] = ob.instance_collection.name
    for i in range(3): r["lo"][i] = min(r["lo"][i], p[i]); r["hi"][i] = max(r["hi"][i], p[i])
import re
for k, v in sorted(roots.items(), key=lambda kv: kv[1]["lo"][1]):
    print("%-34s n=%-4d x %7.1f..%7.1f  y %7.1f..%7.1f  z %5.1f..%5.1f %s %s" % (k[:34], v["n"], v["lo"][0], v["hi"][0], v["lo"][1], v["hi"][1], v["lo"][2], v["hi"][2], ",".join(sorted(v["types"])), v["inst"] or ""))
