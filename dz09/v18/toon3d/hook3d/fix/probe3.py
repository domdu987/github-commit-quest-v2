c = F.props["cutter"]
keep = [o for o in c.objs if "jaw" not in o.name]
for o in c.objs:
    if "jaw" in o.name: o.hide_render = True
c.objs = keep; print("jaws hidden for the test", len(keep))
