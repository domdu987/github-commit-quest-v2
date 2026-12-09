"""motions.py -> motions_studio.mp4: idle with breathing and weight shifts, look over the shoulder, raise the phone to the ear
and talk (lip-sync mouths), lower it. Same studio and settings as walk_studio.py.

    python3 motions.py render --worker 0 --of 4 ; python3 motions.py encode ; python3 motions.py strip
"""
import sys, os, math, argparse, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "motions_v7")
FPS = 24; RES = (540, 960); DUR = 6.25
T_LOOK = 0.9; T_PHONE = 3.0


def pose_fn(M, st):
    def fn(t):
        P = st.pose(t); M.idle(P, t, 1.0)
        fc = dict(P["face"])
        fc["expr"] = "neutral" if t < T_LOOK - 0.05 else ("alarmed" if t < T_LOOK + 1.55 else ("tired" if t < T_PHONE + 0.5 else "guilty"))
        P["face"] = fc
        M.look_over_shoulder(P, t, t0=T_LOOK, turn=0.5, hold=0.8, back=0.55, side="L", angle=100.0)
        M.phone_to_ear(P, t, t0=T_PHONE, up=0.75, hold=1.5, down=0.7, side="L")
        M.blink(P, t)
        if T_PHONE + 0.95 < t < T_PHONE + 2.2:                      # he talks: mouth levels on twos
            i = int((t - T_PHONE - 0.95) * 12); M.talk(P, (2, 4, 1, 3, 0, 2, 3, 1, 4, 2, 0, 1, 3, 2, 0)[i % 15])
        return P
    return fn


def build(threads=1):
    import bpy
    import t3_studio as S, toon3d as T3, t3_motion as M
    import walk_studio as WS
    S.reset(); S.setup(res=RES, spp=WS.SPP, blur=True, threads=threads, denoise=False, noise=WS.NOISE); S.studio(); T3.set_env(size=0.85)
    k = T3.Kong("kong"); k.give("phone", "L")
    st = M.Steps(center=(0.0, 0.0), heading=-80.0, cutter=False); st.wait(DUR)      # his left side to the camera
    n = int(DUR * FPS); k.bake(pose_fn(M, st), 1, n, fps=FPS)
    S.camera((1.5, -5.6, 1.30), (0.0, 0.0, 0.93), 92)          # the figure fills about 60 % of the frame height (was 48 %)
    return S, T3, M, k, st, n


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("--worker", type=int, default=0); ap.add_argument("--of", type=int, default=1)
    ap.add_argument("--frames", default=""); ap.add_argument("--threads", type=int, default=1)
    a = ap.parse_args(); os.makedirs(OUT, exist_ok=True)
    if a.cmd == "render":
        import bpy
        S, T3, M, k, st, n = build(a.threads)
        fr = [int(x) for x in a.frames.split(",")] if a.frames else [f for f in range(1, n + 1) if f % a.of == a.worker]
        for f in fr:
            fp = os.path.join(OUT, "f_%04d.png" % f)
            if os.path.exists(fp): continue
            tmp = os.path.join(OUT, "tmp_%d_%04d.png" % (a.worker, f))
            dt = S.render(tmp, [k], frame=f, border=True); os.replace(tmp, fp)
            with open(os.path.join(OUT, "times_%d.txt" % a.worker), "a") as fh: fh.write("%d %.2f\n" % (f, dt))
    elif a.cmd == "encode":
        dst = os.path.join(HERE, "motions_studio.mp4")
        subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-start_number", "1", "-i", os.path.join(OUT, "f_%04d.png"),
                               "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst]); print(dst)
    elif a.cmd == "strip":
        from PIL import Image, ImageDraw
        fs = sorted(x for x in os.listdir(OUT) if x.startswith("f_")); pick = fs[::7]
        cols = 8; rows = (len(pick) + cols - 1) // cols; w, h = RES[0] // 2, RES[1] // 2
        sh = Image.new("RGB", (cols * w, rows * h), (255, 255, 255))
        for i, x in enumerate(pick):
            im = Image.open(os.path.join(OUT, x)).convert("RGB").resize((w, h), Image.LANCZOS); sh.paste(im, ((i % cols) * w, (i // cols) * h))
            ImageDraw.Draw(sh).text(((i % cols) * w + 5, (i // cols) * h + 5), x[2:6], fill=(0, 0, 0))
        sh.save(os.path.join(HERE, "out", "motions_strip.png")); print(sh.size)


if __name__ == "__main__":
    main()
