#!/usr/bin/env python3
"""s59 -- row 59 "ที่ที่คนข้ามไม่ได้" (g 1746-1777), FRONT cross_hero, Look A.  W: the Mark I bridges the trench side-on (cross hook u 0.55, tracks on the lips), and three Tommies
(tommy_a25, tommy_c25, tommy_d25: walk cycles, different pose phase / size) walk across behind it, feet planted-stepping.  Camera PULL 10 % (reveal the Tommies).  A wide: no DOF, no backdrop.
   python3 shot.py probe|draft|final <gspec>   post: python3 ../s21/post_d.py . <gspec>"""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "s21"))
import d25 as D
C, F, cast25, bpy = D.C, D.F, D.C.cast25, D.bpy
from mathutils import Vector
G0, G1 = 1746, 1778
V = 0.085
WALKERS = [("w1", "tommy_a25", 3.0, 13.0, 1.7, 0.0), ("w2", "tommy_c25", -1.0, 14.5, 1.55, 0.4), ("w3", "tommy_d25", -5.0, 12.2, 1.8, 0.7)]


class Take(D.Rig):
    SHADE = False
    SCALE, SAMPLES = 0.7, 14

    def __init__(self, work):
        D.Rig.__init__(self, "cross_hero", work, fstop=None, sun_e=8.0, sky_k=1.2, sun_left=30.0, sun_el=36.0)
        for n, m, *_ in WALKERS:
            self.actor(n, m, contact=dict(width=1.4, depth=0.7, opacity=0.6))

    def cam_of(self, g):
        u = (g - G0) / float(G1 - 1 - G0); w = C.calm(u)
        d = 1.0 + 0.10 * w                                           # PULL 10 %
        loc0 = Vector((4.0, -11.0, 1.4)); look = Vector((2.5, 5.0, 3.4))
        loc = look + (loc0 - look) * d
        return (loc, look), 21.0

    def pos(self, g, x0, y, sc):
        x = x0 + V * (g - G0) * 1.0 + 0.0
        return Vector((x, y, F.gh(x, y)))

    def setup(self, gs):
        for g in gs:
            cam, lens = self.cam_of(g)
            per = {}
            for n, m, x0, y, sc, ph in WALKERS:
                p = json.loads(json.dumps(cast25.cycle(m, (g - G0) / 28.0 + ph, "walk"), default=list))
                p["light25"] = -1; p["rim25"] = 0.6
                per[n] = dict(feet=self.pos(g, x0, y, sc), pose=p, scale=sc)
            self.key_frame(g, cam, lens, per)
        self.pose_frames(gs)


if __name__ == "__main__":
    D.cli(Take, G0, G1)
