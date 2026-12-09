"""walk_studio.py -> walk_studio.mp4: Kong walks 4 steps, stops, turns 180 with steps, walks back (24 fps, motion blur).

    python3 walk_studio.py check                      # bake + planted-foot drift (no render) -> out/gait_check.json
    python3 walk_studio.py render --worker 0 --of 4   # one of n render workers (1 thread each), resumable
    python3 walk_studio.py encode
    python3 walk_studio.py sheet                      # contact sheet of the clip
"""
import sys, os, math, json, time, argparse, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "walk_v5")
FPS = 24; RES = (720, 1280); SPP = 64; NOISE = 0.02
LENS = 86; PAN = 0.86                 # the figure fills about 60 % of the frame height (it was 47 % with the 72 mm lens)


def plan(M):
    st = M.Steps(center=(0.55, 1.15), heading=-24.0)
    st.wait(0.75); st.walk(4); st.wait(0.45); st.turn(180); st.wait(0.30); st.walk(4); st.wait(0.9)
    return st


def pose_fn(M, st):
    def fn(t):
        P = st.pose(t); g = st.gait(t)
        M.idle(P, t, 0.35 + 0.65 * (1 - g)); M.blink(P, t)
        return P
    return fn


def build(res=RES, spp=SPP, threads=1, blur=True, denoise=False):
    import bpy
    import t3_studio as S, toon3d as T3, t3_motion as M
    S.reset(); S.setup(res=res, spp=spp, blur=blur, threads=threads, denoise=denoise, noise=NOISE); S.studio(); T3.set_env(size=0.85)
    k = T3.Kong("kong"); k.give("cutter", "R")
    st = plan(M); n = int(math.ceil(st.t * FPS))
    k.bake(pose_fn(M, st), 1, n, fps=FPS)
    return S, T3, M, k, st, n


def cam_at(S, M, st, f):
    """fixed camera position, slow pan that follows two thirds of the travel (the pelvis track is already eased)."""
    t = (f - 1) / FPS; px, py = st.pel(t)
    c0 = (0.20, 0.35)
    tx = c0[0] + (px - c0[0]) * PAN - 0.13; ty = c0[1] + (py - c0[1]) * PAN
    return S.camera((1.05, -6.3, 1.30), (tx, ty, 0.90), LENS)


def cam_key(S, M, st, f):
    """the pan is keyed on f-1, f, f+1 so that Cycles' motion blur sees the camera move: a figure the camera follows stays
    crisp and only what moves in the frame (limbs, the backdrop's shadow) blurs. Setting the camera per frame without keys
    blurred the whole walking body as if the camera stood still."""
    for g in (f - 1, f + 1, f):
        cam = cam_at(S, M, st, g); cam.keyframe_insert("rotation_euler", frame=g); cam.keyframe_insert("location", frame=g)
    for fc in cam.animation_data.action.fcurves if hasattr(cam.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    return cam


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--worker", type=int, default=0); ap.add_argument("--of", type=int, default=1)
    ap.add_argument("--frames", default=""); ap.add_argument("--threads", type=int, default=1); ap.add_argument("--force", action="store_true"); ap.add_argument("--redo-before", type=float, default=0.0)
    a = ap.parse_args(); os.makedirs(OUT, exist_ok=True)
    if a.cmd == "check":
        S, T3, M, k, st, n = build()
        import t_gait
        r = t_gait.measure(k, st, 1, n, FPS); sd = t_gait.stance_drift(k, st, 1, n, FPS)
        res = dict(frames=n, seconds=st.t, frame_to_frame_mm=r, stances=len(sd), stance_heel_drift_mm=max(x["dh"] for x in sd), stance_toe_drift_mm=max(x["dt"] for x in sd),
                   flat_frames=sum(1 for f in range(1, n + 1) for s in "LR" if st.planted(s, (f - 1) / FPS) == "flat"))
        json.dump(res, open(os.path.join(HERE, "out", "gait_check.json"), "w"), indent=1); print(json.dumps(res))
    elif a.cmd == "render":
        import bpy
        S, T3, M, k, st, n = build(threads=a.threads)
        fr = [int(x) for x in a.frames.split(",")] if a.frames else [f for f in range(1, n + 1) if f % a.of == a.worker]
        for f in fr:
            fp = os.path.join(OUT, "f_%04d.png" % f)
            if os.path.exists(fp) and not a.force and os.path.getmtime(fp) >= a.redo_before: continue
            cam_key(S, M, st, f); bpy.context.scene.frame_set(f)
            tmp = os.path.join(OUT, "tmp_%d_%04d.png" % (a.worker, f))
            dt = S.render(tmp, [k], frame=f, border=True); os.replace(tmp, fp)
            with open(os.path.join(OUT, "times_%d.txt" % a.worker), "a") as fh: fh.write("%d %.2f\n" % (f, dt))
    elif a.cmd == "encode":
        dst = os.path.join(HERE, "walk_studio.mp4")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", "1", "-i", os.path.join(OUT, "f_%04d.png"),
                               "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst]); print(dst)
    elif a.cmd == "sheet":
        from PIL import Image, ImageDraw
        fs = sorted(x for x in os.listdir(OUT) if x.startswith("f_")); pick = fs[::6]
        cols = 10; rows = (len(pick) + cols - 1) // cols; w, h = RES[0] // 2, RES[1] // 2
        sh = Image.new("RGB", (cols * w, rows * h), (255, 255, 255))
        for i, x in enumerate(pick):
            im = Image.open(os.path.join(OUT, x)).convert("RGB").resize((w, h), Image.LANCZOS); sh.paste(im, ((i % cols) * w, (i // cols) * h))
            ImageDraw.Draw(sh).text(((i % cols) * w + 5, (i // cols) * h + 5), x[2:6], fill=(0, 0, 0))
        sh.save(os.path.join(HERE, "out", "walk_sheet.png")); print(sh.size)


if __name__ == "__main__":
    main()
