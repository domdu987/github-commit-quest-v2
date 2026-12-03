"""fast/analyse.py -- numbers for speed_report.md: CPU s per shot / pass (fast logs vs the reference logs), MAD vs reference, temporal flicker in shot C."""
import os, json, glob, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, "..", "film_b", "out", "final_720x1280_H_v2"); FAST = os.path.join(HERE, "out")
def logs(d):
    L = {}
    for p in sorted(glob.glob(os.path.join(d, "log_*.jsonl"))):
        for l in open(p):
            r = json.loads(l); L[r["g"]] = r           # the last entry of a frame wins (re-renders)
    return L
LF = logs(FAST); LR = logs(REF); res = {}
for shot in "ABC":
    gs = sorted(g for g in LF if LF[g]["shot"] == shot)
    if not gs: continue
    f = lambda L, k, G: float(np.mean([L[g][k] for g in G]))
    allr = sorted(g for g in LR if LR[g]["shot"] == shot)
    stage = float(np.mean([LF[g].get("cpu_stage_set", 0) + LF[g].get("cpu_stage_kong", 0) for g in gs]))
    res[shot] = dict(n=len(gs), ref_all=dict(n=len(allr), set=f(LR, "cpu_set", allr), kong=f(LR, "cpu_kong", allr), post=f(LR, "cpu_post", allr), total=f(LR, "cpu", allr)),
                     ref_same=dict(n=len([g for g in gs if g in LR]), set=f(LR, "cpu_set", [g for g in gs if g in LR]), kong=f(LR, "cpu_kong", [g for g in gs if g in LR]), post=f(LR, "cpu_post", [g for g in gs if g in LR]), total=f(LR, "cpu", [g for g in gs if g in LR])),
                     fast=dict(set=f(LF, "cpu_set", gs), kong=f(LF, "cpu_kong", gs), post=f(LF, "cpu_post", gs), stage=stage, total=f(LF, "cpu", gs), bbox=f(LF, "bbox_frac", gs), clip=max(LF[g].get("border_clip", 0) for g in gs)))
    M = {}
    for g in gs:
        a = cv2.imread(os.path.join(REF, "f_%04d.png" % (g + 1))).astype(np.float32); b = cv2.imread(os.path.join(FAST, "f_%04d.png" % (g + 1))).astype(np.float32)
        d = np.abs(a - b); m = d.max(-1); M[g] = dict(mad=float(d.mean()), p99=float(np.percentile(m, 99)), gt24=float((m > 24).mean() * 100))
    w = max(M, key=lambda g: M[g]["mad"]); res[shot]["mad"] = dict(mean=float(np.mean([v["mad"] for v in M.values()])), worst_g=w, worst=M[w], best=min(v["mad"] for v in M.values()), per=M)
# temporal flicker, shot C: mean |f(t-1) - 2 f(t) + f(t+1)| / 2 (motion that is linear over 3 frames cancels; flicker does not)
gs = [g for g in range(173, 240) if os.path.exists(os.path.join(FAST, "f_%04d.png" % (g + 1)))]
if len(gs) == 67:
    def seq(d): return [cv2.imread(os.path.join(d, "f_%04d.png" % (g + 1))).astype(np.float32) for g in gs]
    out = {}
    for nm, d in (("ref", REF), ("fast", FAST)):
        S = seq(d); fl = [np.abs(S[i - 1] - 2 * S[i] + S[i + 1]).mean() / 2 for i in range(1, len(S) - 1)]; td = [np.abs(S[i + 1] - S[i]).mean() for i in range(len(S) - 1)]
        # the same on the lower-left road / cars (x < 250, y > 640)
        fl2 = [np.abs(S[i - 1][640:, :250] - 2 * S[i][640:, :250] + S[i + 1][640:, :250]).mean() / 2 for i in range(1, len(S) - 1)]
        out[nm] = dict(flicker=float(np.mean(fl)), flicker_max=float(np.max(fl)), frame_diff=float(np.mean(td)), flicker_road_left=float(np.mean(fl2)))
    res["flicker_C"] = out
json.dump(res, open(os.path.join(HERE, "analysis.json"), "w"), indent=1)
for k, v in res.items(): print(k, json.dumps({a: b for a, b in v.items() if a != "mad"}), (v.get("mad") and {a: b for a, b in v["mad"].items() if a != "per"}))
