"""hook3d/props3d.py -- 3D versions, in the cast's toon style (flat two-tone shader + ink shell), of the hook props that were
2D cards or box stand-ins in the puppet film:

  radio   S01  the rescue handset held up in a gloved hand, orange sleeve; display + LED are emissive (same sizes as the card)
  phone   S11 / S16  the POV phone in Kong's glove; the screen is the puppet film's own PNG (v10/film/tex/screen_*.png: read only)
  sparks  S08  hot streaks from the cutter's jaws (emissive)

Built in model metres under an empty root scaled by the cast's scale (so the ink line matches the figures'). No new text.
"""
import os, math
import numpy as np
import bpy
from mathutils import Vector, Matrix
import toon3d as T3, t3_geom as G
import stage3 as S3

lin = T3.lin
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SCREENS = {k: os.path.join(PROJ, "v10", "film", "tex", "screen_%s.png" % k) for k in ("missed", "ended", "off", "incoming")}


def _hull(ob, root, coll):
    h = bpy.data.objects.new(ob.name + "_ink", ob.data); coll.objects.link(h); h.parent = root
    gn = h.modifiers.new("outline", "NODES"); gn.node_group = T3.outline_group()
    h.visible_shadow = False; h.visible_diffuse = False; h.visible_glossy = False; h.visible_transmission = False; h.visible_volume_scatter = False
    return h


def _quad(name, w, h, mat, coll, root, loc, normal="-Y"):
    me = bpy.data.meshes.new(name)
    if normal == "-Y": vs = [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]
    else: vs = [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); coll.objects.link(ob); ob.parent = root; ob.location = loc
    ob.visible_shadow = False; ob["no_set"] = 1
    return ob


class Prop:
    def __init__(self, name, root, objs, radius):
        self.name = name; self.root = root; self.objs = objs; self.radius = radius; self.on = False

    def show(self, on=True):
        self.on = bool(on)
        for o in self.objs: o.hide_render = not on

    def put(self, loc, rot=None, scale=None):
        self.root.location = loc
        if rot is not None: self.root.rotation_euler = rot
        if scale is not None: self.root.scale = (scale,) * 3


def _root(name, coll):
    r = bpy.data.objects.new(name, None); coll.objects.link(r); r.rotation_mode = "XYZ"; return r


def build_radio(F, coll):
    """body 0.133 x 0.281 m (x SC = the puppet card's 0.21 x 0.45 stage units), base at the origin, front = -Y."""
    Fm = T3.mat_flat(); root = _root("hk_radio_root", coll)
    BODY, HI, ORG, GL, GLD, DISP = lin((69, 72, 83)), lin((102, 107, 122)), T3.C_ORANGE, T3.C_GEAR, T3.C_DARK, lin((10, 22, 38))
    B = G.MeshBuilder("hk_radio")
    # forearm in the orange long sleeve (down and away to the lower right, out of frame), glove cuff, palm behind the handset
    B.add(G.sweep([(0.035, 0.050, 0.0), (0.20, 0.13, -0.30), (0.40, 0.20, -0.72)], 0.060, 0.060, up=G.Y3, n=18, m=3), Fm, ORG)
    B.add(G.sweep([(0.020, 0.046, 0.040), (0.062, 0.066, -0.055)], 0.066, 0.066, up=G.Y3, n=18, m=2), Fm, GLD)
    B.add(G.sellipsoid((0.008, 0.046, 0.085), (0.088, 0.040, 0.095), n=24, k=12, p=2.6, q=2.6), Fm, GL)
    # handset
    B.add(G.sellipsoid((0.0, 0.0, 0.1405), (0.0665, 0.036, 0.1405), n=28, k=14, p=6.0, q=6.0), Fm, BODY)
    B.add(G.sellipsoid((0.0, 0.0, 0.237), (0.069, 0.0385, 0.015), n=28, k=8, p=6.0, q=4.0), Fm, ORG, ow=0.5)
    B.add(G.sellipsoid((0.0, -0.0345, 0.195), (0.043, 0.0035, 0.025), n=16, k=6, p=6.0, q=5.0), Fm, DISP, ow=0.4)
    B.add(G.sellipsoid((-0.052, -0.030, 0.14), (0.007, 0.006, 0.125), n=10, k=8, p=3.0, q=3.0), Fm, HI, ow=0.0)
    for i in range(3):
        B.add(G.sellipsoid((0.020, -0.0355, 0.150 - i * 0.0135), (0.028, 0.003, 0.0032), n=10, k=4, p=4.0, q=3.0), Fm, T3.C_DARK, ow=0.0)
    B.add(G.sweep([(-0.039, 0.0, 0.272), (-0.039, 0.0, 0.515)], 0.0115, 0.0115, up=G.Y3, n=12, m=2), Fm, HI)
    B.add(G.sweep([(0.036, 0.0, 0.275), (0.036, 0.0, 0.312)], 0.017, 0.017, up=G.Y3, n=12, p=3.0, m=2), Fm, HI, ow=0.6)
    # four fingers round the handset's left side onto the front, the thumb up its right edge
    for i in range(4):
        z = 0.128 - i * 0.0335; x1 = (-0.006, 0.002, -0.002, -0.016)[i]
        B.add(G.sweep(G.bezier2((-0.050, 0.046, z), (-0.105, -0.004, z), (x1 - 0.02, -0.046, z + 0.002), 8), 0.0158, 0.0158, up=G.Z3, n=12, m=3), Fm, GL, ow=0.8)
    B.add(G.sweep(G.bezier2((0.060, 0.040, 0.070), (0.092, 0.000, 0.100), (0.074, -0.030, 0.158), 8), 0.0195, 0.0195, up=G.Y3, n=12, m=3), Fm, GL, ow=0.8)
    ob = B.build(coll); ob.parent = root; hull = _hull(ob, root, coll)
    disp = S3._emit("hk_radio_disp", (0.10, 0.45, 1.0), 2.2); led = S3._emit("hk_radio_led", (1.0, 0.07, 0.03), 2.0)
    o1 = _quad("hk_radio_display", 0.074, 0.039, disp, coll, root, (0.0, -0.0385, 0.195))
    o2 = _quad("hk_radio_ledbox", 0.018, 0.013, led, coll, root, (0.040, -0.0368, 0.2575))
    root.scale = (S3.SC,) * 3
    p = Prop("radio", root, [ob, hull, o1, o2], 1.3); p.disp = disp; p.led = led
    return p


def build_phone(F, coll):
    """the POV phone: 0.29 x 0.54 m slab (x SC x 1.3 = the puppet prop's 0.60 x 1.12 stage units in S11), lying in XY, screen +Z,
    top = +Y; Kong's glove under and round it, his bare forearm leaving toward the lens' bottom edge."""
    Fm = T3.mat_flat(); root = _root("hk_phone_root", coll)
    B = G.MeshBuilder("hk_phone")
    B.add(G.sellipsoid((0.0, 0.0, 0.0), (0.145, 0.270, 0.016), n=28, k=10, p=7.0, q=4.0), Fm, T3.C_DARK)
    GL = T3.C_GEAR
    B.add(G.sellipsoid((0.025, -0.215, -0.078), (0.190, 0.165, 0.072), n=24, k=12, p=2.8, q=2.6), Fm, GL)                     # palm
    B.add(G.sweep(G.bezier2((0.165, -0.260, -0.030), (0.205, -0.110, 0.030), (0.118, -0.020, 0.034), 8), 0.046, 0.040, up=G.Z3, n=14, m=3), Fm, GL, ow=0.8)   # thumb over the right edge
    for i in range(3):                                                                                                 # three fingertips on the left edge
        B.add(G.sellipsoid((-0.158, -0.010 + i * 0.105, 0.004), (0.046, 0.050, 0.040), n=14, k=8, p=2.4, q=2.4), Fm, GL, ow=0.8)
    B.add(G.sweep([(0.030, -0.33, -0.10), (0.050, -0.46, -0.13)], 0.070, 0.062, up=G.Z3, n=16, m=2), Fm, T3.C_DARK)       # glove cuff
    B.add(G.sweep([(0.050, -0.44, -0.125), (0.090, -1.30, -0.36)], 0.036, 0.036, up=G.Z3, n=14, m=2), Fm, T3.C_HEAD)      # bare forearm (the short-sleeve design)
    ob = B.build(coll); ob.parent = root; hull = _hull(ob, root, coll)
    mat = S3._emit_img("hk_phone_screen", SCREENS["missed"], 1.5)
    scr = _quad("hk_phone_screen", 0.264, 0.504, mat, coll, root, (0.0, 0.0, 0.0172), normal="+Z")
    root.scale = (S3.SC,) * 3
    p = Prop("phone", root, [ob, hull, scr], 2.6); p.mat = mat
    def screen(state, strength=1.5):
        nt = mat.node_tree
        img = bpy.data.images.load(SCREENS[state], check_existing=True)
        for nd in nt.nodes:
            if nd.type == "TEX_IMAGE": nd.image = img
        nt.nodes["Emission"].inputs["Strength"].default_value = strength
    p.screen = screen
    return p


def build_sparks(F, coll, n=18):
    root = _root("hk_sparks_root", coll); sm = S3._emit("hk_spark", (1.0, 0.62, 0.22), 40.0); objs = []
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=1.0, subdivisions=1)
        o = bpy.context.active_object; o.name = "hk_spark%d" % i; o.data.materials.append(sm); o.visible_shadow = False; o["no_set"] = 1
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o); objs.append(o)
    p = Prop("sparks", root, objs, 1.2)

    def at(pt, g, amount=1.0, away=None):
        """deterministic burst at world point pt for film frame g (v10/film/stage.Stage.sparks_at)."""
        import common as C
        pt = Vector(pt); away = Vector(away) if away is not None else F.right
        root.location = pt
        k = int(round(len(objs) * max(0.0, min(1.0, amount)))); p.on = k > 0
        for i, o in enumerate(objs):
            if i >= k: o.hide_render = True; continue
            life = 5 + int(4 * C.hash01(i, 1)); birth = g - ((g + i * 3) % life); age = (g - birth) / 24.0
            h1, h2, h3 = C.hash01(i, birth, 2), C.hash01(i, birth, 3), C.hash01(i, birth, 4)
            v = away * (1.6 + 2.6 * h1) + F.fwd * (h2 - 0.5) * 3.0 + Vector((0, 0, 0.8 + 2.4 * h3))
            pos = pt + v * age + Vector((0, 0, -9.0 * age * age)); vel = v + Vector((0, 0, -18.0 * age))
            o.hide_render = pos.z < 0.02; o.location = pos; o.rotation_euler = vel.to_track_quat("Z", "Y").to_euler()
            kk = 1.0 - age * 24.0 / life; o.scale = (0.012, 0.012, 0.03 + 0.10 * kk)
    p.at = at
    return p


def build_cabin_shade(F, coll):
    """a clear dark filter box round the driver's seat (cast pass only): a figure INSIDE the unlit car is seen at `tint` x its
    toon colours (the toon shader's shade tone is an emission, it does not know that the cabin is dark)."""
    m = bpy.data.materials.new("hk_cabin_shade"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); t = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(t.outputs[0], o.inputs[0])
    t.inputs["Color"].default_value = (0.20, 0.25, 0.40, 1.0)
    c = Vector((F.seat.x, F.seat.y, 0.0)) + F.fwd * 0.10; hf, hr = 1.35, 0.78; z0, z1 = 0.55, 2.60
    vs = [tuple(c + F.fwd * (sf * hf) + F.right * (sr * hr) + Vector((0, 0, z))) for z in (z0, z1) for sf, sr in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fs = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me = bpy.data.meshes.new("hk_cabin_shade"); me.from_pydata(vs, [], fs); me.materials.append(m)
    ob = bpy.data.objects.new("hk_cabin_shade", me); coll.objects.link(ob); ob["no_set"] = 1
    ob.visible_shadow = False; ob.visible_diffuse = False; ob.visible_glossy = False
    p = Prop("cabin_shade", ob, [ob], 0.1); p.mat = m
    return p


def build(F):
    coll = bpy.data.collections.get("HOOK3D_PROPS") or bpy.data.collections.new("HOOK3D_PROPS")
    if coll.name not in F.sc.collection.children: F.sc.collection.children.link(coll)
    props = dict(radio=build_radio(F, coll), phone=build_phone(F, coll), sparks=build_sparks(F, coll))
    for nm in ("hk_radio_disp", "hk_radio_led", "hk_phone_screen", "hk_spark"):      # glow only: they do not light the toon surfaces (no sampling noise)
        m = bpy.data.materials.get(nm)
        if m is not None:
            try: m.cycles.emission_sampling = "NONE"
            except Exception: pass
    for p in props.values():
        for o in p.objs:
            if o.get("no_set"): o.visible_diffuse = False; o.visible_glossy = False
    for p in props.values(): p.show(False)
    F.cabin_shade = build_cabin_shade(F, coll); F.cabin_shade.show(False)
    return props
