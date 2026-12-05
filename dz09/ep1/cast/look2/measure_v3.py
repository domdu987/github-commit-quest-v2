"""measure_v3.py -- look v3 numbers.
    python3 measure_v3.py faces     mean face luminance, old (switch off) vs new, on the white faces of S06 / S10 / S22
    python3 measure_v3.py motion    24 consecutive frames of S19 at draft size: steps of the painted light, shading change, strip"""
import os, sys, json, glob
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, "tmp")
lum = lambda im: im[..., 2] * 0.299 + im[..., 1] * 0.587 + im[..., 0] * 0.114


def faces():
    recs = {}
    for f in glob.glob(os.path.join(T, "ba_on", "log_*.json")):
        for r in json.load(open(f)): recs[r["g"]] = r
    allr = []
    for sid, g in (("S06", 292), ("S10", 452), ("S22", 1108)):
        a = cv2.imread(os.path.join(T, "ba_off", "%s_g%04d.png" % (sid, g))).astype(np.float32)
        b = cv2.imread(os.path.join(T, "ba_on", "%s_g%04d.png" % (sid, g))).astype(np.float32)
        H, W = a.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W]
        for nm, hd in sorted(recs[g]["heads"].items()):
            if "driver" in nm: continue                      # the zombie's face is green, not a white face
            cx, cy, r = hd[0] * W, hd[1] * H, hd[2] * W
            disc = (xx - cx) ** 2 + (yy - cy) ** 2 < (0.92 * r) ** 2
            if disc.sum() < 200: continue
            la, lb = lum(a), lum(b)
            skin = disc & (la > 0.62 * np.percentile(la[disc], 95)) & (a.min(-1) > 0.55 * a.max(-1))     # pale paint of the old frame inside the head
            if skin.sum() < 150: continue
            ra, rb = la[skin].mean(), lb[skin].mean()
            ca = (a[skin][:, 0].mean() - a[skin][:, 2].mean()); cb = (b[skin][:, 0].mean() - b[skin][:, 2].mean())
            allr.append((sid, nm, ra, rb))
            print("%s %-14s face px %6d  luminance old %.1f new %.1f  change %+.1f %%   blue-minus-red old %+.1f new %+.1f (of 255)" % (sid, nm, skin.sum(), ra, rb, (rb / ra - 1) * 100, ca, cb))
    print("largest change %.1f %%" % max(abs(rb / ra - 1) * 100 for _, _, ra, rb in allr))


def motion():
    on = sorted(glob.glob(os.path.join(T, "mo_on", "S*_g*.png"))); on = [p for p in on if "_depth" not in p]
    off = [p.replace("mo_on", "mo_off") for p in on]
    rec = {r["g"]: r for f in glob.glob(os.path.join(T, "mo_on", "log_*.json")) for r in json.load(open(f))}
    gs = sorted(rec)
    print("frames", len(on), "g", gs[0], "..", gs[-1])
    names = sorted({n for g in gs for n in (rec[g].get("lights") or {})})
    for n in names:
        seq = [(g, rec[g]["lights"].get(n)) for g in gs if (rec[g].get("lights") or {}).get(n)]
        dk = dr = dc = da = 0.0
        for (g0, a), (g1, b) in zip(seq, seq[1:]):
            if g1 != g0 + 1: continue
            dk = max(dk, abs((b["key_az"] - a["key_az"] + 180) % 360 - 180)); dr = max(dr, abs((b["rim_az"] - a["rim_az"] + 180) % 360 - 180))
            dc = max(dc, max(abs(x - y) for x, y in zip(a["rim_col"], b["rim_col"]))); da = max(da, abs(a["rim_amt"] - b["rim_amt"]))
        print("%-12s frames %2d  key %s..%s deg, largest step %.0f deg | rim %s..%s deg, largest step %.0f deg | rim colour step %.3f | rim amount step %.2f" % (
            n, len(seq), min(x["key_az"] for _, x in seq), max(x["key_az"] for _, x in seq), dk, min(x["rim_az"] for _, x in seq), max(x["rim_az"] for _, x in seq), dr, dc, da))
    A = [cv2.imread(p).astype(np.float32) for p in on]; B = [cv2.imread(p).astype(np.float32) for p in off]
    s = []; boxes = []
    for a, b in zip(A, B):
        m = np.abs(a - b).max(-1) > 6
        ys, xs = np.nonzero(m)
        boxes.append((xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None)
        s.append(100.0 * (lum(a)[m].mean() - lum(b)[m].mean()) / max(lum(b)[m].mean(), 1e-3) if m.sum() > 50 else 0.0)
    d = [abs(x - y) for x, y in zip(s, s[1:])]
    print("shading (new minus old, mean over the pixels the look changes, %% of the old luminance) per frame:", " ".join("%.1f" % x for x in s))
    print("largest frame-to-frame change of that shading: %.2f points (mean %.2f)" % (max(d), sum(d) / len(d)))
    bx = [b for b in boxes if b]
    x0 = max(0, min(b[0] for b in bx) - 6); y0 = max(0, min(b[1] for b in bx) - 6); x1 = max(b[2] for b in bx) + 6; y1 = max(b[3] for b in bx) + 6
    tiles = [a[y0:y1, x0:x1] for a in A]
    rows = [np.hstack(tiles[i:i + 12]) for i in range(0, len(tiles), 12)]
    w = max(r.shape[1] for r in rows)
    cv2.imwrite(os.path.join(HERE, "motion_v3_strip.png"), np.vstack([cv2.copyMakeBorder(r, 0, 4, 0, w - r.shape[1], cv2.BORDER_CONSTANT) for r in rows]).astype(np.uint8))
    print("strip", (x1 - x0, y1 - y0), "per frame ->", os.path.join(HERE, "motion_v3_strip.png"))


{"faces": faces, "motion": motion}[sys.argv[1]]()
