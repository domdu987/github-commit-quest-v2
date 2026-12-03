"""fast/cmp.py -- compare frames with the approved reference (film_b/out/final_720x1280_H_v2). MAD on 8-bit sRGB values (0..255).
    python3 cmp.py DIR [g ...]        # every f_####.png in DIR (or the listed clip frames g)"""
import sys, os, glob, json
import numpy as np, cv2
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "film_b", "out", "final_720x1280_H_v2")
def load(p): return cv2.imread(p, cv2.IMREAD_COLOR).astype(np.float32)
def stats(a, b):
    d = np.abs(a - b); m = d.max(-1)
    return dict(mad=round(float(d.mean()), 3), p99=round(float(np.percentile(m, 99)), 1), mx=round(float(m.max()), 1), gt8=round(float((m > 8).mean() * 100), 3), gt24=round(float((m > 24).mean() * 100), 3))
if __name__ == "__main__":
    d = sys.argv[1]; gs = [int(x) for x in sys.argv[2:]]
    fs = sorted(glob.glob(os.path.join(d, "f_[0-9][0-9][0-9][0-9].png")))
    out = {}
    for p in fs:
        g = int(os.path.basename(p)[2:6]) - 1
        if gs and g not in gs: continue
        rp = os.path.join(REF, os.path.basename(p))
        if not os.path.exists(rp): continue
        out[g] = stats(load(p), load(rp)); print(g, out[g])
    if out:
        w = max(out, key=lambda g: out[g]["mad"]); print("n", len(out), "mean MAD", round(float(np.mean([v["mad"] for v in out.values()])), 3), "worst g", w, out[w])
        json.dump(out, open(os.path.join(d, "cmp.json"), "w"), indent=1)
