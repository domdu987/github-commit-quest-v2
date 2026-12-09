"""film_b/finishV2.py -- conform of the 10 s toon-3D test in LOOK H (v2): frames out/final_720x1280_H_v2 + audio/mix18.wav (already
-14 LUFS; checked and gain-corrected here if it is not) + captions -> ../toon3d_test_10s_v2_H.mp4, checks on the encoded file,
the 12-frame sheet ../toon3d_test_v2_sheet.png, ../v1_vs_v2.png (old violet clip frame beside the new one, one moment per shot)
and strips of EVERY frame of the encoded file per shot (out/_strips_v2/).

    python3 finishV2.py [--src out/final_720x1280_H_v2] [--ass captions18_v2.ass]"""
import os, sys, json, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PROJ = os.path.dirname(os.path.dirname(ROOT)); FONTS = os.path.join(PROJ, "fonts")
FPS, NF = 24, 240
CUTS = [0.0, 3.8, 7.2, 10.0]
NOTE = {10: "walks up lane 1", 30: "walks, camera arcs", 50: "slows beside the wreck", 70: "stops, the phone buzzes", 90: "hand to the strap pouch",
        110: "raises the phone", 130: "\"pho mi case duan luk\"", 150: "\"ro ik paep diao\"", 170: "end of the line", 190: "lowers the phone, turns", 210: "turned to the wreck", 230: "walks to the wreck"}


def shot_of(g):
    t = g / FPS
    return "A" if t < CUTS[1] - 1e-6 else ("B" if t < CUTS[2] - 1e-6 else "C")


def loud(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]; return float(tail.split("I:")[1].split("LUFS")[0]), float(tail.split("Peak:")[1].split("dBFS")[0])


def frames_of(mp4, W=720, H=1280):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.join(HERE, "out", "final_720x1280_H_v2"))
    ap.add_argument("--out", default=os.path.join(ROOT, "toon3d_test_10s_v2_H.mp4"))
    ap.add_argument("--sheet", default=os.path.join(ROOT, "toon3d_test_v2_sheet.png"))
    ap.add_argument("--cmp", default=os.path.join(ROOT, "v1_vs_v2.png"))
    ap.add_argument("--old", default=os.path.join(ROOT, "film", "out", "final_720x1280"))
    ap.add_argument("--ass", default=os.path.join(HERE, "captions18_v2.ass"))
    a = ap.parse_args()
    miss = [g for g in range(NF) if not os.path.exists(os.path.join(a.src, "f_%04d.png" % (g + 1)))]
    if miss: print("missing frames:", miss[:30], len(miss)); sys.exit(1)
    tmp = os.path.join(HERE, "out", "_finV2"); os.makedirs(tmp, exist_ok=True)
    wav = os.path.join(HERE, "audio", "mix18.wav"); I0, P0 = loud(wav); af = None
    if abs(I0 + 14.0) > 0.3:
        gain = -14.0 - I0; af = "volume=%.3fdB" % gain + (",alimiter=limit=%.4f:attack=2:release=40:level=false" % (10 ** (-1.2 / 20)) if P0 + gain > -1.0 else "")
        w2 = os.path.join(tmp, "mix_norm.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", af, w2], check=True); wav = w2
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-threads", "2", "-framerate", str(FPS), "-i", os.path.join(a.src, "f_%04d.png"),
           "-i", wav, "-vf", "ass=%s:fontsdir=%s" % (a.ass, FONTS), "-map", "0:v", "-map", "1:a", "-frames:v", str(NF), "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-tune", "animation",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-t", "%.3f" % (NF / FPS), "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)
    # ---- checks on the encoded file
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", a.out], capture_output=True, text=True).stdout)
    v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]; au = [s for s in pr["streams"] if s["codec_type"] == "audio"][0]
    F = frames_of(a.out)
    d = [float(np.abs(F[i].astype(np.int16) - F[i - 1].astype(np.int16)).mean()) for i in range(1, len(F))]
    mean = F.reshape(len(F), -1).mean(1)
    # flicker: frame-to-frame change of the mean level of the top band (sky) and of the whole frame, per shot, without the cuts
    sky = F[:, :260].reshape(len(F), -1).mean(1)
    jumps = {}
    for nm, (g0, g1) in dict(A=(0, 91), B=(92, 172), C=(173, 239)).items():
        dm = np.abs(np.diff(mean[g0:g1 + 1])); ds = np.abs(np.diff(sky[g0:g1 + 1])); dd = np.array(d[g0:g1])
        med = float(np.median(dd)); spikes = [(g0 + i + 1, round(float(x), 2)) for i, x in enumerate(dd) if x > 2.2 * med + 1.0]
        jumps[nm] = dict(mean_level_step_max=round(float(dm.max()), 2), at_g=int(g0 + dm.argmax() + 1), sky_step_max=round(float(ds.max()), 2), sky_at_g=int(g0 + ds.argmax() + 1),
                         frame_diff_median=round(med, 2), frame_diff_max=round(float(dd.max()), 2), frame_diff_max_at_g=int(g0 + dd.argmax() + 1), diff_spikes=spikes)
    I2, P2 = loud(a.out)
    info = dict(file=a.out, size_mb=round(os.path.getsize(a.out) / 1e6, 2), frames=int(v["nb_read_frames"]), fps=v["r_frame_rate"], size="%sx%s" % (v["width"], v["height"]),
                duration=float(pr["format"]["duration"]), audio=au["codec_name"], audio_duration=float(au.get("duration", 0)), mix_lufs_in=I0, audio_filter=af, lufs=I2, true_peak=P2,
                min_frame_diff=round(min(d), 3), min_frame_diff_at=int(np.argmin(d)) + 1, frames_diff_under_0p15=[i + 1 for i, x in enumerate(d) if x < 0.15],
                cut_diffs={str(c): round(d[c - 1], 2) for c in (92, 173)}, darkest_frame_mean=round(float(mean.min()), 1), darkest_frame=int(mean.argmin()),
                brightest_frame_mean=round(float(mean.max()), 1), per_shot=jumps, captions=os.path.basename(a.ass))
    json.dump(info, open(os.path.join(HERE, "out", "conformV2.json"), "w"), indent=1); print(json.dumps(info, indent=1))
    # ---- 12 evenly spaced frames of the encoded clip, labelled
    gs = [10 + 20 * i for i in range(12)]
    cw, ch, pad, lab = 660, 1173, 10, 84
    f1 = ImageFont.truetype(os.path.join(FONTS, "Kanit_900Black.ttf"), 34); f2 = ImageFont.truetype(os.path.join(FONTS, "WorkSans-Black.ttf"), 28)
    S = Image.new("RGB", (4 * cw + 5 * pad, 3 * (ch + lab) + 4 * pad), (16, 16, 22)); D = ImageDraw.Draw(S)
    for i, g in enumerate(gs):
        x = pad + (i % 4) * (cw + pad); y = pad + (i // 4) * (ch + lab + pad)
        S.paste(Image.fromarray(F[g]).resize((cw, ch), Image.LANCZOS), (x, y + lab))
        D.text((x + 6, y - 2), "%d  shot %s  %.2f s  (frame %d)" % (i + 1, shot_of(g), g / FPS, g), font=f1, fill=(255, 232, 160))
        D.text((x + 6, y + 44), NOTE.get(g, ""), font=f2, fill=(220, 224, 235))
    S.save(a.sheet); print("sheet", a.sheet, S.size)
    # ---- v1 (violet) beside v2 (look H): one moment per shot
    mom = [(60, "A  2.50 s  beside the wreck"), (134, "B  5.58 s  on the phone"), (220, "C  9.17 s  walks to the wreck")]
    cw, ch, pad, lab = 640, 1138, 12, 96
    S = Image.new("RGB", (2 * cw + 3 * pad, 3 * (ch + lab + pad) + pad), (16, 16, 22)); D = ImageDraw.Draw(S)
    for r, (g, txt) in enumerate(mom):
        y = pad + r * (ch + lab + pad)
        D.text((pad + 4, y - 2), "shot %s  (frame %d)" % (txt, g), font=f1, fill=(255, 232, 160))
        for c, (im, nm) in enumerate(((Image.open(os.path.join(a.old, "f_%04d.png" % (g + 1))).convert("RGB"), "v1  violet relight (rejected)"), (Image.fromarray(F[g]), "v2  look H (the hook's light)"))):
            x = pad + c * (cw + pad); S.paste(im.resize((cw, ch), Image.LANCZOS), (x, y + lab)); D.text((x + 4, y + 46), nm, font=f2, fill=(220, 224, 235))
    S.save(a.cmp); print("cmp", a.cmp, S.size)
    # ---- every frame of the encoded file, per shot, in strips of 24 (8 x 3) at 250 px
    sd = os.path.join(HERE, "out", "_strips_v2"); os.makedirs(sd, exist_ok=True)
    f3 = ImageFont.truetype(os.path.join(FONTS, "WorkSans-Black.ttf"), 16); tw, th, lb, cols, per = 250, 444, 20, 8, 24
    for nm, (g0, g1) in dict(A=(0, 91), B=(92, 172), C=(173, 239)).items():
        gl = list(range(g0, g1 + 1))
        for k in range(0, len(gl), per):
            part = gl[k:k + per]; rows = (len(part) + cols - 1) // cols
            S = Image.new("RGB", (cols * tw, rows * (th + lb)), (16, 16, 22)); D = ImageDraw.Draw(S)
            for i, g in enumerate(part):
                x, y = (i % cols) * tw, (i // cols) * (th + lb); S.paste(Image.fromarray(F[g]).resize((tw, th), Image.LANCZOS), (x, y + lb)); D.text((x + 4, y), "%s g%d" % (nm, g), font=f3, fill=(255, 255, 255))
            S.save(os.path.join(sd, "%s_%03d.png" % (nm, part[0])))
    print("strips", sd)


if __name__ == "__main__":
    main()
