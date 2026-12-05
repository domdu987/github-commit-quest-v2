import os, sys, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(PROJ, "v11", "set"))
t0 = time.time()
import bpy
import beauty as B
A = B.build()
print("build s", time.time() - t0)
from mathutils import Vector
def ser(v):
    try: return [round(float(x), 3) for x in v]
    except Exception:
        return v if isinstance(v, (int, float, str, bool, type(None))) else str(v)[:80]
out = {k: ser(v) for k, v in A.items() if k != "cams"}
json.dump(out, open(os.path.join(HERE, "out", "anchors.json"), "w"), indent=0, ensure_ascii=False)
L = []
for ob in bpy.data.objects:
    if ob.type == "LIGHT":
        d = ob.data
        L.append(dict(name=ob.name, type=d.type, e=round(d.energy, 1), col=[round(c, 2) for c in d.color], loc=[round(x, 2) for x in ob.matrix_world.translation], hide=ob.hide_render,
                      anim=bool(d.animation_data), soft=round(getattr(d, "shadow_soft_size", 0), 3)))
json.dump(L, open(os.path.join(HERE, "out", "lights.json"), "w"), indent=0)
print(len(bpy.data.objects), "objects", len(L), "lights")
# big emissive / named objects near the rescue zone
K = Vector(A["kong_mark"])
names = {}
for ob in bpy.data.objects:
    if ob.type != "MESH": continue
    p = ob.matrix_world.translation
    if (p - K).length < 30:
        root = ob
        while root.parent: root = root.parent
        names.setdefault(root.name, []).append((round(p.x, 1), round(p.y, 1), round(p.z, 1)))
for k, v in sorted(names.items()): print(k, len(v), v[0])
