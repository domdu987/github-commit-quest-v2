#!/usr/bin/env python3
"""s42 -- row 42 "ที่เหลือติดหล่ม" (g 1266-1300), FRONT front_stuck, Look A.  M: the Mark I sunk to its sponsons in mud (state 'stuck'), three Tommies (tommy_a25 / c25 / d25, push poses, mirrored to push left) heave
against the hull side with a push-and-release rhythm (squash accents), mud splats fly from the tracks (brown blobs on parabolas, staggered).  PULL 10 % over the shot.  Hull dressed as one calm olive plate behind them.
   python3 shot.py probe|draft|final <gspec>   post: python3 ../s21/post_d.py . <gspec>"""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "s21"))
import d25 as D
C, F, cast25, bpy = D.C, D.F, D.C.cast25, D.bpy
from mathutils import Vector
G0, G1 = 1266, 1301
CREW = [("c1", "tommy_a25", -43.8, 0.0), ("c2", "tommy_c25", -46.6, 0.35), ("c3", "tommy_d25", -49.6, 0.7)]
SPLATS = [(1268, -43.0, 0.0), (1275, -46.0, 1.0), (1281, -44.5, -1.0), (1288, -47.5, 1.0), (1293, -43.5, 0.0), (1297, -46.5, -1.0)]


class Take(D.Rig):
    def __init__(self, work):
        D.Rig.__init__(self, "front_stuck", work, fstop=2.4, sun_e=9.0, sky_k=1.1, sun_left=30.0, sun_el=34.0)
        self.H = F.S["tanks_h"][0]
        D.flatten_hull(self.H, (0.34, 0.38, 0.20))
        for n, m, *_ in CREW:
            self.actor(n, m, contact=dict(width=1.4, depth=0.7, opacity=0.6))
        mud = bpy.data.materials.new("splat"); mud.use_nodes = True
        b = mud.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.30, 0.18, 0.08, 1); b.inputs["Roughness"].default_value = 0.8
        self.sp = []
        for i in range(len(SPLATS)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=12, ring_count=8, location=(0, 0, -50)); o = bpy.context.active_object
            o.data.materials.append(mud); self.sp.append(o)
        self.tx = self.H.root.location.x

    def cam_of(self, g):
        u = (g - G0) / float(G1 - 1 - G0); w = C.calm(u)
        look = Vector((-1.0, -46.5, 1.7)); loc0 = Vector((5.0, -56.0, 1.6))
        loc = look + (loc0 - look) * (1.0 + 0.10 * w)                    # PULL 10 %
        return (loc, look), 24.0

    def crew_pose(self, m, g, off):
        k = g - G0
        p = D.story(m + "_push")
        ph = ((k / 7.0) + off) % 1.0
        heave = math.sin(ph * 2 * math.pi)
        p["lean"] = round(p.get("lean", 0) + 4 * heave, 2)
        p["squash"] = [round(1.0 + 0.04 * heave, 3), round(1.0 - 0.04 * heave, 3)]
        p["head_roll"] = round(5 * math.sin(k * 0.5 + off * 6), 2)
        p["blink"] = D.blink(g, [1274 + int(off * 10), 1290])
        p["light25"] = -1; p["rim25"] = 0.6
        return p

    def setup(self, gs):
        for g in gs:
            cam, lens = self.cam_of(g)
            per = {}
            for n, m, y, off in CREW:
                x = 2.9 + 0.12 * math.sin(((g - G0) / 7.0 + off) * 2 * math.pi)       # each heave nudges them toward the hull
                per[n] = dict(feet=Vector((x, y, F.gh(x, y))), pose=self.crew_pose(m, g, off), flip=True)
            self.key_frame(g, cam, lens, per, focus=Vector((2.9, -48.0, 2.0)))
        self.pose_frames(gs)

    def on_frame(self, f):
        D.Rig.on_frame(self, f)
        for o, (g0, y, side) in zip(self.sp, SPLATS):
            t = f - g0
            if 0 <= t < 14:
                u = t / 13.0
                x = 1.4 + side * 0.5 + 1.2 * u; z = 0.2 + 4.2 * u * (1 - u) * 1.6
                o.location = (x, y + side * 0.8 * u, F.gh(x, y) + z); r = 0.30 * (1 - 0.4 * u)
                o.scale = (r, r, r * 0.8)
            else:
                o.location = (0, 0, -50)


if __name__ == "__main__":
    D.cli(Take, G0, G1)
