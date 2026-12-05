"""hook3d/mk_sheet.py -- the staging sheets: per shot, the approved puppet frame | the toon-3D staging frame at the same g.

    python3 mk_sheet.py [--src out/preview_540x960] [--cols 3] [--prefix staging_sheet] [--label "3D staging (preview)"]
-> <prefix>_1.png (S01-S12), <prefix>_2.png (S13-S24), each 2160 px wide, and <prefix>.png (all 24).
The v2 fix pass: --src out/v2_preview_540x960 --prefix staging_v2_sheet --label "3D staging v2 (preview)".
Puppet frames: v10/film/out/final_720x1280/comp_notitle/f_####.png (read only). No bpy.
"""
import os, sys, re, argparse
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ap = argparse.ArgumentParser(); ap.add_argument("--src", default=os.path.join(HERE, "out", "preview_540x960")); ap.add_argument("--cols", type=int, default=3)
ap.add_argument("--out", default=HERE); ap.add_argument("--prefix", default="staging_sheet"); ap.add_argument("--label", default="3D staging (preview)"); a = ap.parse_args()
PUP = os.path.join(PROJ, "v10", "film", "out", "final_720x1280", "comp_notitle")
src = open(os.path.join(HERE, "shots3d.py")).read()
REPS = [(m.group(1), int(m.group(2))) for m in re.finditer(r'ID = "(S\d\d)"; REP = (\d+)', src)]
assert len(REPS) == 24, len(REPS)
FONT = None
for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
    if os.path.exists(p): FONT = p; break
font = lambda s: ImageFont.truetype(FONT, s) if FONT else ImageFont.load_default()
W = 2160; COLS = a.cols; GAP = 12; CW = (W - GAP * (COLS + 1)) // COLS; FW = (CW - 4) // 2; FH = FW * 16 // 9; LH = 44; CH = FH + LH


def cell(sid, g):
    im = Image.new("RGB", (CW, CH), (18, 18, 22)); dr = ImageDraw.Draw(im)
    dr.text((8, 6), "%s g%d" % (sid, g), font=font(28), fill=(255, 255, 255))
    dr.text((FW - 150, 14), "puppet (approved)", font=font(15), fill=(170, 170, 180)); dr.text((FW + 12, 14), a.label, font=font(15), fill=(255, 190, 120))
    for i, p in enumerate((os.path.join(PUP, "f_%04d.png" % (g + 1)), os.path.join(a.src, "f_%04d.png" % (g + 1)))):
        if os.path.exists(p): im.paste(Image.open(p).convert("RGB").resize((FW, FH), Image.LANCZOS), (i * (FW + 4), LH))
        else: dr.text((i * (FW + 4) + 20, LH + FH // 2), "MISSING", font=font(30), fill=(255, 60, 60))
    return im


def sheet(reps, path):
    rows = (len(reps) + COLS - 1) // COLS
    sh = Image.new("RGB", (W, GAP + rows * (CH + GAP)), (0, 0, 0))
    for i, (sid, g) in enumerate(reps): sh.paste(cell(sid, g), (GAP + (i % COLS) * (CW + GAP), GAP + (i // COLS) * (CH + GAP)))
    sh.save(path); print(path, sh.size)


sheet(REPS[:12], os.path.join(a.out, a.prefix + "_1.png")); sheet(REPS[12:], os.path.join(a.out, a.prefix + "_2.png"))
COLS = 6; W0 = W; CW = (W - GAP * (COLS + 1)) // COLS; FW = (CW - 4) // 2; FH = FW * 16 // 9; CH = FH + LH
sheet(REPS, os.path.join(a.out, a.prefix + ".png"))
