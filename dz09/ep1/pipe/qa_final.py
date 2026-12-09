"""qa_final.py SCENE [--tree out_look3] [--size 720x1280]: a numeric scan of a scene's final frames, before the conform.
Flags: tiny files, near-black frames, single-frame spikes (a frame unlike both neighbours while they match each other),
and saturated speckle (fireflies).  Writes <tree>/final_<size>/<scene>/qa_<scene>.json and prints the flags."""
import os, sys, json, argparse
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser(); ap.add_argument("scene"); ap.add_argument("--tree", default="out_look3")
ap.add_argument("--size", default="720x1280"); ap.add_argument("--tier", default="final")
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
cut = json.load(open(os.path.join(here, "cut", a.scene + ".json")))
base = os.path.join(here, a.tree, f"{a.tier}_{a.size}", a.scene)

def small(p):
    im = Image.open(p).convert("L"); w, h = im.size
    return np.asarray(im.resize((w // 8, h // 8), Image.BOX), dtype=np.float32), np.asarray(im)

flags, stats, missing = [], {}, 0
for sh in cut["shots"]:
    sid, n = sh["id"], sh["frames"]; d = os.path.join(base, sid); prev = []
    sm = {}
    for i in range(1, n + 1):
        p = os.path.join(d, f"f_{i:04d}.png")
        if not os.path.exists(p): missing += 1; continue
        sz = os.path.getsize(p)
        if sz < 20000: flags.append((sid, i, "tiny file %d B" % sz))
        try: s, full = small(p)
        except Exception as e: flags.append((sid, i, "unreadable: %s" % e)); continue
        sm[i] = s
        m = float(full.mean()); blk = float((full < 8).mean()); sat = float((full >= 250).mean())
        stats[f"{sid}/{i}"] = (round(m, 2), round(blk, 4), round(sat, 5))
        if m < 4.0: flags.append((sid, i, "near-black mean %.1f" % m))
        if sat > 0.002:                                   # bright speckle: many saturated pixels that are isolated
            b = (full >= 250).astype(np.uint8); iso = b[1:-1, 1:-1] & (b[:-2, 1:-1] == 0) & (b[2:, 1:-1] == 0) & (b[1:-1, :-2] == 0) & (b[1:-1, 2:] == 0)
            if iso.sum() > 50: flags.append((sid, i, "isolated bright pixels %d" % int(iso.sum())))
    for i in sm:
        if i - 1 in sm and i + 1 in sm:
            d1 = float(np.abs(sm[i] - sm[i - 1]).mean()); d2 = float(np.abs(sm[i] - sm[i + 1]).mean()); d0 = float(np.abs(sm[i - 1] - sm[i + 1]).mean())
            if min(d1, d2) > 6.0 and min(d1, d2) > 3.0 * max(d0, 1.0):
                flags.append((sid, i, "spike: %.1f / %.1f vs neighbours %.1f" % (d1, d2, d0)))
out = dict(scene=a.scene, frames_checked=len(stats), missing=missing, flags=flags)
json.dump(dict(out, stats=stats), open(os.path.join(base, f"qa_{a.scene}.json"), "w"), indent=0)
print(f"qa {a.scene}: {len(stats)} frames checked, {missing} missing, {len(flags)} flags")
for f in flags: print("  %s f_%04d  %s" % f)
