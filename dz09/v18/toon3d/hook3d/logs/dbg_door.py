import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stageH, shots3d as SH
import bpy, numpy as np
from mathutils import Vector
F = stageH.HookStage("preview", 270, 480, threads=1, extras=False)
F.begin(SH.S17)
ob = bpy.data.objects[F.A["hero_car"] + "_door_fr"]; b = F.DM0()
for ang in (0.0, 68.0, 112.0):
    F.door(ang); bpy.context.view_layer.update()
    co = np.array([tuple(ob.matrix_world @ v.co) for v in ob.data.vertices])
    f = (co[:, :2] - np.array(b[:2])) @ np.array(F.fwd[:2]); r = (co[:, :2] - np.array(b[:2])) @ np.array(F.right[:2])
    print("door %g: f %.2f..%.2f r %.2f..%.2f z %.2f..%.2f  nverts %d" % (ang, f.min(), f.max(), r.min(), r.max(), co[:, 2].min(), co[:, 2].max(), len(co)))
    i = np.argmax(r); j = np.argmin(r); print("   outermost vertex f %.2f r %.2f z %.2f ; innermost f %.2f r %.2f" % (f[i], r[i], co[i, 2], f[j], r[j]))
    for z0, z1 in ((0.3, 1.2), (1.2, 1.8), (1.8, 2.6)):
        m = (co[:, 2] >= z0) & (co[:, 2] < z1)
        if m.any(): print("   z %.1f-%.1f: f %.2f..%.2f r %.2f..%.2f" % (z0, z1, f[m].min(), f[m].max(), r[m].min(), r[m].max()))
print("hinge", F._door0[1], "in f r:", (F._door0[1] - b).dot(F.fwd), (F._door0[1] - b).dot(F.right))
