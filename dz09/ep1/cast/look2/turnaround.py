"""turnaround.py -- LOOK TEST v2 proof: Kong, the junior and the driver, eight drawings of a full turn, new shading on
mid-grey and on a night-blue card, and the OLD drawings of the same angles underneath.  No Blender.
    python3 turnaround.py            -> turnaround_v2.png, turnaround_v2_<name>.png"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
CAST = os.path.abspath(os.path.join(HERE, ".."))
PROJ = os.path.abspath(os.path.join(CAST, "..", ".."))
sys.path.insert(0, CAST)
import rast9, draw9 as D9, views9, shade9

PPD = int(os.environ.get("TA_PPD", 110))
GREY = (138, 141, 146); NIGHT = (24, 32, 58)
NIGHT_TINT = (0.62, 0.70, 0.92)
CAST3 = (("Kong  (kong_ep1_04)", "kong_ep1_04", "kong"), ("Junior rescue worker  (crew_bitten)", "crew_bitten", "junior"), ("Zombie driver  (driver)", "driver", "driver"))
KEY = dict(key_az=135, rim_az=15, rim_col=shade9.COOL_RIM)
FONT = os.path.join(PROJ, "fonts", "Kanit-SemiBold.ttf")
if not os.path.exists(FONT):
    import glob
    FONT = (glob.glob(os.path.join(PROJ, "fonts", "*Kanit*.ttf")) + [None])[0]


def font(sz):
    try: return ImageFont.truetype(FONT, sz)
    except Exception: return ImageFont.load_default()


def cell(im, cv, ppd, x_half=1.25, top_pad=0.10):
    """crop a drawing to a fixed window around the figure axis."""
    cx = int(round((0.0 - cv[0]) * ppd)); w = int(round(x_half * ppd))
    return im[:, max(0, cx - w):cx + w]


def old_view(view, s):
    """what the film shows today at that angle: no 3/4 back drawing exists."""
    return None if view == "qb" else (view, s)


def block(title, spec, x_half):
    rows = []
    for lab, bg, tint, new in (("NEW  mid-grey", GREY, (1, 1, 1), True), ("NEW  night", NIGHT, NIGHT_TINT, True), ("OLD (today's film)", GREY, (1, 1, 1), False)):
        cells = []
        if new: views9.install()
        else: views9.uninstall()
        for view, s in views9.TURN:
            if not new and old_view(view, s) is None:
                cells.append(None); continue
            im, cv, fig = shade9.compose(spec, dict(view=view, s=s), ppd=PPD, light=KEY, bg=bg, tint=tint, shaded=new, contact=True, rim_gain=1.6)
            sp_ = fig["spec"]; top = int(max(0, (-(sp_["legs"] + sp_["torso"] + 1.0 + sp_["hair"]["top"]) - 0.30 - cv[1]) * PPD))
            cells.append(cell(im, cv, PPD, x_half)[top:])
        h = max(c.shape[0] for c in cells if c is not None); w = max(c.shape[1] for c in cells if c is not None)
        cells = [c if c is not None else np.full((h, w, 3), 60, np.uint8) for c in cells]
        rows.append((lab, np.concatenate(cells, 1), w))
    views9.uninstall()
    W = rows[0][1].shape[1]; cw = rows[0][2]
    head_h, lab_h = 64, 30
    H = head_h + sum(r[1].shape[0] + lab_h for r in rows)
    sheet = Image.new("RGB", (W, H), (20, 20, 22)); d = ImageDraw.Draw(sheet)
    d.text((12, 4), title, font=font(26), fill=(255, 255, 255))
    for i, (view, s) in enumerate(views9.TURN):
        t = "%s  %s" % (views9.NAMES[view], {"front": "", "back": ""}.get(view, "faces right >" if s > 0 else "< faces left"))
        d.text((i * cw + 8, 38), t, font=font(17), fill=(255, 196, 60))
    y = head_h
    for lab, arr, _ in rows:
        d.rectangle((0, y, W, y + lab_h), fill=(44, 44, 48)); d.text((10, y + 3), lab, font=font(18), fill=(235, 235, 235))
        y += lab_h
        sheet.paste(Image.fromarray(arr), (0, y))
        if lab.startswith("OLD"):
            for i, (view, s) in enumerate(views9.TURN):
                if view == "qb":
                    d.text((i * cw + 14, y + arr.shape[0] // 2 - 20), "no drawing\n(film used side\nor back here)", font=font(17), fill=(230, 230, 230))
        y += arr.shape[0]
    return sheet


def main():
    sheets = []
    for title, spec, short in CAST3:
        sh = block(title, spec, 1.45 if "kong" in spec else 1.05)
        sh.save(os.path.join(HERE, "turnaround_v2_%s.png" % short))
        sheets.append(sh)
    W = max(s.width for s in sheets)
    allv = Image.new("RGB", (W, sum(s.height for s in sheets) + 46), (20, 20, 22))
    d = ImageDraw.Draw(allv)
    d.text((12, 6), "DEAD ZONE 09  look test v2: turnaround (key light from upper left, blue rim from the right)", font=font(24), fill=(255, 255, 255))
    y = 46
    for s in sheets:
        allv.paste(s, (0, y)); y += s.height
    allv.save(os.path.join(HERE, "turnaround_v2.png"))
    print("saved", allv.size)


if __name__ == "__main__":
    main()
