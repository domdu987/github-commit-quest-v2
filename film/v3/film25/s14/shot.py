#!/usr/bin/env python3
"""s14 -- row 14 EXPLAINER "รถเหล็ก ที่ลุยข้ามไปได้" (g 353-395), FACTORY fac_chart, Look A.  Top-down-ish close INSERT, no face: a warm wooden table under the warm lamp, a pale paper plan sheet on it,
the MODEL TRENCH groove across it; the engineer's hand (rolled cream sleeve entering from the frame edge, pale skin) pushes the model Mark I: it climbs the near lip, bridges the groove and
comes down the far side (factory.set_model_tank u 0.05 -> 0.95, tracks scroll, the hook keeps the tracks on the table / groove profile).  FOLLOW the model, slight ease-in at the end.
   python3 shot.py probe|draft|final <gspec>   post: python3 ../s21/post_d.py . <gspec>"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "s21"))
import d25 as D
C, F, bpy = D.C, D.F, D.bpy
from mathutils import Vector
import factory as FA
G0, G1 = 353, 396


class Take(D.Rig):
    SHADE = False

    def __init__(self, work):
        D.Rig.__init__(self, "fac_chart", work, fstop=None, sun_e=5.0, sky_k=1.0, sun_left=30.0, sun_el=40.0, sun_col=(1.0, 0.9, 0.74), ev=-1.0)
        ch = F.S["chart"]; self.o = ch["o"]; self.top = ch["top"]
        # warm paper plan instead of the green baize inset
        paper = bpy.data.materials.new("paper"); paper.use_nodes = True
        b = paper.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.16, 0.26, 0.42, 1); b.inputs["Roughness"].default_value = 0.9
        oak = D.plate_material('oak', (0.50, 0.28, 0.10), seam=0.30, scale=(1.4, 0.5))
        for ob in bpy.data.objects:
            if ob.type == "MESH":
                for s in ob.material_slots:
                    if s.material is not None and "baize" in s.material.name:
                        s.material = paper
                    elif s.material is not None and "table_wood" in s.material.name:
                        s.material = oak
        # the hand: rolled sleeve (cream) + forearm + hand (pale skin) built from primitives
        def prim(kind, loc, sc, mat, rot=(0, 0, 0)):
            if kind == "cyl": bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=1, vertices=20, location=loc)
            else: bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=20, ring_count=12, location=loc)
            o = bpy.context.active_object; o.scale = sc; o.rotation_euler = rot; o.data.materials.append(mat)
            for p in o.data.polygons: p.use_smooth = True
            o.parent = self.hand; return o
        def mat(name, col, rough=0.7):
            m = bpy.data.materials.new(name); m.use_nodes = True; bb = m.node_tree.nodes["Principled BSDF"]; bb.inputs["Base Color"].default_value = (*col, 1); bb.inputs["Roughness"].default_value = rough; return m
        self.hand = bpy.data.objects.new("hand", None); bpy.context.scene.collection.objects.link(self.hand)
        sleeve, skin = mat("sleeve", (0.50, 0.42, 0.28)), mat("skin", (0.42, 0.24, 0.17), 0.55)
        # hand frame: +y is the forearm direction toward the camera side (-y world) ; origin at the fingertips
        prim("cyl", (0, -1.25, 0.16), (0.17, 0.17, 1.5), skin, rot=(math.pi / 2, 0, 0))          # forearm (bare, rolled sleeve)
        prim("cyl", (0, -3.3, 0.22), (0.25, 0.25, 1.4), sleeve, rot=(math.pi / 2, 0, 0))        # rolled sleeve + cuff
        prim("sph", (0, -0.06, 0.15), (0.20, 0.30, 0.13), skin)                                   # palm / fingers pad
        for k in (-1, 0, 1, 2):
            prim("sph", (0.07 * (k - 0.5), 0.17, 0.11), (0.045, 0.16, 0.07), skin)                # fingers touching the hull
        self.hand.scale = (1, 1, 1)
        bpy.ops.object.light_add(type='AREA', location=(self.o[0], self.o[1] - 1.0, self.top + 5.0)); L = bpy.context.active_object
        L.data.energy = 500.0; L.data.color = (1.0, 0.72, 0.42); L.data.size = 4.0; L.rotation_euler = (0, 0, 0)

    def u_of(self, g):
        k = (g - G0) / float(G1 - 1 - G0)
        return 0.04 + 0.92 * (0.30 * k + 0.70 * (1 - (1 - k) ** 2.2))                              # eased: fast start, slow landing on the far side

    def cam_of(self, g):
        set_x = self.model_x(g)
        k = (g - G0) / float(G1 - 1 - G0)
        loc = Vector((set_x - 0.2, self.o[1] - 1.9, self.top + 4.2))
        look = Vector((set_x + 0.15 + 0.2 * k, self.o[1] + 0.1, self.top + 0.1))
        return (loc, look), 30.0

    def model_x(self, g):
        FA.set_model_tank(self.u_of(g)); bpy.context.view_layer.update()
        return F.S["chart"]["H"].root.location.x

    def setup(self, gs):
        for g in gs:
            cam, lens = self.cam_of(g)
            self.key_frame(g, cam, lens, {})
        self.pose_frames(gs)

    def on_frame(self, f):
        D.Rig.on_frame(self, f)
        FA.set_model_tank(self.u_of(f)); bpy.context.view_layer.update()
        H = F.S["chart"]["H"]; r = H.root.location
        self.hand.location = Vector((r.x - 0.25, self.o[1] - 0.52, self.top + 0.02)); self.hand.rotation_euler = (0, 0, 0)


if __name__ == "__main__":
    D.cli(Take, G0, G1)
