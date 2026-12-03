from mathutils import Vector
import math
A = F.A
print("fwd", F.fwd, "right", F.right, "K", F.K, "PM", F.PM, "door_mid", F.door_mid, "seat", F.seat)
for k in ("cutter_jaw", "driver_head", "windscreen", "kong_to_door_deg", "hero_car"): print(k, A.get(k))
cu = bpy.data.objects.get(A.get("cutter3d", "cutter3d"))
print("cutter", cu.name, cu.type, [round(x, 3) for r in cu.matrix_world for x in r])
for o in [cu] + list(cu.children_recursive):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.type == "MESH" else []
    mn = [round(min(p[i] for p in bb), 2) for i in range(3)] if bb else None; mx = [round(max(p[i] for p in bb), 2) for i in range(3)] if bb else None
    mats = []
    if o.type == "MESH":
        for m in o.data.materials:
            c = None
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED": c = [round(x, 2) for x in n.inputs["Base Color"].default_value[:3]]
            mats.append((m.name if m else None, c))
    print(" ", o.name, o.type, "parent", o.parent.name if o.parent else None, "bb", mn, mx, "loc", [round(x, 2) for x in o.matrix_world.translation], mats, len(o.data.vertices) if o.type == "MESH" else "")
Ct, Wd = stageH.presets.table(A); print("macro", Ct["macro"])
print("in set_objs", sum(1 for o in F.set_objs if o.name.startswith("cutter3d")))
# S06 free map around K
tc, side = SH.S06.axes()
for a in F.actors.values(): a.arm.location = (0, 0, -500)
bpy.context.view_layer.update()
print("S06 free map rows: back b (-to_cam) 1.6 .. -0.6 ; cols: side a -2.2 .. 0.4")
for bi in range(12):
    b = 1.6 - bi * 0.2; row = ""
    for ai in range(14):
        a = -2.2 + ai * 0.2; p = F.K + side * a - tc * b
        row += "." if F.free(p.x, p.y, 0.35) else "#"
    print("%5.1f %s" % (b, row))
for a in F.actors.values(): a.arm.location = (0, 0, 0)
print("K in door frame:", (F.K - F.DM0()).dot(F.fwd), (F.K - F.DM0()).dot(F.right), "tc fwd/right", tc.dot(F.fwd), tc.dot(F.right))
