"""proof2.py -- proofs and checks of the costume2 layer (studio settings of ../turnaround.py, 2 threads).

    python3 proof2.py test crew2 [0,40,180] [W H]     # quick stills of one kit -> out/test_<kit>_<ang>.png
    python3 proof2.py ba                              # -> before_after.png (+ out/ba_cost.json)
    python3 proof2.py lineup                          # -> lineup2.png
    python3 proof2.py walk                            # -> walk_stills.png (walk still per principal + the driver seated)
    python3 proof2.py check                           # -> out/checks2.json (parts following the body through walk / turn / idle)
    python3 proof2.py outline                         # -> out/outline2.json (ink width of added parts vs body, from out/ba_*.png)
"""
import sys, os, math, time, json
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, T); sys.path.insert(0, os.path.join(T, "cast"))
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw, ImageFont
import t3_studio as S, toon3d as T3, t3_motion as M, cast3d as C3, costume2 as C2

OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
FONT = lambda s: ImageFont.truetype(T3.FONT, s)
LENS, DIST, THREADS = 220.0, 14.0, int(os.environ.get("C2_THREADS", "2"))


def setup(res):
    S.reset(); sc = S.setup(res=res, spp=96, blur=False, denoise=True, noise=0.01, threads=THREADS); S.studio(); T3.set_env(size=0.85)
    return sc


def neutral(a):
    P = T3.rest_pose() if not hasattr(a, "spec") else C3.neutral_pose(a)
    return C2.pose(a, P)


def shot(a, f, ang, res, path, zc=0.92, aim=(0.0, 0.0), dist=DIST, lens=LENS):
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = res; r = math.radians(ang)
    S.camera((aim[0] + dist * math.sin(r), aim[1] - dist * math.cos(r), zc + 0.25), (aim[0], aim[1], zc), lens)
    c0 = time.process_time(); t0 = time.time(); S.render(path, [a], frame=f)
    return time.time() - t0, time.process_time() - c0


def kong_action(a):
    """Kong braced with the cutter up in both hands' reach: a working pose."""
    P = T3.rest_pose()
    P["hips"] = (0.0, -0.02, -0.07, 6.0, -8.0, 0.0); P["spine"] = (6.0, -6.0, 0.0); P["chest"] = (5.0, -10.0, 0.0); P["head"] = (-6.0, 14.0, 0.0)
    P["footL"] = (T3.STANCE_X + 0.03, -0.20, 0.0, 14.0, 0.0); P["footR"] = (-T3.STANCE_X - 0.03, 0.16, 0.0, -24.0, 0.0)
    P["armR"] = T3.arm_fk(58, 14, 62, side=-1); P["armL"] = T3.arm_fk(40, 22, 78, side=1); P["propR"] = (-60.0, 0.0, 0.0)
    P["face"] = dict(expr="shouting", mouth=2, blink=0, gaze=(0.0, 0.0))
    return P


def build(kit, name=None, dressed=True):
    base = C2.KITS[kit]["base"]; name = name or (kit if dressed else kit + "_b")
    a = T3.Kong(name) if base is None else C3.Figure(name, base)
    if base is None: a.give("cutter", "R")
    if dressed: C2.dress(a, kit)
    return a


def action_pose(kit, a):
    if kit == "kong_plus": return kong_action(a)
    if kit == "crew2": return C3.pose_call(a)
    if kit == "driver2": return C3.pose_lunge(a)
    return C2.pose(a, C3.pose_scared(a))


def test(kit, angs=(0, 40, 180), res=(432, 760)):
    setup(res); a = build(kit); a.pose(neutral(a), frame=1); a.pose(action_pose(kit, a), frame=2)
    h = getattr(a, "height", 1.80); zc = 0.90 * h / 1.80 + 0.03; tiles = []
    for ang in angs:
        fp = os.path.join(OUT, "test_%s_%s.png" % (kit, ang)); f = 2 if ang == "a" else 1
        w, cpu = shot(a, f, 25 if ang == "a" else float(ang), res, fp, zc, dist=DIST * (1.25 if kit in ("salaryman",) else 1.0)); tiles.append(Image.open(fp).convert("RGB")); print(kit, ang, "wall %.1f cpu %.1f" % (w, cpu))
    sh = Image.new("RGB", (res[0] * len(tiles), res[1]), (255, 255, 255))
    for i, t in enumerate(tiles): sh.paste(t, (i * res[0], 0))
    sh.save(os.path.join(OUT, "test_%s.png" % kit)); print("verts kit", len(a.kit.data.vertices) if getattr(a, "kit", None) else 0, "body", len(a.body.data.vertices))


BA = [("crew2", "YOUNG RESCUE WORKER", 20, (0.0, 0.0)), ("driver2", "ZOMBIE DRIVER", 55, (0.0, -0.22)), ("kong_plus", "KONG  |  KONG PLUS (optional kit)", 30, (0.0, -0.05))]
NOTES = {
    "crew2": "unit kit: black harness + RESCUE chest and back plates, torch, coiled radio cable, reflective cuffs, kneepads, drop pouch, medic pouch, spare gloves, carabiner, watch. Rookie: yellow arm band, helmet with headlamp on his belt. Fringe off the brows.",
    "driver2": "salaryman who turned: #c4cdb2 speckled, veined skin, dark sockets, bite on the jaw; one blood shape under the bite, seat-belt mark; loosened twisted tie, open collar, ID lanyard and card, pen, gold watch, torn right sleeve with scratches, creased trousers, stray hair.",
    "kong_plus": "the approved Kong is unchanged (left). Plus = kneepads, reflective cuffs + sleeve edges, torch, coiled cable, RESCUE plate on the pack, rope coil, carabiner, taped forearm, watch, mud on the boots.",
}


def ba():
    PW, PH = 432, 760; setup((PW, PH)); HEAD = 96; RH = PH + 86; cost = []
    sh = Image.new("RGB", (PW * 5, HEAD + RH * len(BA)), (255, 255, 255)); dr = ImageDraw.Draw(sh)
    dr.text((16, 10), "DEAD ZONE 09 - costume pass 2 (v18/toon3d/costume2): BEFORE = current 3D cast, AFTER = the same figure + costume2.dress()", font=FONT(27), fill=(20, 20, 20))
    dr.text((16, 52), "same camera and scale inside a row; studio light and settings of Kong's turnaround; added parts ride the existing bones", font=FONT(19), fill=(90, 90, 90))
    acts = {}
    for kit, title, aang, aim in BA:
        acts[kit] = (build(kit, dressed=False), build(kit))
    for ri, (kit, title, aang, aim) in enumerate(BA):
        b, a = acts[kit]; y0 = HEAD + ri * RH
        for pair in acts.values():
            for o in pair: o.hide(True)
        dr.rectangle([0, y0, PW * 5, y0 + 40], fill=(30, 30, 34)); dr.text((14, y0 + 7), title, font=FONT(22), fill=(255, 255, 255))
        dr.rectangle([0, y0 + 40, PW * 5, y0 + 84], fill=(246, 240, 228))
        words = NOTES[kit].split(" "); line = ""; yy = y0 + 43
        for wd in words:
            if dr.textlength(line + " " + wd, font=FONT(15)) > PW * 5 - 30: dr.text((14, yy), line, font=FONT(15), fill=(60, 50, 40)); yy += 19; line = wd
            else: line = (line + " " + wd).strip()
        dr.text((14, yy), line, font=FONT(15), fill=(60, 50, 40))
        h = getattr(a, "height", 1.80); zc = 0.90 * h / 1.80 + 0.03; y = y0 + 86
        for o in (b, a): o.pose(neutral(o), frame=1); o.pose(action_pose(kit, o), frame=2)
        panels = [("BEFORE (current) - front", b, 1, 0, (0, 0)), ("AFTER - front", a, 1, 0, (0, 0)), ("AFTER - 3/4", a, 1, 40, (0, 0)), ("AFTER - back", a, 1, 180, (0, 0)), ("AFTER - action", a, 2, aang, aim)]
        for pi, (lab, o, f, ang, am) in enumerate(panels):
            b.hide(o is not b); a.hide(o is not a)
            fp = os.path.join(OUT, "ba_%s_%d.png" % (kit, pi)); w, cpu = shot(o, f, ang, (PW, PH), fp, zc, am)
            cost.append(dict(kit=kit, view=lab, wall_s=round(w, 2), cpu_s=round(cpu, 2), verts=int(sum(len(x.data.vertices) for x in o.objects if x.type == "MESH" and not x.name.endswith("_ink")))))
            sh.paste(Image.open(fp).convert("RGB"), (pi * PW, y)); dr.rectangle([pi * PW + 6, y + 6, pi * PW + 12 + dr.textlength(lab, font=FONT(18)), y + 32], fill=(255, 255, 255) if pi else (255, 236, 200))
            dr.text((pi * PW + 9, y + 8), lab, font=FONT(18), fill=(20, 20, 20)); print(kit, lab, "wall %.1f cpu %.1f" % (w, cpu), flush=True)
        dr.line([(PW, y), (PW, y + PH)], fill=(200, 60, 60), width=3)
    sh.save(os.path.join(HERE, "before_after.png")); json.dump(cost, open(os.path.join(OUT, "ba_cost.json"), "w"), indent=1); print("before_after", sh.size)


ROW1 = [("kong", None, "KONG (current, approved)"), ("kongp", "kong_plus", "KONG PLUS (optional)"), ("crew", "crew2", "YOUNG RESCUE WORKER"), ("driver", "driver2", "ZOMBIE DRIVER")]
ROW2 = [("x1", "rider", "delivery rider"), ("x2", "office_woman", "office woman"), ("x3", "salaryman", "salaryman, umbrella"), ("x4", "poncho", "rain poncho"), ("x5", "worker", "site worker"), ("x6", "student", "student"), ("x7", "teen", "teen, cap")]


def lineup():
    RW = 2160; width = 6.9; ppm = RW / width; rows = []
    for ri, (ROW, RH, ztop) in enumerate(((ROW1, 760, 1.98), (ROW2, 860, 2.26))):
        setup((RW, RH)); sc = bpy.context.scene; acts = []; dx = width / (len(ROW) + 0.15); x0 = -dx * (len(ROW) - 1) / 2
        for i, (nm, kit, lab) in enumerate(ROW):
            if kit is None: a = T3.Kong(nm); a.give("cutter", "R")
            else: a = build(kit, nm)
            a.place((x0 + i * dx, 0, 0)); a.pose(neutral(a), frame=1); acts.append(a)
        d = 30.0; zc = ztop - (RH / ppm) / 2 + 0.0
        S.camera((0, -d, zc + 0.3), (0, 0, zc), 36.0 * d / width)
        fp = os.path.join(OUT, "lineup2_row%d.png" % ri); c0 = time.process_time(); t0 = time.time(); S.render(fp, acts, frame=1); print("row", ri, "wall %.1f cpu %.1f" % (time.time() - t0, time.process_time() - c0), flush=True)
        from bpy_extras.object_utils import world_to_camera_view as w2c
        im = Image.open(fp).convert("RGB"); dr = ImageDraw.Draw(im); dg = bpy.context.evaluated_depsgraph_get()
        for i, ((nm, kit, lab), a) in enumerate(zip(ROW, acts)):
            x = x0 + i * dx; zmax = 0.0
            oe = a.hair.evaluated_get(dg); me = oe.to_mesh(); zmax = max((oe.matrix_world @ v.co).z for v in me.vertices); oe.to_mesh_clear()
            px = w2c(sc, sc.camera, Vector((x, 0, 0))).x * RW; py0 = (1 - w2c(sc, sc.camera, Vector((x, 0, 0))).y) * RH; pyt = (1 - w2c(sc, sc.camera, Vector((x, 0, zmax))).y) * RH
            tw = dr.textlength(lab, font=FONT(20)); dr.text((px - tw / 2, RH - 34), lab, font=FONT(20), fill=(20, 20, 20))
            t2 = "%.2f m" % zmax; dr.text((px - dx * ppm * 0.46, pyt - 6), t2, font=FONT(15), fill=(190, 40, 40))
        rows.append(im)
    HEAD = 60; sh = Image.new("RGB", (RW, HEAD + sum(r.size[1] for r in rows)), (253, 243, 232)); dr = ImageDraw.Draw(sh)
    dr.text((14, 14), "DEAD ZONE 09 - cast lineup with costume pass 2, true relative scale, both rows at the same scale (red: soles to the top of hair / headwear, model metres)", font=FONT(21), fill=(20, 20, 20))
    y = HEAD
    for r in rows: sh.paste(r, (0, y)); y += r.size[1]
    sh.save(os.path.join(HERE, "lineup2.png")); print("lineup2", sh.size)


def walk_fn(a, heading=0.0, center=(0.0, 0.0)):
    st = M.Steps(center=center, heading=heading, stance=a.spec["stance"] if hasattr(a, "spec") else T3.STANCE_X, cutter=not hasattr(a, "spec"))
    st.wait(0.3); st.walk(4); st.wait(0.3); st.turn(180); st.wait(0.2); st.walk(2); st.wait(0.3)
    def pose_fn(t):
        P = st.pose(t); M.idle(P, t, 1.0); M.blink(P, t)
        P["face"] = dict(P.get("face", {}), expr=getattr(a, "default_expr", "determined")); return C2.pose(a, P)
    return st, pose_fn


def walk():
    PW, PH = 432, 760; setup((PW, PH)); tiles = []
    for kit in ("crew2", "driver2", "kong_plus"):
        a = build(kit); st, fn = walk_fn(a); f0 = 100; a.bake(fn, f0, f0 + int(st.t * 24) + 1)
        h = getattr(a, "height", 1.80); zc = 0.90 * h / 1.80 + 0.03
        for f, ang in ((f0 + 27, 62), (f0 + 34, 150)):
            D = a.Dlog[f]; p = a.arm.matrix_world @ (D["hips"] @ Vector((0, 0, 0.86)))
            fp = os.path.join(OUT, "walk_%s_%d.png" % (kit, f)); w, cpu = shot(a, f, ang, (PW, PH), fp, zc, (p.x, p.y)); tiles.append(("%s  walk, frame %d" % (kit, f - f0), fp)); print(kit, f, "wall %.1f" % w, flush=True)
        a.hide(True)
    import cast_shots as CS
    a = build("driver2", "drv_seat"); a.pose(CS.seated(a, 0.0), frame=1); a.pose(CS.seated(a, 1.0), frame=2)
    for f, lab in ((1, "driver2 seated, slack (S18 pose)"), (2, "driver2 seated, head lift (S20 pose)")):
        fp = os.path.join(OUT, "seat_%d.png" % f); shot(a, f, 35, (PW, PH), fp, 0.78, (0.0, -0.20), dist=DIST * 0.82); tiles.append((lab, fp))
    sh = Image.new("RGB", (PW * 4, PH * 2 + 44), (255, 255, 255)); dr = ImageDraw.Draw(sh)
    dr.text((12, 10), "costume2: kits through the motion library (t3_motion walk, 2 frames each) + the driver in the seated poses of cast_shots.py (no seat drawn)", font=FONT(19), fill=(20, 20, 20))
    for i, (lab, fp) in enumerate(tiles):
        x, y = (i % 4) * PW, 44 + (i // 4) * PH; sh.paste(Image.open(fp).convert("RGB"), (x, y)); dr.text((x + 8, y + 6), lab, font=FONT(16), fill=(20, 20, 20))
    sh.save(os.path.join(HERE, "walk_stills.png")); print("walk_stills", sh.size)



def walkx(kits, frames=(146,), angs=(90, 215), res=(360, 640)):
    """extra walking stills of any kit at chosen frames of the same walk as `check` (frame numbers as `check` prints them)."""
    setup(res); tiles = []
    for kit in kits:
        a = build(kit); st, fn = walk_fn(a); f0 = 100; a.bake(fn, f0, f0 + int(st.t * 24) + 1); h = getattr(a, "height", 1.80); zc = 0.90 * h / 1.80 + 0.03
        for fr in frames:
            for ang in angs:
                f = f0 + fr; D = a.Dlog[f]; p = a.arm.matrix_world @ (D["hips"] @ Vector((0, 0, 0.86)))
                fp = os.path.join(OUT, "walkx_%s_%d_%d.png" % (kit, fr, ang)); w, cpu = shot(a, f, ang, res, fp, zc, (p.x, p.y)); tiles.append(("%s walk, frame %d" % (kit, fr), fp)); print(kit, fr, ang, "wall %.1f" % w, flush=True)
        a.hide(True)
    n = len(tiles); sh = Image.new("RGB", (res[0] * n, res[1]), (255, 255, 255)); dr = ImageDraw.Draw(sh)
    for i, (lab, fp) in enumerate(tiles): sh.paste(Image.open(fp).convert("RGB"), (i * res[0], 0)); dr.text((i * res[0] + 8, 6), lab, font=FONT(15), fill=(20, 20, 20))
    sh.save(os.path.join(HERE, "walk_extras.png")); print("walk_extras", sh.size)

def eval_mesh(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg); me = oe.to_mesh()
    V = np.array([tuple(v.co) for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; oe.to_mesh_clear(); return V, F


def signed(tree, P):
    out = np.zeros(len(P))
    for i, p in enumerate(P):
        co, nrm, fi, dist = tree.find_nearest(Vector(p))
        out[i] = dist if (Vector(p) - co).dot(nrm) >= 0 else -dist
    return out


def _components(ob):
    """closed parts of a mesh object: [(vertex index array, local faces, dominant bone)]."""
    me = ob.data; n = len(me.vertices); par = list(range(n))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    polys = [tuple(pl.vertices) for pl in me.polygons]
    for f in polys:
        r = find(f[0])
        for j in f[1:]: par[find(j)] = r
    root = np.array([find(i) for i in range(n)]); gname = [g.name for g in ob.vertex_groups]
    dom = np.array([max(v.groups, key=lambda g: g.weight).group if len(v.groups) else -1 for v in me.vertices])
    froot = np.array([root[f[0]] for f in polys]); out = []
    for r in np.unique(root):
        idx = np.where(root == r)[0]; loc = {int(i): k for k, i in enumerate(idx)}
        faces = [tuple(loc[j] for j in polys[k]) for k in np.where(froot == r)[0]]
        d = dom[idx]; d = d[d >= 0]; bone = gname[np.bincount(d).argmax()] if len(d) else "?"
        out.append((idx, faces, bone))
    return out, dom, gname


def check(kits=("crew2", "driver2", "kong_plus", "rider", "office_woman", "salaryman", "poncho", "worker", "student", "teen")):
    """every added part through the motion library (wait, walk 4 steps, turn 180, walk 2, + idle and blink; every 2nd frame,
    every 2nd kit vertex). Evaluated (posed) meshes, model mm.
    slip  = how far a kit vertex moves relative to the body vertex under it: its anchor = the nearest body vertex AT REST that
            is driven by the same bone (within 30 mm); slip = max | distance(frame) - distance(rest) |. 0 = it rides the surface.
    pen   = new penetration: kit vertices that are outside a closed body part at rest (by > 2 mm) and inside it in a frame
            (nearest-surface sign confirmed by ray parity; deepest vertex, the body part's dominant bone, the frame). A vertex on
            the BACK of a thick item that the thigh or a hand passes through counts too, so compare with the item's thickness."""
    from mathutils.kdtree import KDTree
    S.reset(); S.setup(res=(64, 64)); S.studio(); res = {}
    for kit in kits:
        a = build(kit); a.pose(neutral(a), frame=1); bpy.context.scene.frame_set(1)
        objs = [a.body] + ([a.pack] if getattr(a, "pack", None) else [])
        comps = []; anchors = {}
        for oi, o in enumerate(objs):
            cs, dom, gname = _components(o); comps += [(oi, idx, faces, bone) for idx, faces, bone in cs]
            for g in np.unique(dom[dom >= 0]): anchors.setdefault(gname[g], []).append((oi, np.where(dom == g)[0]))
        _c, kdom, kg = _components(a.kit)
        nk = len(a.kit.data.vertices); sel = np.arange(0, nk, 2)
        def bodies(): return [eval_mesh(o)[0] for o in objs]
        Vb = bodies(); Vk = eval_mesh(a.kit)[0]
        anc = {}                                                # kit vertex -> (object, body vertex, rest distance)
        for bone, lst in anchors.items():
            ks = sel[np.array([kg[kdom[i]] == bone if kdom[i] >= 0 else False for i in sel])]
            if not len(ks): continue
            pts = [(oi, int(j)) for oi, idx in lst for j in idx]; kd = KDTree(len(pts))
            for q, (oi, j) in enumerate(pts): kd.insert(Vb[oi][j], q)
            kd.balance()
            for i in ks:
                co, q, dist = kd.find(Vk[i])
                if dist < 0.030: anc[int(i)] = (pts[q][0], pts[q][1], dist)
        def inside_depths(Vb_, Vk_, only=None):
            out = {}
            for ci, (oi, idx, faces, bone) in enumerate(comps):
                P = Vb_[oi][idx]; lo = P.min(0) - 0.004; hi = P.max(0) + 0.004
                cand = sel[np.all((Vk_[sel] > lo) & (Vk_[sel] < hi), axis=1)]
                if only is not None: cand = cand[only[ci][cand]]
                if not len(cand): continue
                tree = BVHTree.FromPolygons([tuple(v) for v in P], faces)
                for i in cand:
                    co, nrm, fi, dist = tree.find_nearest(Vector(Vk_[i]))
                    if co is None: continue
                    sd = dist if (Vector(Vk_[i]) - co).dot(nrm) >= 0 else -dist
                    if sd < 0:                                # confirm "inside" by ray parity (the nearest-normal sign fails beside open rims and sharp edges)
                        n_hit = 0; o_ = Vector(Vk_[i]); dv = Vector((0.31, 0.17, 0.93)).normalized()
                        for _k in range(40):
                            h = tree.ray_cast(o_, dv)
                            if h[0] is None: break
                            n_hit += 1; o_ = h[0] + dv * 1e-5
                        if n_hit % 2 == 0: sd = dist
                    out[(ci, int(i))] = sd
            return out
        rest = inside_depths(Vb, Vk)
        elig = [np.ones(nk, bool) for _ in comps]
        for (ci, i), sd in rest.items():
            if sd < 0.002: elig[ci][i] = False
        st, fn = walk_fn(a); f0 = 100; f1 = f0 + int(st.t * 24) + 1; a.bake(fn, f0, f1)
        tag_of = np.full(nk, -1); tnames = []
        for tg, v0, v1 in a.kit_tags:
            if tg not in tnames: tnames.append(tg)
            tag_of[v0:v1] = tnames.index(tg)
        rows = {tg: dict(verts=int((tag_of == k).sum()), anchored=0, slip_max_mm=0.0, pen_max_mm=0.0, pen_into=None, pen_frame=None, pen_verts=0) for k, tg in enumerate(tnames)}
        for i in anc: rows[tnames[tag_of[i]]]["anchored"] += 1
        for f in range(f0, f1 + 1, 2):
            bpy.context.scene.frame_set(f); Vb = bodies(); Vk = eval_mesh(a.kit)[0]
            for i, (oi, j, d0) in anc.items():
                s = abs(float(np.linalg.norm(Vk[i] - Vb[oi][j])) - d0) * 1000; r = rows[tnames[tag_of[i]]]
                if s > r["slip_max_mm"]: r["slip_max_mm"] = round(s, 2)
            cnt = {}
            for (ci, i), sd in inside_depths(Vb, Vk, elig).items():
                if sd >= -0.0005: continue
                r = rows[tnames[tag_of[i]]]; cnt[tnames[tag_of[i]]] = cnt.get(tnames[tag_of[i]], 0) + 1
                if -sd * 1000 > r["pen_max_mm"]: r["pen_max_mm"] = round(-sd * 1000, 1); r["pen_into"] = comps[ci][3]; r["pen_frame"] = f - f0
            for tg, n in cnt.items(): rows[tg]["pen_verts"] = max(rows[tg]["pen_verts"], n)
        res[kit] = dict(frames=f1 - f0, kit_verts=nk, body_verts=int(sum(len(o.data.vertices) for o in objs) + len(a.hair.data.vertices)), parts=rows)
        print("==", kit, "kit verts", nk, "body+hair verts", res[kit]["body_verts"], "frames", f1 - f0)
        for tg, r in rows.items(): print("   %-13s verts %5d anchored %5d  slip max %5.2f mm | new penetration max %5.1f mm into %s (frame %s, %d verts)" % (tg, r["verts"], r["anchored"] * 2, r["slip_max_mm"], r["pen_max_mm"], r["pen_into"], r["pen_frame"], r["pen_verts"] * 2))
        sys.stdout.flush()
        for o in list(a.objects): bpy.data.objects.remove(o)
        json.dump(res, open(os.path.join(OUT, "checks2.json"), "w"), indent=1)


def outline():
    """ink width on the SILHOUETTE of the front stills of `ba` (px of the 760-high panel): the first dark run (luminance < 90)
    from the left and from the right on every row. Rows where the after-silhouette sits >= 3 px outside the before-silhouette
    are rows where an ADDED part makes the outline; the other rows are the body's own outline in the same picture."""
    res = {}
    for kit, *_ in BA:
        L = {}
        for tag, i in (("before", 0), ("after", 1)):
            im = np.asarray(Image.open(os.path.join(OUT, "ba_%s_%d.png" % (kit, i))).convert("RGB")).astype(float); lum = im @ np.array([0.299, 0.587, 0.114]); rows = {}
            for y in range(lum.shape[0]):
                d = lum[y] < 90.0; xs = np.where(d)[0]
                if not len(xs): continue
                a0 = xs[0]; a1 = a0
                while a1 + 1 < len(d) and d[a1 + 1]: a1 += 1
                b1 = xs[-1]; b0 = b1
                while b0 - 1 >= 0 and d[b0 - 1]: b0 -= 1
                rows[y] = (a0, a1 - a0 + 1, b1, b1 - b0 + 1)
            L[tag] = rows
        kitw = []; bodyw = []; befw = []
        for y, (a0, wa, b1, wb) in L["after"].items():
            if y not in L["before"]: continue
            c0, wc, d1, wd = L["before"][y]; befw += [wc, wd]
            (kitw if a0 <= c0 - 3 else bodyw).append(wa); (kitw if b1 >= d1 + 3 else bodyw).append(wb)
        f = lambda v: dict(n=len(v), median_px=float(np.median(v)) if v else None, p25=float(np.percentile(v, 25)) if v else None, p75=float(np.percentile(v, 75)) if v else None)
        res[kit] = dict(before_body=f(befw), after_body_rows=f(bodyw), after_added_part_rows=f(kitw)); print(kit, res[kit])
    json.dump(res, open(os.path.join(OUT, "outline2.json"), "w"), indent=1)


def tests(kits, res=(300, 530)):
    setup(res); tiles = []; acts = [build(k) for k in kits]
    for kit, a in zip(kits, acts):
        for o in acts: o.hide(o is not a)
        a.pose(neutral(a), frame=1); a.pose(action_pose(kit, a), frame=2); h = getattr(a, "height", 1.80); zc = 0.90 * h / 1.80 + (0.16 if kit == "salaryman" else 0.03)
        for f, ang in ((1, 0), (1, 140), (2, 30)):
            fp = os.path.join(OUT, "t_%s_%d_%d.png" % (kit, f, ang)); w, cpu = shot(a, f, ang, res, fp, zc, dist=DIST * (1.22 if kit == "salaryman" else 1.0)); tiles.append(fp); print(kit, ang, "wall %.1f cpu %.1f" % (w, cpu), flush=True)
    sh = Image.new("RGB", (res[0] * 3 * 2, res[1] * ((len(kits) + 1) // 2)), (255, 255, 255))
    for i, fp in enumerate(tiles): sh.paste(Image.open(fp).convert("RGB"), ((i % 6) * res[0], (i // 6) * res[1]))
    sh.save(os.path.join(OUT, "tests_%s.png" % "_".join(k[:3] for k in kits))); print("saved")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "test":
        angs = [x if x == "a" else float(x) for x in (sys.argv[3].split(",") if len(sys.argv) > 3 else ["0", "40", "180"])]
        test(sys.argv[2], angs, (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (432, 760))
    elif cmd == "tests": tests(sys.argv[2:])
    elif cmd == "ba": ba()
    elif cmd == "outline": outline()
    elif cmd == "lineup": lineup()
    elif cmd == "walk": walk()
    elif cmd == "walkx": walkx(sys.argv[2:] or ("office_woman", "student", "poncho"))
    elif cmd == "check": check(tuple(sys.argv[2:]) or ("crew2", "driver2", "kong_plus", "rider", "office_woman", "salaryman", "poncho", "worker", "student", "teen"))
