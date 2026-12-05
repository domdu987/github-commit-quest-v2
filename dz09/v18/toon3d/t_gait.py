"""geometry-only check of the walk / stop / turn plan: reach errors, planted-foot drift from the solver and from Blender's own evaluation."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import t3_studio as S, toon3d as T3, t3_motion as M


def plan():
    st = M.Steps(center=(0.0, 0.0), heading=0.0)
    st.wait(0.8); st.walk(4); st.wait(0.5); st.turn(180); st.wait(0.35); st.walk(4); st.wait(0.9)
    return st


def measure(k, st, f0, f1, fps=24.0):
    """max displacement of the planted sole points (heel, toe) per stance, in mm, using Blender's evaluated bones."""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    res = {"flat": 0.0, "toe": 0.0, "heel": 0.0, "solver_vs_blender": 0.0, "reach": 0.0}
    last = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); dg.update(); ev = k.arm.evaluated_get(dg); t = (f - f0) / fps
        for s, sx in (("L", 1), ("R", -1)):
            pb = ev.pose.bones["foot." + s]; Mw = ev.matrix_world @ pb.matrix @ k.restM["foot." + s].inverted()
            heel = Mw @ Vector((sx * T3.HIP_X, T3.HEEL_Y, 0)); toe = Mw @ Vector((sx * T3.HIP_X, T3.TOE_Y, 0))
            d = (Mw.translation - (k.arm.matrix_world @ k.Dlog[f]["foot." + s]).translation).length
            res["solver_vs_blender"] = max(res["solver_vs_blender"], d * 1000)
            res["reach"] = max(res["reach"], k.reach_log[f][s] * 1000)
            ph = st.planted(s, t); pv = last.get(s)
            if pv and pv[0] != "air" and ph != "air":
                # compare against the previous frame: the points that should be fixed in both phases
                if ph == "flat" and pv[0] == "flat": m = max((heel - pv[1]).length, (toe - pv[2]).length); res["flat"] = max(res["flat"], m * 1000)
                if "toe" in (ph, pv[0]) and "heel" not in (ph, pv[0]): res["toe"] = max(res["toe"], (toe - pv[2]).length * 1000)
                if "heel" in (ph, pv[0]) and "toe" not in (ph, pv[0]): res["heel"] = max(res["heel"], (heel - pv[1]).length * 1000)
            last[s] = (ph, heel.copy(), toe.copy())
    return res


def stance_drift(k, st, f0, f1, fps=24.0):
    """total drift over each whole stance (first to last planted frame): the pivot that stays on the ground, in mm."""
    out = []
    for s, sx in (("L", 1), ("R", -1)):
        cur = None
        for f in range(f0, f1 + 1):
            t = (f - f0) / fps; ph = st.planted(s, t)
            D = k.Dlog[f]["foot." + s]
            heel = D @ Vector((sx * T3.HIP_X, T3.HEEL_Y, 0)); toe = D @ Vector((sx * T3.HIP_X, T3.TOE_Y, 0))
            if ph == "air":
                if cur: out.append(cur); cur = None
                continue
            if cur is None: cur = dict(foot=s, f0=f, heel0=heel.copy(), toe0=None, dh=0.0, dt=0.0)
            if ph in ("flat", "heel"): cur["dh"] = max(cur["dh"], (heel - cur["heel0"]).length * 1000)
            if ph in ("flat", "toe"):
                if cur["toe0"] is None: cur["toe0"] = toe.copy()
                cur["dt"] = max(cur["dt"], (toe - cur["toe0"]).length * 1000)
            cur["f1"] = f
        if cur: out.append(cur)
    return out


if __name__ == "__main__":
    S.reset(); S.setup(res=(270, 480), spp=6, blur=False); S.studio(); T3.set_env(size=0.85)
    k = T3.Kong("kong"); k.give("cutter", "R")
    st = plan(); n = int(math.ceil(st.t * 24)); print("duration", st.t, "frames", n)
    import time; t = time.time()
    k.bake(lambda tt: M.blink(M.idle(st.pose(tt), tt, 0.5), tt), 1, n); print("bake s", time.time() - t)
    r = measure(k, st, 1, n); print({a: round(b, 4) for a, b in r.items()})
    sd = stance_drift(k, st, 1, n)
    print("stances", len(sd), "max heel drift mm", max(x["dh"] for x in sd), "max toe drift mm", max(x["dt"] for x in sd))
    json.dump(dict(frame_to_frame=r, stances=[{a: (b if not hasattr(b, "x") else list(b)) for a, b in x.items()} for x in sd]), open("out/gait_check.json", "w"), indent=1)
    if len(sys.argv) > 1:
        from PIL import Image
        a, b, c = [int(x) for x in sys.argv[1].split(":")]; fr = list(range(a, b, c)); ims = []
        view = sys.argv[2] if len(sys.argv) > 2 else "side"
        for f in fr:
            p = k.Dlog[f]["hips"] @ Vector((0, 0, 0.86))
            if view == "side": S.camera((p.x + 4.2, p.y - 0.9, 1.0), (p.x, p.y, 0.92), 50)
            else: S.camera((p.x + 1.6, p.y - 4.0, 1.2), (p.x, p.y, 0.92), 50)
            S.render("out/_g.png", [k], frame=f); ims.append(Image.open("out/_g.png").copy())
        cols = 10; rows = (len(ims) + cols - 1) // cols
        sh = Image.new("RGB", (270 * cols, 480 * rows), (255, 255, 255))
        from PIL import ImageDraw
        for i, im in enumerate(ims):
            sh.paste(im, (270 * (i % cols), 480 * (i // cols))); ImageDraw.Draw(sh).text((270 * (i % cols) + 6, 480 * (i // cols) + 6), str(fr[i]), fill=(0, 0, 0))
        sh.save("out/_gait_strip_%s.png" % view)
