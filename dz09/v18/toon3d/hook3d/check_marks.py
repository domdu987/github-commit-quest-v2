"""hook3d/check_marks.py -- a coarse mark check (no render): for every shot, at its start, staging and end frame, is the ground
under every standing figure's root free of set geometry (5 rays down in a 0.30 radius: cars, barriers, bike)?
The seated driver (root z > 0) is skipped. This is NOT a limb collision sweep.   python3 check_marks.py > logs/check_marks.log
"""
import sys, os
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import stageH, shots3d as SH
import bpy
from mathutils import Vector
F = stageH.HookStage("preview", 270, 480, threads=1)
bad = 0
SKIP = ("kong", "crew", "driver", "x", "hk_", "cone", "flood_beam", "steam", "smoke", "haze", "fog", "rain", "glow", "cutter3d", "fg_", "FG_", "pool", "decal", "puddle", "splash")
for shot in SH.SHOTS:
    F.begin(shot); g0, g1 = shot.RANGE
    for g in (g0, shot.REP, g1 - 1):
        t = g / 24.0; u = (g - g0) / float(max(g1 - g0 - 1, 1))
        F.cam_at(shot, g); shot.props(F, g, t, u); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for nm, d in shot.cast(F, float(g)).items():
            if d.get("raw"):
                sc_ = F._scale(nm, d); r = d["P"]["root"]; x, y, z = r[0] * sc_, r[1] * sc_, r[2] * sc_
            else:
                x, y = d["loc"][0], d["loc"][1]; z = d["loc"][2] if len(d["loc"]) > 2 else 0.0
            if z > 0.05: continue
            hits = []
            for dx, dy in ((0, 0), (0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)):
                z0 = 6.0
                for _ in range(12):                      # walk down through light cones, haze volumes and hidden objects
                    hit, loc, n, i, ob, m = F.sc.ray_cast(dg, Vector((x + dx, y + dy, z0)), Vector((0, 0, -1)))
                    if not hit or loc.z <= 0.25: break
                    if ob.hide_render or ob.name.startswith(SKIP): z0 = loc.z - 0.01; continue
                    hits.append("%s z%.2f" % (ob.name, loc.z)); break
            if hits: bad += 1; print("MARK %s g%d %s at (%.2f, %.2f): %s" % (shot.ID, g, nm, x, y, sorted(set(hits))), flush=True)
print("marks checked: %d problems" % bad, flush=True)
