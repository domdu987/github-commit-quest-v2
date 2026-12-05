"""walk_turn.py -- LOOK TEST v2: Kong walks in at 3/4, passes side-on, walks away at 3/4 back, stops and turns round
over his back to face the camera.  A flat 2D proof on a night card (no set, no Blender): every drawing of the turn
with the new shading, hard swaps exactly as the stage would make them.
    python3 walk_turn.py -> walk_turn_v2.mp4, walk_turn_v2_strip.png"""
import os, sys, subprocess, shutil
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); CAST = os.path.abspath(os.path.join(HERE, "..")); PROJ = os.path.abspath(os.path.join(CAST, "..", ".."))
sys.path.insert(0, CAST)
import rast9, draw9 as D9, views9, shade9, gait8
views9.install()
FPS, W, H = 24, 720, 1280
SPEC = "kong_ep1_04"
PPD = 150
NIGHT = (24, 32, 58); TINT = (0.62, 0.70, 0.92)
KEY = dict(key_az=135, rim_az=15, rim_col=shade9.COOL_RIM)
G = gait8.Gait(SPEC, "walk")
T_STOP = 2.53
SEG = ((0.0, "q", 1), (0.95, "side", 1), (1.75, "qb", 1))                       # walking
TURN = ((T_STOP + 0.20, "back", 1), (T_STOP + 0.45, "qb", -1), (T_STOP + 0.65, "side", -1), (T_STOP + 0.85, "q", -1), (T_STOP + 1.05, "front", 1))
FONT = ImageFont.truetype(os.path.join(PROJ, "fonts", "Kanit_900Black.ttf"), 30)


def scale_at(t):
    if t < 0.95: return 0.90 + 0.10 * t / 0.95
    if t < 1.75: return 1.0
    return 1.0 - 0.10 * min(1.0, (t - 1.75) / (T_STOP - 1.75))


def state(t):
    if t < T_STOP:
        v, s = [(a, b) for t0, a, b in SEG if t >= t0][-1]
        p = G.pose(t, s, "q" if v == "qb" else v, base=dict(expr="determined"))
        p["view"] = v; p.pop("_planted", None)
        return v, s, p
    v, s = "qb", 1
    for t0, a, b in TURN:
        if t >= t0: v, s = a, b
    return v, s, dict(view=v, s=s, expr="alarmed" if v in ("q", "front") and t > T_STOP + 0.85 else "determined", legs="stand")


def main():
    out = os.path.join(HERE, "tmp", "walk"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    n = int(round((T_STOP + 1.55) * FPS))
    x = 70.0; strip = []
    for i in range(n):
        t = i / FPS
        v, s, pose = state(t)
        sc = scale_at(t)
        if t < T_STOP: x += sc * G.v * PPD / FPS
        im, cv, fig = shade9.compose(SPEC, pose, ppd=PPD, light=KEY, bg=NIGHT, tint=TINT, rim_gain=1.6)
        if sc != 1.0:
            im = cv2.resize(im, (int(round(im.shape[1] * sc)), int(round(im.shape[0] * sc))), interpolation=cv2.INTER_AREA)
        fr = np.empty((H, W, 3), np.uint8); fr[:] = NIGHT
        ox = int(round(x + cv[0] * PPD * sc)); oy = int(round(1130 + cv[1] * PPD * sc))          # soles on y = 1130
        x0, y0 = max(0, ox), max(0, oy); x1, y1 = min(W, ox + im.shape[1]), min(H, oy + im.shape[0])
        fr[y0:y1, x0:x1] = im[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
        pil = Image.fromarray(fr); d = ImageDraw.Draw(pil)
        d.text((24, 24), "look test v2  (2D proof, no set)", font=FONT, fill=(255, 255, 255))
        d.text((24, 64), "%s  %s" % (views9.NAMES[v], "" if v in ("front", "back") else ("faces right" if s > 0 else "faces left")), font=FONT, fill=(255, 196, 60))
        pil.save(os.path.join(out, "f_%04d.png" % i))
        if i % 9 == 4: strip.append(np.asarray(pil)[330:1180:2, ::2])
    mp4 = os.path.join(HERE, "walk_turn_v2.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(out, "f_%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", mp4], check=True)
    rows = [np.concatenate(strip[k:k + 6], 1) for k in range(0, len(strip) - len(strip) % 6, 6)]
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(HERE, "walk_turn_v2_strip.png"))
    print("frames", n, "->", mp4)


if __name__ == "__main__":
    main()
