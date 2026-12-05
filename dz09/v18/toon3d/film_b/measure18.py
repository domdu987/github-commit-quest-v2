"""film/measure18.py -- the take measured on Blender's EVALUATED mesh at quarter frames (no render): planted-foot drift, floor
penetration, joints, pops, secondary motion.  -> out/gait18.json
World units are stage units (1 unit = 0.60 m); results are given in millimetres of the set (x 600) .
"""
import sys, os, math, json, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); T3DIR = os.path.dirname(HERE); sys.path.insert(0, T3DIR); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Vector
import t3_studio as S, toon3d as T3, t3_face as FACE, perf
S.reset(); sc = S.setup(res=(72, 128), spp=1, blur=False, threads=1)
FACE.EXPR.setdefault("serious", dict(brow=(0.235, 0.39), eyes="oval", mouth="flat")); FACE.EXPR.setdefault("soft", dict(brow=(0.36, 0.30), eyes="oval", mouth="flat", brow_th=0.08))
k = T3.Kong("kong", height=perf.KONG_H); k.give("cutter", "R"); k.give("phone", "L", on=False); tk = perf.Take(); st = tk.st
k.bake(lambda t: tk.pose(t), 1, perf.NF, fps=perf.FPS)
MM = 600.0; sub = 4; n = perf.NF
ob = k.body; me = ob.data; nv = len(me.vertices)
rest = np.zeros(nv * 3); me.vertices.foreach_get("co", rest); rest = rest.reshape(-1, 3)
gi = {g.name: g.index for g in ob.vertex_groups}
def wsel(name):
    idx = gi[name]; out = np.zeros(nv)
    for v in me.vertices:
        for g in v.groups:
            if g.group == idx: out[v.index] = g.weight
    return out
boot = {s: np.where(wsel("foot." + s) + wsel("toe." + s) > 0.5)[0] for s in "LR"}
sole = {s: np.where((wsel("foot." + s) + wsel("toe." + s) > 0.99) & (rest[:, 2] < 0.002))[0] for s in "LR"}
CONTACT = 0.0015 * perf.SC; N = (n - 1) * sub + 1
Z = {s: np.zeros((N, len(sole[s]))) for s in "LR"}; XY = {s: np.zeros((N, len(sole[s]), 2)) for s in "LR"}; zmin = {s: np.zeros(N) for s in "LR"}
for i in range(N):
    f = 1 + i / sub; fi = int(math.floor(f)); sc.frame_set(fi, subframe=f - fi); dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg); m2 = ev.to_mesh(); co = np.zeros(nv * 3); m2.vertices.foreach_get("co", co); co = co.reshape(-1, 3); ev.to_mesh_clear()
    mw = np.array(ev.matrix_world); co = co @ mw[:3, :3].T + mw[:3, 3]
    for s in "LR":
        Z[s][i] = co[sole[s], 2]; XY[s][i] = co[sole[s], :2]; zmin[s][i] = co[boot[s], 2].min()
res = dict(frames=n, sub=sub, unit_mm=MM, sole_verts=len(sole["L"]))
W = dict(planted_quarter=0.0, planted_quarter_at=None, flat_quarter=0.0, planted_frame=0.0, planted_frame_at=None, stance_total=0.0, stance_total_at=None, zmin=0.0, zmin_at=None)
for s in "LR":
    c = np.abs(Z[s]) < CONTACT; d = np.linalg.norm(XY[s][1:] - XY[s][:-1], axis=2) * MM
    for i in range(2, N - 1):
        pl = c[i] & c[i - 1] & c[i - 2] & c[i + 1]
        if pl.any():
            m = float(d[i - 1][pl].max())
            if m > W["planted_quarter"]: W["planted_quarter"] = m; W["planted_quarter_at"] = (round((i / sub) / 24.0, 3), s)
            if pl.sum() >= 0.8 * c.shape[1]: W["flat_quarter"] = max(W["flat_quarter"], m)
    for i in range(sub, N, sub):
        pl = c[i - sub:i + 1].all(0)
        if pl.any():
            m = float((np.linalg.norm(XY[s][i] - XY[s][i - sub], axis=1) * MM)[pl].max())
            if m > W["planted_frame"]: W["planted_frame"] = m; W["planted_frame_at"] = (round((i / sub) / 24.0, 3), s)
    # whole stances: every sole vertex that stays on the floor from sample a to sample b: its total wander over the stance
    for v in range(c.shape[1]):
        col = c[:, v]; i = 0
        while i < N:
            if col[i]:
                j = i
                while j + 1 < N and col[j + 1]: j += 1
                if j - i >= sub:
                    p = XY[s][i:j + 1, v]; m = float(np.linalg.norm(p - p[0], axis=1).max() * MM)
                    if m > W["stance_total"]: W["stance_total"] = m; W["stance_total_at"] = (round((i / sub) / 24.0, 3), round((j / sub) / 24.0, 3), s)
                i = j + 1
            else: i += 1
    j = int(zmin[s].argmin())
    if zmin[s][j] * MM < W["zmin"]: W["zmin"] = float(zmin[s][j] * MM); W["zmin_at"] = (round((j / sub) / 24.0, 3), s)
res["mesh_mm"] = W
def wp(f, b): return k.arm.matrix_world @ (k.Dlog[f][b] @ k.rest[b])
kn = []; el = []
for f in range(1, n + 1):
    for s in "LR":
        h, kk, an = wp(f, "thigh." + s), wp(f, "shin." + s), wp(f, "foot." + s); kn.append(180 - math.degrees((h - kk).angle(an - kk)))
        sh, e, w = wp(f, "upper_arm." + s), wp(f, "forearm." + s), wp(f, "hand." + s); el.append(180 - math.degrees((sh - e).angle(w - e)))
res["joints"] = dict(knee_flex_deg=(round(min(kn), 1), round(max(kn), 1)), elbow_flex_deg=(round(min(el), 1), round(max(el), 1)), reach_error_mm=max(max(v.values()) for v in k.reach_log.values()) * MM)
pops = {}
for b in ("hips", "head", "hand.L", "hand.R", "prop.R", "foot.L", "foot.R"):
    X = np.array([list(wp(f, b)) for f in range(1, n + 1)]) * MM; a2 = np.linalg.norm(X[2:] - 2 * X[1:-1] + X[:-2], axis=1); v = np.linalg.norm(X[1:] - X[:-1], axis=1)
    pops[b] = dict(max_speed_mm_f=round(float(v.max()), 1), max_accel_mm_f2=round(float(a2.max()), 1), at_s=round((int(a2.argmax()) + 1) / 24.0, 2), p95_accel=round(float(np.percentile(a2, 95)), 1),
                   min_speed_mm_f=round(float(v.min()), 3))
res["pops"] = pops
# identical consecutive poses? (every frame must be new)
same = 0
for f in range(2, n + 1):
    dmax = max((wp(f, b) - wp(f - 1, b)).length for b in ("hips", "head", "hand.L", "hand.R", "chest")) * MM
    if dmax < 0.02: same += 1
res["frames_with_no_pose_change"] = same
hair = []; pack = []; cut = []
for f in range(1, n + 1):
    D = k.Dlog[f]; Rh = D["head"].to_3x3(); Rc = D["chest"].to_3x3()
    hair.append(max(math.degrees((Rh.inverted() @ D[b].to_3x3()).to_quaternion().angle) for b in D if b.startswith("hair.")))
    pack.append(math.degrees((Rc.inverted() @ D["pack"].to_3x3()).to_quaternion().angle))
    cut.append(math.degrees((D["hand.R"].to_3x3().inverted() @ D["prop.R"].to_3x3()).to_quaternion().angle))
res["secondary_deg"] = dict(hair_max=round(max(hair), 1), hair_p90=round(float(np.percentile(hair, 90)), 1), pack_max=round(max(pack), 1), cutter_in_hand_max=round(max(cut), 1))
res["events"] = st.ev
json.dump(res, open(os.path.join(HERE, "out", "gait18.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
