"""film_b/clipB.py -- checks of the take on the evaluated meshes, every frame, no render (shot B's phone business + the old clip18 tests).
All lengths in MODEL mm (the 1.80 m character; world / perf.SC).
  cutter_in_body   cutter (below its handle) inside the body mesh
  hand_in_head     left forearm / hand / FINGERS inside the head ball
  phone_in_head    phone inside the head ball
  phone_in_hair    phone points inside the hair mesh
  armL_in_body     left forearm / hand / fingers / phone inside torso, straps, radio, legs (after the phone is out of its pouch)
  ear_gap          per frame of the held pose: smallest distance phone -> head ball (negative = inside), height of the phone's top
                   end over the head's equator, and where its lower end points (distance to the mouth corner)
  head_yaw         per frame of B: skull yaw from the lens, decal (features) yaw from the lens after the face cheat
  face_cover       per frame of B: which of eyes / mouth points are hidden from the lens by the phone or the left arm
  cut_BC           phone centre speed per frame across the cut (a pop would show as a spike)
-> out/clipB.json     python3 clipB.py [--a 0 --b 240]"""
import sys, os, math, json, argparse
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE); sys.path.insert(0, T3DIR); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument("--a", type=int, default=0); ap.add_argument("--b", type=int, default=240); ap.add_argument("--tag", default="")
a = ap.parse_args()
import numpy as np, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import t3_studio as S, toon3d as T3, t3_face as FACE, perf
S.reset(); sc = S.setup(res=(72, 128), spp=1, blur=False, threads=1)
FACE.EXPR.setdefault("serious", dict(brow=(0.235, 0.39), eyes="oval", mouth="flat")); FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))
k = T3.Kong("kong", height=perf.KONG_H); cut = k.give("cutter", "R"); ph = k.give("phone", "L", on=True); tk = perf.Take()      # ON: a hidden object is not evaluated (clip18.py tested a phone that never moved)
k.bake(lambda t: tk.pose(t), 1, perf.NF, fps=perf.FPS)
MM = 1000.0 / perf.SC
def rest_co(ob):
    v = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", v); return v.reshape(-1, 3)
def world(ob, dg):
    ev = ob.evaluated_get(dg); m = ev.to_mesh(); v = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", v); v = v.reshape(-1, 3); ev.to_mesh_clear()
    mw = np.array(ev.matrix_world); return v @ mw[:3, :3].T + mw[:3, 3]
body = k.body; polys = [tuple(p.vertices) for p in body.data.polygons]
gi = {g.name: g.index for g in body.vertex_groups}
def wsel(ob, names):
    g2 = {g.name: g.index for g in ob.vertex_groups}; idx = [g2[n] for n in names if n in g2]; out = np.zeros(len(ob.data.vertices))
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group in idx: out[v.index] += g.weight
    return out
LARM = ["hand.L", "forearm.L", "fing1.L", "fing2.L"]
wl = wsel(body, LARM); armL = np.where(wl > 0.9)[0]
wl_all = wsel(body, LARM + ["upper_arm.L", "shoulder.L"]); wh = wsel(body, ["head"])
notR = np.where(wsel(body, ["hand.R", "forearm.R", "upper_arm.R", "fing1.R", "fing2.R"]) < 0.05)[0]
keepR = set(notR.tolist()); polys_b = [p for p in polys if all(i in keepR for i in p)]
keepT = set(np.where((wl_all < 0.02) & (wh < 0.5))[0].tolist()); polys_t = [p for p in polys if all(i in keepT for i in p)]     # torso + gear + legs + right arm
keepA = set(np.where(wl_all > 0.5)[0].tolist()); polys_a = [p for p in polys if all(i in keepA for i in p)]                      # the left arm (for cover tests)
hair = getattr(k, "hair", None); polys_h = [tuple(p.vertices) for p in hair.data.polygons] if hair else []
polys_p = [tuple(p.vertices) for p in ph.data.polygons]
rc = rest_co(cut); low = np.where(rc[:, 2] < T3.HAND_Z - 0.13)[0]
rp = rest_co(ph); zt = rp[:, 2].min(); zb = rp[:, 2].max()            # the phone runs toward the fingertips (-z at rest): its TOP end is z min
top_i = np.where(rp[:, 2] < zt + 0.004)[0]; bot_i = np.where(rp[:, 2] > zb - 0.004)[0]
print("cutter pts", len(low), "armL pts", len(armL), "torso polys", len(polys_t), "armL polys", len(polys_a), "hair polys", len(polys_h), flush=True)
R = T3.HEAD_R * perf.SC
def inside(bvh, pts, lim=0.3):
    n = 0; deep = 0.0
    for p in pts:
        loc, nor, idx, dist = bvh.find_nearest(Vector(p))
        if loc is not None and (Vector(p) - loc).dot(nor) < 0 and dist < lim: n += 1; deep = max(deep, dist)
    return n, deep
FEAT = dict(eyeL=(0.32, -0.02), eyeR=(-0.32, -0.02), eyeL_top=(0.32, 0.17), eyeL_bot=(0.32, -0.21), eyeR_top=(-0.32, 0.17), eyeR_bot=(-0.32, -0.21),
            mouth=(0.0, -0.50), mouth_L=(0.17, -0.50), mouth_R=(-0.17, -0.50), mouth_low=(0.0, -0.66), browL=(0.40, 0.33), browR=(-0.40, 0.33))
out = dict(cutter_in_body=[], hand_in_head=[], phone_in_head=[], phone_in_hair=[], armL_in_body=[]); gap = []; yaw = []; cover = []; pc = {}
for f in range(a.a + 1, min(a.b, perf.NF) + 1):
    g = f - 1; t = g / float(perf.FPS); shot = perf.shot_of(t)
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    bw = world(body, dg); bv = [Vector(v) for v in bw]
    n, d = inside(BVHTree.FromPolygons(bv, polys_b), world(cut, dg)[low])
    if n: out["cutter_in_body"].append((g, n, round(d * MM, 1)))
    Mh = k.arm.matrix_world @ k.Dlog[f]["head"]; hc = np.array(Mh @ Vector(T3.HEAD_C)); Rh = Mh.to_3x3().normalized()
    d = R - np.linalg.norm(bw[armL] - hc, axis=1)
    if d.max() > 0: out["hand_in_head"].append((g, int((d > 0).sum()), round(float(d.max()) * MM, 1)))
    pw = world(ph, dg); pc[g] = pw.mean(axis=0)
    if t >= perf.T_GRAB:
        dd = np.linalg.norm(pw - hc, axis=1) - R
        if dd.min() < 0: out["phone_in_head"].append((g, int((dd < 0).sum()), round(float(-dd.min()) * MM, 1)))
        if hair is not None:
            hw_ = world(hair, dg); n, d = inside(BVHTree.FromPolygons([Vector(v) for v in hw_], polys_h), pw, 0.08)
            if n: out["phone_in_hair"].append((g, n, round(d * MM, 1)))
    if t >= perf.T_GRAB + 0.30:
        n, d = inside(BVHTree.FromPolygons(bv, polys_t), np.concatenate([pw, bw[armL]]), 0.10)
        if n: out["armL_in_body"].append((g, n, round(d * MM, 1)))
    if shot == "B":
        cam = perf.camera_of(tk, shot, t)[0]; c = Vector(cam) - Vector(hc); ch = Vector((c.x, c.y, 0)).normalized()
        fw = Rh @ Vector((0, -1, 0)); fh = Vector((fw.x, fw.y, 0)).normalized()
        ys = math.degrees(math.atan2(fh.x * ch.y - fh.y * ch.x, fh.dot(ch)))
        q = k.cheat_quat((Mh.inverted() @ Vector(cam)) - Vector(T3.HEAD_C)); Rd = Rh @ q.to_matrix()
        dw = Rd @ Vector((0, -1, 0)); dh = Vector((dw.x, dw.y, 0)).normalized()
        yd = math.degrees(math.atan2(dh.x * ch.y - dh.y * ch.x, dh.dot(ch)))
        yaw.append((g, round(ys, 1), round(yd, 1)))
        # features hidden from the lens by the phone or the left arm
        hid = []
        bva = BVHTree.FromPolygons(bv, polys_a); bvp = BVHTree.FromPolygons([Vector(v) for v in pw], polys_p) if t >= perf.T_GRAB else None
        for name, (u, v) in FEAT.items():
            y = -math.sqrt(max(1e-6, 1 - u * u - v * v)); pt = Vector(hc) + (Rd @ Vector((u, y, v))) * R
            dr = pt - Vector(cam); L = dr.length; dr.normalize()
            for bvh in (bva, bvp):
                if bvh is None: continue
                hit = bvh.ray_cast(Vector(cam), dr, L - 0.01)
                if hit[0] is not None: hid.append(name); break
        if hid: cover.append((g, hid))
        if t >= perf.T_RAISE + perf.UP + 0.10:
            dd = np.linalg.norm(pw - hc, axis=1) - R
            top = pw[top_i].mean(axis=0); bot = pw[bot_i].mean(axis=0)
            up = Rh @ Vector((0, 0, 1)); htop = (Vector(top) - Vector(hc)).dot(up)
            mc = Vector(hc) + (Rd @ Vector((0.17, -math.sqrt(1 - 0.17 ** 2 - 0.25), -0.50))) * R
            gap.append((g, round(float(dd.min()) * MM, 1), round(htop * MM, 0), round((Vector(bot) - mc).length * MM, 0)))
res = {}
for kk, v in out.items():
    res[kk] = dict(frames=len(v), deepest_mm=max([x[2] for x in v], default=0.0), first=v[0] if v else None, worst=max(v, key=lambda x: x[2]) if v else None,
                   frame_list=[x[0] for x in v])
if gap:
    gg = [x[1] for x in gap]
    res["ear_gap"] = dict(frames=(gap[0][0], gap[-1][0]), gap_mm_min=min(gg), gap_mm_max=max(gg), top_above_equator_mm=(min(x[2] for x in gap), max(x[2] for x in gap)),
                          low_end_to_mouth_corner_mm=(min(x[3] for x in gap), max(x[3] for x in gap)), per_frame=gap)
if yaw:
    sp = [x for x in yaw if 115 <= x[0] <= 168]
    res["head_yaw"] = dict(skull_max_abs=max(abs(x[1]) for x in yaw), decal_max_abs=max(abs(x[2]) for x in yaw), worst=max(yaw, key=lambda x: abs(x[1])),
                           speaking_skull_max_abs=max([abs(x[1]) for x in sp], default=None), speaking_decal_max_abs=max([abs(x[2]) for x in sp], default=None), per_frame=yaw)
res["face_cover"] = dict(frames=len(cover), list=cover)
gs = sorted(pc); res["cut_BC"] = [(g, round(float(np.linalg.norm(pc[g] - pc[g - 1])) * MM, 1)) for g in gs if g - 1 in pc and 160 <= g <= 190]
json.dump(res, open(os.path.join(HERE, "out", "clipB%s.json" % a.tag), "w"), indent=1)
for kk, v in res.items():
    if isinstance(v, dict): print(kk, {x: y for x, y in v.items() if x not in ("frame_list", "per_frame", "list")}, (v.get("frame_list") or v.get("list") or [])[:60])
    else: print(kk, v)
if gap: print("gap per frame", gap)
if yaw: print("yaw (g, skull, decal)", yaw[::3])
