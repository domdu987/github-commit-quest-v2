from mathutils import Vector
J = Vector(F.A["cutter_jaw"]); dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render: continue
    ev = o.evaluated_get(dg)
    bb = [ev.matrix_world @ Vector(c) for c in ev.bound_box]
    mn = Vector([min(p[i] for p in bb) for i in range(3)]); mx = Vector([max(p[i] for p in bb) for i in range(3)])
    c = (mn + mx) / 2
    if (c - J).length < 0.9 and (mx - mn).length < 3.0:
        print("NEAR", o.name, "size", [round(x, 2) for x in (mx - mn)], "dist", round((c - J).length, 2), "pass", o.pass_index, "mats", [m.name for m in o.data.materials if m][:3], "holdout", o.is_holdout)
