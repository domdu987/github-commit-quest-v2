"""rows_sheet.py cut.json video.mp4 out.png [th=200] [us=0.1,0.37,0.63,0.9] [t_off=0] -- one row per shot, len(us) frames each."""
import sys, json, cv2
from PIL import Image, ImageDraw, ImageFont
cut, vid, out = sys.argv[1], sys.argv[2], sys.argv[3]
th = int(sys.argv[4]) if len(sys.argv) > 4 else 200
us = [float(x) for x in (sys.argv[5] if len(sys.argv) > 5 else "0.1,0.37,0.63,0.9").split(",")]
t_off = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
S = json.load(open(cut, encoding="utf-8"))
cap = cv2.VideoCapture(vid); fps = cap.get(cv2.CAP_PROP_FPS) or 24
rows = []
for r in S["shots"]:
    n = r["f1"] - r["f0"]; ims = []
    for u in us:
        k = r["f0"] + int(round(u * (n - 1)))
        cap.set(cv2.CAP_PROP_POS_FRAMES, k + int(round(t_off * fps))); ok, f = cap.read()
        if not ok: continue
        im = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)); ims.append((k, im.resize((int(im.width * th / im.height), th), Image.LANCZOS)))
    rows.append((r, ims))
tw = rows[0][1][0][1].width; lab = 150
Sh = Image.new("RGB", (lab + len(us) * (tw + 3), len(rows) * (th + 3)), (14, 14, 18)); d = ImageDraw.Draw(Sh)
try: fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except Exception: fnt = None
for i, (r, ims) in enumerate(rows):
    y = i * (th + 3)
    d.text((6, y + 6), "%s %s" % (r["id"], r.get("cls", "")), font=fnt, fill=(235, 235, 240))
    d.text((6, y + 28), "f%d-%d" % (r["f0"], r["f1"]), font=fnt, fill=(170, 170, 180))
    d.text((6, y + 50), "%.2f s" % ((r["f1"] - r["f0"]) / 24.0), font=fnt, fill=(170, 170, 180))
    for j, (k, im) in enumerate(ims):
        Sh.paste(im, (lab + j * (tw + 3), y))
Sh.save(out); print("wrote", out, Sh.size)
