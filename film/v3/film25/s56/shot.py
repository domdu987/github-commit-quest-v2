#!/usr/bin/env python3
"""shot.py -- film 25 row 56: "วิ่งหนีกันลั่น" g 1659-1687 (1688 exclusive), 55.29-56.27 s.  PUPPET wide (Look A pipeline, s47/pup.py, three actors).
Wide, side-on: the tank stands across the trench at the left; three DIFFERENT Germans (german_a25, german_b25, german_c25) run away to the right with
run_away25 (arms flailing, helmets bouncing), at different speeds and distances, so no two are alike; FOLLOW pan at about 25 % of the frame width per second.  No DOF.
    python3 shot.py probe|draft|final <gspec>
"""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "s47"))
import t2lib as T
import pup
from mathutils import Vector
C, F = T.C, T.F
cast25 = C.cast25
G0, G1 = 1659, 1688
FIRST, LAST = G0 - 6, G1 - 1 + 6
PRESET = "t2_flee"
RUN = [("gen", "german_a25", (30.0, 3.0), 6.0, 0.00), ("g2", "german_b25", (33.0, 7.0), 5.4, 0.35), ("g3", "german_c25", (35.0, 0.8), 6.4, 0.65)]
GZ = {}


def pos_of(i, g):
    n, m, (x, y), v, ph = RUN[i]
    t = (g - G0) / 30.0
    return (x + v * t, y + 0.5 * math.sin(t * 2.0 + i), F.gh(x + v * t, y))


def pose_fn(i):
    n, m, (x, y), v, ph = RUN[i]
    def f(g):
        p = cast25.run_away25(m, ((g - G0) / 16.0 + ph) % 1.0, facing=1, hat_up=0.25 if g % 16 in (5, 6) else 0.0)
        p["light25"] = -1; p["rim25"] = 0.6
        return p
    return f


def cam_of(g):
    k = min(max((g - G0) / float(G1 - 1 - G0), 0.0), 1.0)
    cx = 33.0 + 5.0 * (g - G0) / 30.0 * 0.85 + 1.5                                           # FOLLOW pan with the runners (about 25 % of the frame width per second)
    d = 13.0
    return (cx - 2.0, 4.5 - d, 2.4), (cx + 0.5, 4.5, 2.2), 24.0


def report(Tk, g):
    return {}


if __name__ == "__main__":
    cmd = sys.argv[1]
    gs = [g for g in C.parse(sys.argv[2]) if FIRST <= g <= LAST]
    T.register(PRESET, "cross_flee", cards=[], cross=dict(F._CR, u=1.0), dress_n=0.5, near=False, clamp=False, tune=dict(green_k=1.0, cloud_k=0.95),
               world=dict(F.PRESETS["cross_flee"].get("world", {}), wire_belts=[], wire_coils=[], crates=[], barrels=[]),
               cam=dict(loc=cam_of(1672)[0], look_at=cam_of(1672)[1], lens=24.0))
    for k in ("fill",):
        F.PRESETS[PRESET].pop(k, None)
    Tk = pup.PupTake(PRESET, cam_of, lambda g, T_: T_.TK.set_crossing(T_.H, 1.0))
    sd = os.path.join(HERE, "work", "sprites_%d" % gs[0]); os.makedirs(sd, exist_ok=True)
    for i, (n, m, *_r) in enumerate(RUN):
        Tk.add(n, m, pose_fn(i), (lambda ii: (lambda g: pos_of(ii, g)))(i), sd, contact=dict(width=1.5, depth=0.7, opacity=0.6))
    Tk.pose(gs)
    out = os.path.join(HERE, "work", "draft") if cmd == "draft" else os.path.join(HERE, "frames")
    os.makedirs(out, exist_ok=True)
    scale, samples = (0.5, 8) if cmd == "draft" else (T.SCALE, T.SAMPLES)
    import numpy as np
    from PIL import Image
    for g in gs:
        js = os.path.join(out, "g_%04d.json" % g)
        if cmd == "final" and os.path.exists(js):
            continue
        rep = Tk.render_frame(g, out, scale=scale, samples=samples)
        json.dump(rep, open(js, "w"), default=float)
        pup.post_frame(g, out, rep, [sd] * 3, [r[0] for r in RUN])
        print("g %d %.1f s" % (g, rep["wall"]), flush=True)
