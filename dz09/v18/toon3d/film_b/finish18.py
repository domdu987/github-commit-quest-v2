"""Conform of the 10 s toon-3D test: frames + mix18.wav + captions18.ass -> ../toon3d_test_10s.mp4, then checks on
the encoded file (frame count, duration, identical neighbours, black frames, loudness) and the 12-frame sheet.

    python3 finish18.py [--src out/final_720x1280] [--out ../toon3d_test_10s.mp4]"""
import os, sys, json, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROJ = os.path.dirname(os.path.dirname(ROOT))
FONTS = os.path.join(PROJ, "fonts")
FPS, NF = 24, 240
CUTS = [0.0, 3.8, 7.2, 10.0]


def shot_of(g):
    t = g / FPS
    return "A" if t < CUTS[1] - 1e-6 else ("B" if t < CUTS[2] - 1e-6 else "C")


def frames_of(mp4, W=720, H=1280):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=os.path.join(HERE, "out", "final_720x1280"))
    ap.add_argument("--out", default=os.path.join(ROOT, "toon3d_test_10s.mp4"))
    ap.add_argument("--sheet", default=os.path.join(ROOT, "toon3d_test_sheet.png"))
    a = ap.parse_args()
    miss = [g for g in range(NF) if not os.path.exists(os.path.join(a.src, "f_%04d.png" % (g + 1)))]
    if miss:
        print("missing frames:", miss[:30], len(miss)); sys.exit(1)
    ass = os.path.join(HERE, "captions18.ass")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-threads", "2", "-framerate", str(FPS), "-i", os.path.join(a.src, "f_%04d.png"),
           "-i", os.path.join(HERE, "audio", "mix18.wav"), "-vf", "ass=%s:fontsdir=%s" % (ass, FONTS),
           "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-tune", "animation",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-t", "%.3f" % (NF / FPS), "-movflags", "+faststart", a.out]
    subprocess.run(cmd, check=True)

    # ---- checks on the encoded file
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", a.out],
                                   capture_output=True, text=True).stdout)
    v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
    au = [s for s in pr["streams"] if s["codec_type"] == "audio"][0]
    F = frames_of(a.out)
    d = [float(np.abs(F[i].astype(np.int16) - F[i - 1].astype(np.int16)).mean()) for i in range(1, len(F))]
    mean = F.reshape(len(F), -1).mean(1)
    mag = [(int(i), float(((f[..., 0] > 200) & (f[..., 1] < 60) & (f[..., 2] > 200)).mean())) for i, f in enumerate(F)]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.out, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    info = dict(file=a.out, size_mb=round(os.path.getsize(a.out) / 1e6, 2), frames=int(v["nb_read_frames"]), fps=v["r_frame_rate"],
                size="%sx%s" % (v["width"], v["height"]), duration=float(pr["format"]["duration"]), audio=au["codec_name"],
                audio_duration=float(au.get("duration", 0)),
                lufs=float(tail.split("I:")[1].split("LUFS")[0]), true_peak=float(tail.split("Peak:")[1].split("dBFS")[0]),
                min_frame_diff=round(min(d), 3), min_frame_diff_at=int(np.argmin(d)) + 1,
                frames_diff_under_0p15=[i + 1 for i, x in enumerate(d) if x < 0.15],
                cut_diffs={str(c): round(d[c - 1], 2) for c in (91, 173)}, darkest_frame_mean=round(float(mean.min()), 1),
                darkest_frame=int(mean.argmin()), brightest_frame_mean=round(float(mean.max()), 1),
                magenta_error_frames=[i for i, m in mag if m > 0.20])
    json.dump(info, open(os.path.join(HERE, "out", "conform18.json"), "w"), indent=1)
    print(json.dumps(info, indent=1))

    # ---- 12 evenly spaced frames of the encoded clip, labelled
    gs = [10 + 20 * i for i in range(12)]
    cw, ch, pad, lab = 540, 960, 10, 46
    font = ImageFont.truetype(os.path.join(FONTS, "Kanit_900Black.ttf"), 30)
    S = Image.new("RGB", (4 * cw + 5 * pad, 3 * (ch + lab) + 4 * pad), (16, 16, 22))
    D = ImageDraw.Draw(S)
    for i, g in enumerate(gs):
        x = pad + (i % 4) * (cw + pad); y = pad + (i // 4) * (ch + lab + pad)
        S.paste(Image.fromarray(F[g]).resize((cw, ch), Image.LANCZOS), (x, y + lab))
        D.text((x + 6, y + 2), "%d  shot %s  %.2f s  (frame %d)" % (i + 1, shot_of(g), g / FPS, g), font=font, fill=(255, 232, 160))
    S.save(a.sheet)
    print("sheet", a.sheet, S.size)


if __name__ == "__main__":
    main()
