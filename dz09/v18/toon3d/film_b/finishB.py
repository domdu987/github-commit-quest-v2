"""film_b/finishB.py -- conform of shot B alone (look H): frames g = G0..172 + the matching piece of audio/mix18.wav (normalised to
-14 LUFS for the piece) + the two captions shifted to the clip -> ../toon3d_shotB_fix_H.mp4 (720x1280, 24 fps), checks on the
encoded file, and a strip of every 6th frame -> ../toon3d_shotB_fix_H_strip.png.

    python3 finishB.py [--src out/final_720x1280_H] [--g0 92]
The cut A|B of the take is between g91 and g92 (CUTS[1] = 3.8 s = frame 91.2; perf.shot_of(91/24) is "A"), so the clip starts at g92."""
import os, sys, json, subprocess, argparse, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PROJ = os.path.dirname(os.path.dirname(ROOT)); FONTS = os.path.join(PROJ, "fonts")
FPS = 24
ap = argparse.ArgumentParser(); ap.add_argument("--src", default=os.path.join(HERE, "out", "final_720x1280_H")); ap.add_argument("--g0", type=int, default=92); ap.add_argument("--g1", type=int, default=172)
ap.add_argument("--out", default=os.path.join(ROOT, "toon3d_shotB_fix_H.mp4")); a = ap.parse_args()
N = a.g1 - a.g0 + 1; T0 = a.g0 / FPS; DUR = N / FPS
miss = [g for g in range(a.g0, a.g1 + 1) if not os.path.exists(os.path.join(a.src, "f_%04d.png" % (g + 1)))]
if miss: print("missing frames:", miss); sys.exit(1)
tmp = os.path.join(HERE, "out", "_finB"); os.makedirs(tmp, exist_ok=True)
# ---- captions shifted to the clip
def sh(m):
    def tt(s):
        h, mi, se = s.split(":"); x = max(0.0, int(h) * 3600 + int(mi) * 60 + float(se) - T0); x = min(x, DUR)
        return "%d:%02d:%05.2f" % (int(x // 3600), int(x % 3600 // 60), x % 60)
    return "Dialogue: %s,%s,%s," % (m.group(1), tt(m.group(2)), tt(m.group(3)))
ass = re.sub(r"Dialogue: (\d+),([\d:.]+),([\d:.]+),", sh, open(os.path.join(HERE, "captions18.ass"), encoding="utf-8").read())
assB = os.path.join(tmp, "captionsB.ass"); open(assB, "w", encoding="utf-8").write(ass)
# ---- the audio piece, normalised to -14 LUFS (gain only; a limiter only if the true peak would pass -1 dBTP)
wav = os.path.join(tmp, "pieceB.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "%.6f" % T0, "-t", "%.6f" % DUR, "-i", os.path.join(HERE, "audio", "mix18.wav"), "-af", "afade=t=in:d=0.008,afade=t=out:st=%.4f:d=0.03" % (DUR - 0.03), "-ar", "48000", wav], check=True)
def loud(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]; return float(tail.split("I:")[1].split("LUFS")[0]), float(tail.split("Peak:")[1].split("dBFS")[0])
I0, P0 = loud(wav); gain = -14.0 - I0
af = "volume=%.3fdB" % gain + (",alimiter=limit=%.4f:attack=2:release=40:level=false" % (10 ** (-1.2 / 20)) if P0 + gain > -1.0 else "")
wavn = os.path.join(tmp, "pieceB_norm.wav"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", af, wavn], check=True)
I1, P1 = loud(wavn)
if abs(I1 + 14.0) > 0.3:                                    # the limiter took some level: one corrective pass
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-af", af.replace("volume=%.3fdB" % gain, "volume=%.3fdB" % (gain + (-14.0 - I1))), wavn], check=True); I1, P1 = loud(wavn)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-threads", "2", "-framerate", str(FPS), "-start_number", str(a.g0 + 1), "-i", os.path.join(a.src, "f_%04d.png"),
       "-i", wavn, "-vf", "ass=%s:fontsdir=%s" % (assB, FONTS), "-map", "0:v", "-map", "1:a", "-frames:v", str(N), "-c:v", "libx264", "-preset", "slow", "-crf", "15",
       "-tune", "animation", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-t", "%.4f" % DUR, "-movflags", "+faststart", a.out]
subprocess.run(cmd, check=True)
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", a.out], capture_output=True, text=True).stdout)
v = [s for s in pr["streams"] if s["codec_type"] == "video"][0]; au = [s for s in pr["streams"] if s["codec_type"] == "audio"][0]
raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-i", a.out, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 1280, 720, 3)
d = [float(np.abs(F[i].astype(np.int16) - F[i - 1].astype(np.int16)).mean()) for i in range(1, len(F))]
I2, P2 = loud(a.out)
info = dict(file=a.out, frames_g=(a.g0, a.g1), size_mb=round(os.path.getsize(a.out) / 1e6, 2), frames=int(v["nb_read_frames"]), fps=v["r_frame_rate"], size="%sx%s" % (v["width"], v["height"]),
            duration=float(pr["format"]["duration"]), audio=au["codec_name"], audio_duration=float(au.get("duration", 0)), piece_lufs_before=I0, gain_db=round(gain, 2), audio_filter=af,
            lufs=I2, true_peak=P2, min_frame_diff=round(min(d), 3), max_frame_diff=round(max(d), 2), max_frame_diff_at_g=a.g0 + int(np.argmax(d)) + 1,
            frames_diff_under_0p15=[a.g0 + i + 1 for i, x in enumerate(d) if x < 0.15])
json.dump(info, open(os.path.join(HERE, "out", "conformB.json"), "w"), indent=1); print(json.dumps(info, indent=1))
font = ImageFont.truetype(os.path.join(FONTS, "WorkSans-Black.ttf"), 24)
idx = list(range(0, len(F), 6)); cols = 7; rows = (len(idx) + cols - 1) // cols; tw, th, lab = 385, 684, 34
shs = Image.new("RGB", (cols * tw, rows * (th + lab)), (16, 16, 20)); dr = ImageDraw.Draw(shs)
for i, k in enumerate(idx):
    x, y = (i % cols) * tw, (i // cols) * (th + lab); shs.paste(Image.fromarray(F[k]).resize((tw, th), Image.LANCZOS), (x, y + lab)); dr.text((x + 6, y + 3), "g%d  %.2f s" % (a.g0 + k, (a.g0 + k) / FPS), font=font, fill=(255, 255, 255))
sp = os.path.join(ROOT, "toon3d_shotB_fix_H_strip.png"); shs.save(sp); print(sp, shs.size)
