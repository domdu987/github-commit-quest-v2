"""numbers of ear-pose variants (no render): python3 fx_num.py "[dict(...), ...]"   keys: ear_phone kwargs + stretch, prop, fing, shrug, head, off"""
import sys, os, math
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE); sys.path.insert(0, T3DIR); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector
import t3_studio as S, toon3d as T3, t3_motion as M, t3_face as FACE
S.reset(); sc = S.setup(res=(72, 128), spp=1, blur=False, threads=1)
FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))
k = T3.Kong("kong"); k.give("cutter", "R"); ph = k.give("phone", "L")
def world(ob, dg):
    ev = ob.evaluated_get(dg); m = ev.to_mesh(); v = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", v); v = v.reshape(-1, 3); ev.to_mesh_clear()
    mw = np.array(ev.matrix_world); return v @ mw[:3, :3].T + mw[:3, 3]
def wsel(ob, names):
    g2 = {g.name: g.index for g in ob.vertex_groups}; idx = [g2[n] for n in names if n in g2]; out = np.zeros(len(ob.data.vertices))
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group in idx: out[v.index] += g.weight
    return out
body = k.body
hand = np.where(wsel(body, ["hand.L", "fing1.L", "fing2.L"]) > 0.9)[0]; fa = np.where(wsel(body, ["forearm.L"]) > 0.9)[0]; fing = np.where(wsel(body, ["fing1.L", "fing2.L"]) > 0.9)[0]
def pose_of(v):
    P = T3.rest_pose(); P["armR"] = T3.arm_fk(4, 12, 12, side=-1); P["face"] = dict(expr="soft", mouth=3, blink=0, gaze=(0.0, 0.0))
    P["head"] = v.get("head", (1.5, 8.0, 0.0)); P["neck"] = (0, 4.0, 0); P["shrugL"] = v.get("shrug", M.EAR_SHRUG)
    kw = {a: b for a, b in v.items() if a in ("az", "el", "tilt", "touch", "gap", "pole", "prop", "off", "open_")}
    P["armL"] = M.ear_phone(P, 1, **kw); P["stretchL"] = v.get("stretch", M.EAR_STRETCH); P["propL"] = v.get("prop", M.grip_of(1)); P["fingL"] = v.get("fing", M.FING_EAR)
    P["propoffL"] = v.get("off", M.grip_off(1))
    return P
if __name__ == "__main__":
    def goff(prop, c):
        return tuple(Vector(c) - T3.E3(*prop) @ Vector(T3.PHONE_C))
    def g2(p, d, e, **kw):
        a = T3.E3(p, 0, 0) @ Vector((0, 0, -1)); c = Vector((T3.PHONE_C[0], 0, 0)) + a * d + Vector((0, 0, -e))
        return dict(prop=(p, 0, 0), off=goff((p, 0, 0), c), shrug=-0.02, head=(1.5, 8, 0), **kw)
    VAR = eval(sys.argv[1])
    for i, v in enumerate(VAR):
        P = pose_of(v); D = k.solve(P); r = k.rest
        Sj, E, Wj = D["upper_arm.L"] @ r["upper_arm.L"], D["forearm.L"] @ r["forearm.L"], D["hand.L"] @ r["hand.L"]
        hc = D["head"] @ Vector(T3.HEAD_C)
        k.pose(P, frame=i + 1); sc.frame_set(i + 1); dg = bpy.context.evaluated_depsgraph_get()
        bw = world(body, dg); pw = world(ph, dg); hcw = np.array(k.arm.matrix_world @ hc); R = T3.HEAD_R * k.scale
        dh = R - np.linalg.norm(bw[hand] - hcw, axis=1); df = R - np.linalg.norm(bw[fa] - hcw, axis=1); gp = np.linalg.norm(pw - hcw, axis=1) - R
        from mathutils.bvhtree import BVHTree
        hw_ = world(k.hair, dg); bvh = BVHTree.FromPolygons([Vector(q) for q in hw_], [tuple(p.vertices) for p in k.hair.data.polygons]); nh = 0; dhh = 0.0
        for p in pw:
            loc, nor, idx, dist = bvh.find_nearest(Vector(p))
            if loc is not None and (Vector(p) - loc).dot(nor) < 0 and dist < 0.08: nh += 1; dhh = max(dhh, dist)
        print("   phone_in_hair %d pts of %d, deepest %.1f mm" % (nh, len(pw), dhh * 1000 / k.scale))
        ang = math.degrees((Sj - E).angle(Wj - E)); fav = (Wj - E).normalized(); hz = -(D["hand.L"].to_3x3() @ Vector((0, 0, 1)))
        print(i, {a: b for a, b in v.items()}, "\n   S-W %.3f elbow angle %.0f wrist bend %.0f | elbow %s wrist %s | hand_in_head %.1f mm (%d pts) forearm_in_head %.1f | phone gap %.1f mm | reach %s" % (
            (Wj - Sj).length, ang, math.degrees(fav.angle(hz)), tuple(round(x, 3) for x in E), tuple(round(x, 3) for x in Wj),
            max(0, dh.max()) * 1000 / k.scale, int((dh > 0).sum()), max(0, df.max()) * 1000 / k.scale, gp.min() * 1000 / k.scale, k.reach), flush=True)
