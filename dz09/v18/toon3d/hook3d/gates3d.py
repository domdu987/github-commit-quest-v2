"""hook3d/gates3d.py -- the quality gates of the animated hook, per shot, on the BAKED poses (solver bone transforms incl. the
springs; no render):   python3 gates3d.py [--shots S01,S16] [--step 2]   -> gates/gates_<shot>.json, gates/GATES.md (table)

  drift     planted-foot drift: a sole point (heel, ball) that is on the floor (< 4 mm) in consecutive frames, largest distance
            from where that contact began, model mm (figure 1.80 m). Seated driver skipped.
  floor     deepest sole point under the road, model mm
  props     worst contact miss of the solved contacts (anim3d.MISS), model mm: left hand on the cutter, gloves on the hero
            cutter, hands on the door edge; phone-to-head distance spread for the calls
  set       bone segments (arms, legs, spine, the cutter's axis) that pass through a set mesh near the action (hero car, its
            door, bike, barriers ...), every `step` frames: number of (frame, limb) hits and which
  cast      deepest overlap between two figures' capsules (limb 45 mm, torso 110 mm, head ball), model mm
  face      for the figures whose face the puppet shot shows: share of the checked frames with the face in frame, turned < 80 deg
            from the lens and no set mesh / limb between the lens and the face; the largest turn from the lens
  pops      largest frame-to-frame change of a joint's displacement (second difference, model mm) and single-frame spikes
            (> 40 mm and > 2.5 x both neighbours)
  frozen    longest time a figure does not move at all (< 0.15 mm on head, chest, hands, hips; same face), seconds
"""
import sys, os, json, math, time, argparse, traceback
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument("--shots", default=""); ap.add_argument("--step", type=int, default=2); ap.add_argument("--no-extras", action="store_true")
a_ = ap.parse_args()
import bpy
from mathutils import Vector, Matrix
from mathutils.geometry import intersect_line_line
import stageH, shots3d as SH, anim3d as AN
import toon3d as T3
from bpy_extras.object_utils import world_to_camera_view as w2c

OUT = os.path.join(HERE, "gates"); os.makedirs(OUT, exist_ok=True)
F = stageH.HookStage("preview", 360, 640, threads=1, extras=not a_.no_extras)
FACE = dict(S01=["kong"], S06=["kong", "crew"], S07=["kong"], S10=["kong"], S12=["kong"], S13=["kong"], S14=["kong"], S15=["kong"], S17=["crew"], S18=["driver"],
            S19=["crew"], S20=["driver"], S21=["driver", "crew"], S22=["kong"], S23=["crew", "driver"])
FACE_FROM = dict(S01=SH.S01.T_HEY + 0.4, S20=SH.LIFT_T + 1.0, S21=SH.S21.T_L + 0.3, S22=46.25)      # the puppet shows the face from here on (film s)
SKIP = ("steam", "smoke", "haze", "fog", "rain", "decal", "glow", "flood_beam", "fire", "puddle", "splash", "pool", "fg_", "FG_", "cone_", "glint", "wet", "spark", "light", "beam")
JOINTS = ("head", "chest", "hips", "hand.L", "hand.R", "foot.L", "foot.R")
LIMBS = [("arm.L", ["upper_arm.L", "forearm.L", "hand.L", "prop.L"]), ("arm.R", ["upper_arm.R", "forearm.R", "hand.R", "prop.R"]),
         ("leg.L", ["thigh.L", "shin.L", "foot.L"]), ("leg.R", ["thigh.R", "shin.R", "foot.R"]), ("spine", ["hips", "chest", "neck"])]


def near_set(F):
    hero = F.A["hero_car"]; out = []; c1 = F.DM0(); c2 = Vector((F.PM.x, F.PM.y, 0))
    for o in F.set_objs:
        try:
            if o.type != "MESH" or o.hide_render or o.name.startswith(SKIP) or max(o.dimensions) > 14.0 or len(o.data.polygons) == 0: continue
        except ReferenceError: continue
        p = o.matrix_world.translation; d = min((Vector((p.x, p.y, 0)) - c1).length, (Vector((p.x, p.y, 0)) - c2).length)
        if o.name.startswith(hero) or d < 4.5 + 0.5 * max(o.dimensions): out.append(o)
    return out


def seg_hit(obs, dg, p, q):
    """first set object whose surface the segment p -> q crosses (above the road), or None"""
    for o in obs:
        Mi = o.matrix_world.inverted(); a = Mi @ p; b = Mi @ q; d = b - a; L = d.length
        if L < 1e-6: continue
        try: hit, loc, n, i = o.evaluated_get(dg).ray_cast(a, d / L, distance=L)
        except Exception: continue
        if hit and (o.matrix_world @ loc).z > 0.06: return o.name
    return None


def seg_dist(p1, q1, p2, q2):
    """distance between two segments"""
    d1 = q1 - p1; d2 = q2 - p2; r = p1 - p2; a = d1.dot(d1); e = d2.dot(d2); f = d2.dot(r)
    if a < 1e-9 and e < 1e-9: return r.length
    if a < 1e-9: s = 0.0; t = max(0.0, min(1.0, f / e))
    else:
        c = d1.dot(r)
        if e < 1e-9: t = 0.0; s = max(0.0, min(1.0, -c / a))
        else:
            b = d1.dot(d2); den = a * e - b * b; s = max(0.0, min(1.0, (b * f - c * e) / den)) if den > 1e-9 else 0.0
            t = (b * s + f) / e
            if t < 0: t = 0.0; s = max(0.0, min(1.0, -c / a))
            elif t > 1: t = 1.0; s = max(0.0, min(1.0, (b - c) / a))
    return ((p1 + d1 * s) - (p2 + d2 * t)).length


def run(shot):
    AN.MISS.clear(); F.begin(shot); g0, g1 = shot.RANGE; F.bake(shot, g0, g1 - 1); obs = near_set(F); b_ = F.DM0(); print("set meshes near the action:", len(obs), "self-test (a line through the car must hit):", seg_hit(obs, bpy.context.evaluated_depsgraph_get(), F.P(b_, -1.2, 3.0, 1.0), F.P(b_, -1.2, -3.0, 1.0)), flush=True); dg = bpy.context.evaluated_depsgraph_get()
    acts = {n: F.actors[n] for n in F.on}; R = dict(shot=shot.ID, frames=g1 - g0, actors=list(acts))
    W = lambda a, f, b, p=None: a.arm.matrix_world @ (a.Dlog[f][b] @ (Vector(p) if p is not None else a.rest[b]))
    mm = lambda a, x: x / a.scale * 1000.0
    drift = (0.0, ""); floor = (0.0, ""); pops = (0.0, ""); spikes = []; frozen = (0.0, ""); sethits = {}; castd = (0.0, ""); facev = {}; phone = []
    for nm, a in acts.items():
        # ---- feet
        for s, sx in (("L", 1), ("R", -1)):
            rx = a.rest["foot." + s].x; start = None
            for g in range(g0, g1):
                f = g + 1; e = shot.cast(F, float(g)).get(nm)
                if e is None or (nm == "driver" and len(e["loc"]) > 2 and e["loc"][2] > 0.15) or (e.get("raw") and e["P"]["root"][2] > 0.1): start = None; continue
                heel = W(a, f, "foot." + s, (rx, T3.HEEL_Y, 0)); ball = W(a, f, "foot." + s, (rx, T3.TOE_Y, 0)); tip = W(a, f, "toe." + s, (rx, T3.TOE_Y - T3.TOE_LEN, 0))
                lo = min(heel.z, ball.z, tip.z)
                if mm(a, -lo) > floor[0]: floor = (round(mm(a, -lo), 2), "%s %s g%d" % (nm, s, g))
                if mm(a, heel.z) < 4.0 and mm(a, ball.z) < 4.0:
                    if start is None: start = (heel.copy(), ball.copy())
                    d = mm(a, max((heel - start[0]).length, (ball - start[1]).length))
                    if d > drift[0]: drift = (round(d, 2), "%s %s g%d" % (nm, s, g))
                else: start = None
        # ---- pops and frozen
        still = 0; best = 0
        for g in range(g0 + 1, g1):
            f = g + 1; mv = 0.0
            for b in JOINTS:
                p0, p1 = W(a, f - 1, b), W(a, f, b); mv = max(mv, mm(a, (p1 - p0).length))
                if g + 1 < g1:
                    acc = mm(a, (W(a, f + 1, b) - 2 * p1 + p0).length)
                    if acc > pops[0]: pops = (round(acc, 1), "%s %s g%d" % (nm, b, g))
                    if acc > 40.0 and g - 1 > g0 and g + 2 < g1:
                        an = max(mm(a, (W(a, f, b) - 2 * W(a, f - 1, b) + W(a, f - 2, b)).length), mm(a, (W(a, f + 2, b) - 2 * W(a, f + 1, b) + p1).length))
                        if acc > 2.5 * an: spikes.append("%s %s g%d %.0f mm" % (nm, b, g, acc))
            same = a.faces.get(f) == a.faces.get(f - 1)
            if mv < 0.15 and same: still += 1; best = max(best, still)
            else: still = 0
        if best / 24.0 > frozen[0]: frozen = (round(best / 24.0, 2), nm)
    # ---- every `step` frames: set, cast, face
    faces = FACE.get(shot.ID, []); fv = {n: [0, 0, 0.0] for n in faces}
    for g in range(g0, g1, a_.step):
        f = g + 1; t = g / 24.0; u = (g - g0) / float(max(g1 - g0 - 1, 1)); shot.props(F, g, t, u); F.cam_at(shot, g); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        cast = shot.cast(F, float(g)); caps = {}
        for nm, a in acts.items():
            e = cast.get(nm); seated = e is not None and nm == "driver" and len(e["loc"]) > 2 and e["loc"][2] > 0.15
            segs = []
            for ln, bones in LIMBS:
                pts = [W(a, f, b, (T3.SH_X * (1 if b.endswith("L") else -1), 0, T3.HAND_Z) if b.startswith("prop") else None) for b in bones]
                for i in range(len(pts) - 1): segs.append((ln, pts[i], pts[i + 1], 0.045 if ln != "spine" else 0.11))
            if nm == "kong" and not F.kong.props["cutter"]["R"].hide_render if hasattr(F.kong, "props") and isinstance(F.kong.props.get("cutter"), dict) else False:
                pass
            caps[nm] = (segs, W(a, f, "head", T3.HEAD_C), getattr(a, "R", T3.HEAD_R) * a.scale, a)
            if not seated:
                for ln, p, q, r in segs:
                    h = seg_hit(obs, dg, p, q)
                    if h: sethits.setdefault("%s %s x %s" % (nm, ln, h), []).append(g)
        names = list(caps)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                A_, B_ = caps[names[i]], caps[names[j]]
                if (A_[1] - B_[1]).length > 3.5: continue
                dep = 0.0
                for ln, p, q, r in A_[0]:
                    for ln2, p2, q2, r2 in B_[0]:
                        dep = max(dep, (r * A_[3].scale + r2 * B_[3].scale) - seg_dist(p, q, p2, q2))
                    dep = max(dep, r * A_[3].scale + B_[2] - seg_dist(p, q, B_[1], B_[1]))
                for ln2, p2, q2, r2 in B_[0]: dep = max(dep, r2 * B_[3].scale + A_[2] - seg_dist(p2, q2, A_[1], A_[1]))
                dep = mm(A_[3], dep)
                if dep > castd[0]: castd = (round(dep, 1), "%s x %s g%d" % (names[i], names[j], g))
        cp = F.cam.matrix_world.translation
        for nm in faces:
            if nm not in caps or t < FACE_FROM.get(shot.ID, 0.0): continue
            a = acts[nm]; hc = caps[nm][1]; Rr = caps[nm][2]; fwd = (a.Dlog[f]["head"].to_3x3() @ Vector((0, -1, 0))).normalized(); tc = (cp - hc).normalized()
            yaw = math.degrees(math.acos(max(-1.0, min(1.0, fwd.dot(tc))))); v = w2c(F.sc, F.cam, hc); ok = yaw < 80.0 and 0.0 < v.x < 1.0 and 0.0 < v.y < 1.0 and v.z > 0
            fp = hc + tc * Rr * 0.98                                   # the point of the head ball nearest the lens: where the decal is turned to
            if ok and seg_hit(obs, dg, cp + (fp - cp) * 0.02, fp): ok = False
            if ok:
                for n2, (segs, h2, r2, a2) in caps.items():
                    for ln, p, q, r in segs:
                        if n2 == nm and ln == "spine": continue
                        if seg_dist(p, q, cp, fp) < r * a2.scale * 0.8 and (p - cp).length < (fp - cp).length: ok = False
            fv[nm][0] += 1; fv[nm][1] += 1 if ok else 0; fv[nm][2] = max(fv[nm][2], yaw)
        if "kong" in caps and shot.ID in ("S12", "S13", "S14", "S15"):
            a = acts["kong"]; phone.append(mm(a, (W(a, f, "prop.R", (-T3.SH_X, 0, T3.HAND_Z)) - caps["kong"][1]).length))
    R["drift_mm"], R["drift_at"] = drift; R["floor_mm"], R["floor_at"] = floor; R["pop_mm"], R["pop_at"] = pops; R["spikes"] = spikes[:12]; R["n_spikes"] = len(spikes)
    R["frozen_s"], R["frozen_who"] = frozen; R["cast_mm"], R["cast_at"] = castd
    R["set_hits"] = {k: [len(v), v[0], v[-1]] for k, v in sethits.items()}; R["n_set"] = sum(len(v) for v in sethits.values())
    R["face"] = {n: dict(visible=round(v[1] / v[0], 2) if v[0] else None, checked=v[0], max_turn=round(v[2], 1)) for n, v in fv.items()}
    R["props_mm"] = {"%s %s" % (k[1], k[2]): round(v / F.actors[k[1]].scale * 1000.0, 1) for k, v in AN.MISS.items()}
    if phone: R["props_mm"]["phone-to-head spread"] = round(max(phone) - min(phone), 1)
    R["steps"] = {"%s" % k[1]: v.steps() for k, v in AN._STEP.items() if k[0] == shot.ID}
    return R


rows = []
for s in SH.SHOTS:
    if a_.shots and s.ID not in a_.shots.split(","): continue
    t0 = time.time()
    try: R = run(s)
    except Exception:
        traceback.print_exc(); print("GATE ERROR", s.ID, flush=True); continue
    json.dump(R, open(os.path.join(OUT, "gates_%s.json" % s.ID), "w"), indent=1, ensure_ascii=False)
    print("GATE %s  drift %.2f mm (%s)  floor %.2f mm  props %s  set %d %s  cast %.0f mm (%s)  face %s  pop %.0f mm (%s) spikes %d  frozen %.2f s (%s)  steps %s  [%.0f s]" % (
        s.ID, R["drift_mm"], R["drift_at"], R["floor_mm"], R["props_mm"], R["n_set"], R["set_hits"], R["cast_mm"], R["cast_at"], R["face"], R["pop_mm"], R["pop_at"], R["n_spikes"], R["frozen_s"], R["frozen_who"], R["steps"], time.time() - t0), flush=True)
    if R["spikes"]: print("   spikes:", R["spikes"], flush=True)
