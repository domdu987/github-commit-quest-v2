import sys, os, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(T, "hook3d"))
import bpy
from mathutils import Vector
t0 = time.time()
import stageH, shots3d as SH
F = stageH.HookStage("preview", 540, 960, threads=2, extras=False)
print("BUILD_S", time.time() - t0)
for sid in ("S06", "S13", "S18", "S23", "S17"):
    shot = SH.BY_ID[sid]; F.begin(shot); g = shot.REP; F.bake(shot, g, g); post = F.stage(shot, g)
    subj = getattr(shot, "SUBJECT", None) or F.on[0]
    kp = F.chest(subj, g + 1); cp = F.cam.matrix_world.translation
    print("SHOT", sid, "on", F.on, "subj", subj, "chest", tuple(round(x, 2) for x in kp), "cam", tuple(round(x, 2) for x in cp), "lamp", F.lamp_spec, "post", post)
    for nm in ("key", "rim"):
        o = F.rig[nm]; d = o.matrix_world.to_3x3() @ Vector((0, 0, -1)); print("  RIG", nm, tuple(round(x, 2) for x in d), round(o.data.energy, 2), tuple(o.data.color))
    rows = []
    for o in bpy.data.objects:
        if o.type != "LIGHT" or o.hide_render or o.name.startswith("kong_"): continue
        p = o.matrix_world.translation; d = (p - kp).length
        if d > 40: continue
        e = o.data.energy; w = e / max(d * d, 0.5) * (1.0 if o.data.type != "SUN" else 100.0)
        rows.append((w, o.name, o.data.type, round(e, 1), tuple(round(c, 2) for c in o.data.color), round(d, 1), tuple(round(x, 1) for x in p)))
    for r in sorted(rows, reverse=True)[:14]: print("  L", r)
mats = {}
for o in F.kong_objs:
    if o.type == "MESH":
        for m in o.data.materials:
            if m: mats.setdefault(m.name, []).append(o.name)
for k, v in mats.items(): print("MAT", k, len(v), v[:6])
for nm, a in F.actors.items(): print("ACT", nm, type(a).__name__, [o.name for o in a.objects], list(a.props), getattr(a, "h_model", None), a.scale)
print("PROPS", {k: type(v).__name__ for k, v in F.props.items()})
em = []
for o in bpy.data.objects:
    if o.type == "MESH" and not o.hide_render and o.name.lower().startswith(("sign", "bill", "neon", "beacon", "exit", "police", "led")): em.append((o.name, tuple(round(x, 1) for x in o.matrix_world.translation)))
print("EMIS", em[:60])
