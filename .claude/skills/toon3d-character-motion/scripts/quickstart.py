"""quickstart.py -- the smallest complete take with the toon-3D actor, start to finish:
Kong walks three steps, stops, looks back over his shoulder, then takes a phone call and talks.

    python3 quickstart.py                                            # preview: 360x640, 16 spp, every 6th frame -> out/quick/sheet.png
    python3 quickstart.py --size 720x1280 --spp 64 --step 1 --mp4    # every frame + out/quick/quick.mp4 (needs ffmpeg)

The pattern is the one every shot uses: build -> step plan -> layers -> bake -> per frame (keyed camera, render).
"""
import sys, os, math, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser()
ap.add_argument("--size", default="360x640"); ap.add_argument("--spp", type=int, default=16)
ap.add_argument("--step", type=int, default=6); ap.add_argument("--threads", type=int, default=1)
ap.add_argument("--no-blur", action="store_true"); ap.add_argument("--mp4", action="store_true")
a = ap.parse_args()
import bpy
import t3_studio as S, toon3d as T3, t3_motion as M

FPS = 24
W, H = [int(v) for v in a.size.split("x")]
OUT = os.path.join(HERE, "out", "quick"); os.makedirs(OUT, exist_ok=True)
S.reset(); S.setup(res=(W, H), spp=a.spp, blur=not a.no_blur, threads=a.threads, denoise=False, noise=0.02); S.studio(); T3.set_env(size=0.85)

# 1. the actor: 1.80 m, soles on z = 0, facing -Y, his left = +X
k = T3.Kong("kong")
k.give("phone", "L")                                   # "cutter" | "phone", hand "L" | "R"; give(prop, hand, on=False) hides it

# 2. the step plan: feet, pelvis, arm swing and head come out of it; st.t is the time the plan has reached
st = M.Steps(center=(0.6, 1.2), heading=-20.0, cutter=False)
st.wait(0.6); st.walk(3); st.wait(0.5)
T_LOOK = st.t; st.wait(2.0)                            # beat 1: a sound behind him
T_CALL = st.t; st.wait(3.4)                            # beat 2: the call
DUR = st.t


# 3. layers on top of the plan, in this order: idle under everything, then the acting, blinks last
def pose_fn(t):
    P = st.pose(t)
    M.idle(P, t, 0.35 + 0.65 * (1.0 - st.gait(t)))    # breathing and weight shifts, damped while he walks
    M.look_over_shoulder(P, t, t0=T_LOOK, turn=0.5, hold=0.7, back=0.6, side="L", angle=100.0)
    M.phone_to_ear(P, t, t0=T_CALL, up=0.75, hold=1.8, down=0.7, side="L")
    if T_CALL + 0.9 < t < T_CALL + 2.4:               # talking: a new mouth level every 2 frames
        M.talk(P, (2, 4, 1, 3, 0, 2, 3, 1, 4, 2)[int((t - T_CALL - 0.9) * 12) % 10])
    M.blink(P, t)
    return P


N = int(math.ceil(DUR * FPS))
k.bake(pose_fn, 1, N, fps=FPS)                         # keys every half frame + hair / backpack springs (warmed up 12 frames early)


# 4. the camera follows 85 % of the pelvis travel and is KEYED at f-1, f, f+1 so motion blur sees it move with him
def cam_at(f):
    px, py = st.pel((f - 1) / FPS)
    return S.camera((1.3, -6.2, 1.30), (0.25 + (px - 0.25) * 0.85, 0.35 + (py - 0.35) * 0.85, 0.92), 80)


def cam_key(f):
    for g in (f - 1, f + 1, f):
        cam = cam_at(g); cam.keyframe_insert("location", frame=g); cam.keyframe_insert("rotation_euler", frame=g)


frames = list(range(1, N + 1, max(1, a.step)))
for f in frames:
    cam_key(f)
    S.render(os.path.join(OUT, "f_%04d.png" % f), [k], frame=f, border=True)
    print("frame", f, "of", N, flush=True)

from PIL import Image
tw, th = W // 2, H // 2; cols = min(8, len(frames)); rows = (len(frames) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
for i, f in enumerate(frames):
    sheet.paste(Image.open(os.path.join(OUT, "f_%04d.png" % f)).convert("RGB").resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
sheet.save(os.path.join(OUT, "sheet.png")); print(os.path.join(OUT, "sheet.png"))
if a.mp4 and a.step == 1:
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(OUT, "f_%04d.png"),
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", os.path.join(OUT, "quick.mp4")])
    print(os.path.join(OUT, "quick.mp4"))
