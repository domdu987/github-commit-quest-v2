"""before_after.py -- LOOK TEST v2: approved frame | the same frame with the switch on, labelled.
    python3 before_after.py [dir with the new frames, default tmp/ba_on] -> before_after_v2.png (+ one PNG per frame in pairs/)"""
import os, sys, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OLD = os.path.join(PROJ, "v10", "film", "out", "final_720x1280", "comp_notitle", "f_%04d.png")
NEW = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "tmp/ba_on")
FRAMES = (("S06", 292, "two rescuers at the car"), ("S10", 452, "Kong close, phone"), ("S21", 1058, "the bite"), ("S22", 1108, "Kong turning"))
FONT = os.path.join(PROJ, "fonts", "Kanit_900Black.ttf")
F = lambda s: ImageFont.truetype(FONT, s)


def pair(sid, g, note, extra=None):
    old = Image.open(extra[0] if extra else os.path.join(HERE, "tmp", "ba_off", "%s_g%04d.png" % (sid, g))).convert("RGB")   # today's render, switch off (same code, same runner)
    new = Image.open(extra[1] if extra else os.path.join(NEW, "%s_g%04d.png" % (sid, g))).convert("RGB")
    W, H = old.size
    im = Image.new("RGB", (W * 2 + 12, H + 64), (16, 16, 18)); d = ImageDraw.Draw(im)
    im.paste(old, (0, 64)); im.paste(new, (W + 12, 64))
    d.text((12, 6), "%s  g%d  %s" % (sid, g, note), font=F(26), fill=(255, 255, 255))
    d.text((12, 36), "OLD (switch off = the film today)", font=F(20), fill=(200, 200, 200)); d.text((W + 24, 36), "NEW (look v3, switch on)", font=F(20), fill=(255, 196, 60))
    return im


def main():
    os.makedirs(os.path.join(HERE, "pairs_v3"), exist_ok=True)
    ims = []
    for sid, g, note in FRAMES:
        p = pair(sid, g, note); p.save(os.path.join(HERE, "pairs_v3", "ba_%s_g%04d.png" % (sid, g))); ims.append(p)
    ex = os.path.join(HERE, "tmp", "extra.txt")
    if os.path.exists(ex):
        for ln in open(ex).read().strip().splitlines():
            sid, g, note, a, b = ln.split("|")
            p = pair(sid, int(g), note, (a, b)); p.save(os.path.join(HERE, "pairs_v3", "ba_%s_g%04d.png" % (sid, int(g)))); ims.append(p)
    W = ims[0].width; H = ims[0].height
    cols = 2; rows = (len(ims) + 1) // 2
    sheet = Image.new("RGB", (W * cols + 16, H * rows + 8 * rows), (16, 16, 18))
    for i, p in enumerate(ims):
        sheet.paste(p, ((i % cols) * (W + 16), (i // cols) * (H + 8)))
    sheet.save(os.path.join(HERE, "before_after_v3.png"))
    print("saved", sheet.size)


if __name__ == "__main__":
    main()
