"""old_vs_new.png: three frames of the approved hook (paper-puppet Kong) beside three frames of the toon-3D test at
similar shot sizes.  Frames are taken from the two encoded files.

    python3 compare18.py [--new 40,128,214] [--old 13.3,25.6,38.6]"""
import os, subprocess, argparse, io
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PROJ = os.path.dirname(os.path.dirname(ROOT))
HOOK = os.path.join(PROJ, "v10", "film", "DZ09_EP1_hook_916_v4.mp4")
NEW = os.path.join(ROOT, "toon3d_test_10s.mp4")
ap = argparse.ArgumentParser(); ap.add_argument("--new", default="40,128,214"); ap.add_argument("--old", default="13.3,25.6,38.6")
a = ap.parse_args()


def grab(path, t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-threads", "1", "-ss", "%.4f" % t, "-i", path, "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(raw)).convert("RGB")


old = [float(x) for x in a.old.split(",")]; new = [int(x) for x in a.new.split(",")]
cw, ch, pad, lab, head = 540, 960, 12, 44, 70
font = ImageFont.truetype(os.path.join(PROJ, "fonts", "Kanit_900Black.ttf"), 26)
big = ImageFont.truetype(os.path.join(PROJ, "fonts", "Kanit_900Black.ttf"), 38)
S = Image.new("RGB", (2 * cw + 3 * pad, head + 3 * (ch + lab + pad) + pad), (16, 16, 22)); D = ImageDraw.Draw(S)
D.text((pad + 8, 12), "OLD  approved hook, paper puppet", font=big, fill=(200, 200, 210))
D.text((2 * pad + cw + 8, 12), "NEW  toon-3D test, relit set", font=big, fill=(255, 196, 80))
names = ["wide-medium, with the cutter", "the phone line (same words)", "medium-wide, toward the car"]
for r in range(3):
    y = head + r * (ch + lab + pad)
    S.paste(grab(HOOK, old[r]).resize((cw, ch), Image.LANCZOS), (pad, y + lab))
    S.paste(grab(NEW, (new[r] + 0.5) / 24.0).resize((cw, ch), Image.LANCZOS), (2 * pad + cw, y + lab))
    D.text((pad + 6, y + 4), "hook %.1f s   %s" % (old[r], names[r]), font=font, fill=(200, 200, 210))
    D.text((2 * pad + cw + 6, y + 4), "test %.2f s (frame %d)" % (new[r] / 24.0, new[r]), font=font, fill=(255, 196, 80))
out = os.path.join(ROOT, "old_vs_new.png"); S.save(out); print(out, S.size)
