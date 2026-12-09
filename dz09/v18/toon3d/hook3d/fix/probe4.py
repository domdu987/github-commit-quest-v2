import fixes3d, numpy as np
fixes3d.ensure(F)
c = F.props["cutter"]
for o in c.objs:
    if "jaw" in o.name and o.type == "MESH" and not o.name.endswith("_ink"):
        co = np.array([v.co[:] for v in o.data.vertices]) * 1.589
        print("JAW", o.name, "local min", co.min(0).round(3), "max", co.max(0).round(3), "loc", tuple(o.location), "scale", tuple(o.scale), "mods", [m.type for m in o.modifiers])
        # hole test: vertices near mid length
        mid = co[(co[:, 1] > 0.35) & (co[:, 1] < 0.45)]; print("   mid-length z range", mid[:, 2].min().round(3), mid[:, 2].max().round(3), "x range", mid[:, 0].min().round(3), mid[:, 0].max().round(3))
keep = [o for o in c.objs if "jaw" in o.name]
for o in c.objs:
    if "jaw" not in o.name: o.hide_render = True
c.objs = keep
