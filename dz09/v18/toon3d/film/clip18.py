"""film/clip18.py -- interpenetration check of the take on the evaluated meshes, every frame (no render).
  cutter (everything below its handle) against Kong's body mesh: points inside the body, deepest in set mm
  left hand / forearm / phone against the head sphere: deepest in set mm
-> out/clip18.json"""
import sys, os, math, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE); sys.path.insert(0, T3DIR); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import t3_studio as S, toon3d as T3, t3_face as FACE, perf
S.reset(); sc = S.setup(res=(72, 128), spp=1, blur=False, threads=1)
FACE.EXPR.setdefault("serious", dict(brow=(0.235, 0.39), eyes="oval", mouth="flat")); FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))
k = T3.Kong("kong", height=perf.KONG_H); cut = k.give("cutter", "R"); ph = k.give("phone", "L", on=False); tk = perf.Take()
k.bake(lambda t: tk.pose(t), 1, perf.NF, fps=perf.FPS)
MM = 600.0
def rest_co(ob):
    a = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def world(ob, dg):
    ev = ob.evaluated_get(dg); m = ev.to_mesh(); a = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", a); a = a.reshape(-1, 3); ev.to_mesh_clear()
    mw = np.array(ev.matrix_world); return a @ mw[:3, :3].T + mw[:3, 3]
body = k.body; polys = [tuple(p.vertices) for p in body.data.polygons]
gi = {g.name: g.index for g in body.vertex_groups}
def wsel(names):
    idx = [gi[n] for n in names if n in gi]; out = np.zeros(len(body.data.vertices))
    for v in body.data.vertices:
        for g in v.groups:
            if g.group in idx: out[v.index] += g.weight
    return out
armL = np.where(wsel(["hand.L", "forearm.L"]) > 0.9)[0]
notR = np.where(wsel(["hand.R", "forearm.R", "upper_arm.R"]) < 0.05)[0]          # the body without the arm that holds the cutter
keep = set(notR.tolist()); polys_b = [p for p in polys if all(i in keep for i in p)]
rc = rest_co(cut); low = np.where(rc[:, 2] < T3.HAND_Z - 0.13)[0]                 # the cutter below its D-handle
print("cutter test points", len(low), "arm.L points", len(armL), "body polys", len(polys_b))
R = T3.HEAD_R * perf.SC
out = dict(cutter_in_body=[], hand_in_head=[], phone_in_head=[])
for f in range(1, perf.NF + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    bw = world(body, dg); bvh = BVHTree.FromPolygons([Vector(v) for v in bw], polys_b)
    cw = world(cut, dg)[low]; deep = 0.0; nin = 0
    for p in cw:
        loc, nor, idx, dist = bvh.find_nearest(Vector(p))
        if loc is not None and (Vector(p) - loc).dot(nor) < 0 and dist < 0.3:
            nin += 1; deep = max(deep, dist)
    if nin: out["cutter_in_body"].append((f - 1, nin, round(deep * MM, 1)))
    hc = np.array(k.face_proj.evaluated_get(dg).matrix_world.translation)
    d = R - np.linalg.norm(bw[armL] - hc, axis=1)
    if d.max() > 0: out["hand_in_head"].append((f - 1, int((d > 0).sum()), round(float(d.max()) * MM, 1)))
    if (f - 1) / perf.FPS >= perf.T_GRAB:
        d = R - np.linalg.norm(world(ph, dg) - hc, axis=1)
        if d.max() > 0: out["phone_in_head"].append((f - 1, int((d > 0).sum()), round(float(d.max()) * MM, 1)))
res = {}
for kk, v in out.items():
    res[kk] = dict(frames=len(v), deepest_mm=max([x[2] for x in v], default=0.0), first=v[0] if v else None, worst=max(v, key=lambda x: x[2]) if v else None,
                   frame_list=[x[0] for x in v])
json.dump(res, open(os.path.join(HERE, "out", "clip18.json"), "w"), indent=1)
for kk, v in res.items(): print(kk, {a: b for a, b in v.items() if a != "frame_list"}, v["frame_list"][:40])
