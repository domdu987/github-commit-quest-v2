"""hook3d/mk_fix_sheet.py -- fix_before_after.png of the v2 fix pass: per changed shot, old 3D still | new 3D still | puppet frame.
    python3 mk_fix_sheet.py [--old out/preview_540x960] [--new out/v2_preview_540x960]
No bpy. Puppet frames: v10/film/out/final_720x1280/comp_notitle/f_####.png (read only)."""
import os, argparse
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ap = argparse.ArgumentParser(); ap.add_argument("--old", default=os.path.join(HERE, "out", "preview_540x960")); ap.add_argument("--new", default=os.path.join(HERE, "out", "v2_preview_540x960"))
ap.add_argument("--out", default=os.path.join(HERE, "fix_before_after.png")); a = ap.parse_args()
PUP = os.path.join(PROJ, "v10", "film", "out", "final_720x1280", "comp_notitle")
ROWS = [("B1  S01", 70, "Kong's hair shows (head tipped 12 deg forward, turned 20 deg past the lens)"),
        ("B2  S06", 292, "the young worker behind Kong, smaller, against the rear door"),
        ("B3  S08", 364, "hero cutter horizontal at the seam, jaws, sparks; puppet camera"),
        ("B3  S09", 412, "gauge with 3 bars, Kong's torso beside it; puppet macro camera"),
        ("B4  S10", 452, "phone at chest height, missed-call screen, worried face"),
        ("B5  S18", 870, "driver's head whole under the roof edge (v1: hair through the roof), central, eyes readable"),
        ("B6  S12", 586, "sweat drop on Kong"), ("B6  S13", 640, "sweat drop on Kong"),
        ("B7  S21", 1058, "the puppet film's red cast after the bite (violet over the night)"),
        ("B7  S21", 1049, "driver's arms round the worker, not through him (no v1 still of this frame)"),
        ("B8  S22", 1108, "Kong's face stays 3/4 to the lens (was a profile with the eye on the rim), sweat drop"),
        ("A   S04", 214, "costume2 extras (rider, salaryman + umbrella, poncho, office woman ...)")]
FONT = next((p for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf") if os.path.exists(p)), None)
font = lambda s: ImageFont.truetype(FONT, s) if FONT else ImageFont.load_default()
FW, FH, G_, LH, COLS = 360, 640, 6, 62, 2
CW = 3 * FW + 2 * G_; CH = FH + LH
rows = (len(ROWS) + COLS - 1) // COLS
sh = Image.new("RGB", (12 + COLS * (CW + 12), 12 + rows * (CH + 12)), (0, 0, 0))
for i, (sid, g, note) in enumerate(ROWS):
    im = Image.new("RGB", (CW, CH), (18, 18, 22)); dr = ImageDraw.Draw(im)
    dr.text((8, 4), "%s  g%d" % (sid, g), font=font(26), fill=(255, 255, 255)); dr.text((250, 10), note, font=font(15), fill=(200, 200, 210))
    for k, (lab, p, col) in enumerate((("OLD 3D (v1)", os.path.join(a.old, "f_%04d.png" % (g + 1)), (170, 170, 180)), ("NEW 3D (v2)", os.path.join(a.new, "f_%04d.png" % (g + 1)), (255, 190, 120)),
                                       ("PUPPET (approved)", os.path.join(PUP, "f_%04d.png" % (g + 1)), (150, 220, 160)))):
        x = k * (FW + G_); dr.text((x + 8, 38), lab, font=font(16), fill=col)
        if os.path.exists(p): im.paste(Image.open(p).convert("RGB").resize((FW, FH), Image.LANCZOS), (x, LH))
        else: dr.text((x + 60, LH + FH // 2), "no still", font=font(26), fill=(120, 120, 130))
    sh.paste(im, (12 + (i % COLS) * (CW + 12), 12 + (i // COLS) * (CH + 12)))
sh.save(a.out); print(a.out, sh.size)
