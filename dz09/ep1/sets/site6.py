"""site6.py -- SCENE 06's building site (set SITE, built with RIV in the same frame: see riv.py).  The lot east of the
pier lane: a corrugated site hoarding (faded blue / green, rust, no lettering) round three sides with ONE panel bent
open on the street side (the gap, x 26 .. 28.6), a bare two-storey concrete frame (columns, two slabs, rebar stubs on
top), scaffold tubes on its street face with a blue tarp that flaps (a pure function of the frame), a dusty floor slab
with puddles, rubble, cement bags, rebar bundles, a ladder, a wheelbarrow and formwork.  No light of its own: the
river side is open (cool spill from the water and the far bank), a sodium shaft comes in through the gap from the
street lamp opposite (riv lamp 1 at x 30), a little sodium over the lane-side hoarding.  Rain falls outside (a
curtain card just outside the gap, seen through it); none inside under the slab.

    S = site6.build(A)                      after riv.build()
    site6.frame(g)                          the tarp and the rain curtain (pure functions of the stage frame g)
    site6.lights(river=1, gap=1, lane=1)    the site's three spills (W scale), set explicitly in every shot
Local coordinates as riv.py (x east, y north, z up from the old city ground; the floor is ZF + 0.12).
    columns   x 24, 31, 38, 45, 52  by  y 6, 14, 22, 30, 38   (0.7 D square)
    slabs     z ZF + 6.0 and ZF + 12.0 (0.45 thick), x 21.5 .. 53.6, y 3.4 .. 40.6
    gap       street side, x 26 .. 28.6 (the bent panel hinges at x 26 and stands open into the lot)
"""
import math, random
import bpy
from mathutils import Vector
import core as K
from core import kit, X
import riv
from riv import L, local, uvbox, quad, box, cyl, ZF, ZS

C = "EP1_SITE"
FLOOR = ZF + 0.12
COLS_X = (24.0, 31.0, 38.0, 45.0, 52.0)
COLS_Y = (6.0, 14.0, 22.0, 30.0, 38.0)
SLAB_Z = (6.0, 12.0)
GAP = (26.0, 28.6)
HOARD_H = 4.2
RIVER_W = 900.0                                             # the river side's cool spill (area light, W)
GAP_W = 9000.0                                              # the sodium shaft through the gap (spot at the street lamp)
LANE_SPILL_W = 260.0
TARP = dict(x0=33.0, x1=41.0, z0=ZF + 6.6, z1=ZF + 11.4, y=2.7, nx=16, nz=10)
_S = {}


def _hoard_tex():
    """corrugated site hoarding: 8 panels of 1 D, faded paint in three tones, seams, rust from the foot and the top
    rail.  No lettering."""
    def fn(d, im):
        W, H = im.size
        g = random.Random(4207)
        pw = W // 8
        tones = ((70, 104, 128), (62, 112, 96), (84, 116, 138), (96, 118, 108))
        for k in range(8):
            base = g.choice(tones)
            f = g.uniform(0.75, 1.05)
            col = tuple(int(v * f) for v in base)
            d.rectangle((k * pw, 0, (k + 1) * pw, H), fill=col + (255,))
            for x in range(k * pw, (k + 1) * pw, 8):                # the corrugation: light / dark ribs
                d.line((x, 0, x, H), fill=tuple(int(v * 1.18) for v in col) + (255,), width=2)
                d.line((x + 4, 0, x + 4, H), fill=tuple(int(v * 0.70) for v in col) + (255,), width=2)
            d.line((k * pw, 0, k * pw, H), fill=(30, 32, 34, 255), width=3)
            for i in range(g.randrange(6, 14)):                     # rust runs from the foot and from the top rail
                x = g.randrange(k * pw, (k + 1) * pw); ln = g.randrange(20, 160)
                d.line((x, H - ln, x, H), fill=(120 + g.randrange(40), 64, 30, 255), width=g.choice((2, 3, 4)))
                x = g.randrange(k * pw, (k + 1) * pw); ln = g.randrange(10, 90)
                d.line((x, 0, x, ln), fill=(110 + g.randrange(40), 60, 28, 255), width=g.choice((2, 3)))
            d.rectangle((k * pw, H - 18, (k + 1) * pw, H), fill=(54, 46, 38, 255))   # mud splash at the foot
    return K.draw_tex("site_hoard", (1024, 512), fn)


def _hoard_mat():
    m = bpy.data.materials.get("ep1_site_hoard")
    if m: return m
    mb = K.MB("ep1_site_hoard")
    uv = mb.n("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    sc = mb.n("ShaderNodeMapping", Scale=(1.0 / 8.0, 1.0 / HOARD_H, 1.0)); mb.l(uv.outputs[0], sc.inputs[0])
    t = mb.tex(_hoard_tex(), sc.outputs[0], ext="REPEAT")
    sep = mb.n("ShaderNodeSeparateXYZ"); mb.l(uv.outputs[0], sep.inputs[0])
    rib = mb.math("SINE", mb.math("MULTIPLY", sep.outputs["X"], 2 * math.pi * 8.0))       # 8 ribs per D
    nrm = kit.bump_node(mb, rib, 0.5, 0.02)
    b = mb.principled(t.outputs["Color"], 0.55, 0.35, 0.3, coat_rough=0.1, normal=nrm)
    return mb.out(b)


def _floor_mat():
    """dusty slab: pale grey-brown, dark damp blotches, roughness 0.9 (dry under the slab)."""
    m = bpy.data.materials.get("ep1_site_floor")
    if m: return m
    mb = K.MB("ep1_site_floor")
    tc = mb.n("ShaderNodeTexCoord")
    nz = mb.n("ShaderNodeTexNoise", Scale=0.35, Detail=5.0, Roughness=0.6); mb.l(tc.outputs["Object"], nz.inputs["Vector"])
    nz2 = mb.n("ShaderNodeTexNoise", Scale=9.0, Detail=3.0); mb.l(tc.outputs["Object"], nz2.inputs["Vector"])
    damp = mb.math("MULTIPLY", mb.math("SUBTRACT", nz.outputs["Fac"], 0.52, True), 3.0, True)
    col = mb.mix(damp, kit.hexlin("#8a8378"), kit.hexlin("#4a463f"))
    col = mb.mix(mb.math("MULTIPLY", nz2.outputs["Fac"], 0.3), col, kit.hexlin("#a09888"))
    r = mb.math("SUBTRACT", 0.92, mb.math("MULTIPLY", damp, 0.35))
    nrm = kit.bump_node(mb, nz2.outputs["Fac"], 0.25, 0.01)
    return mb.out(mb.principled(col, r, normal=nrm))


def build(A=None):
    c = K.coll(C)
    rng = random.Random(4207)
    P = []; add = P.append
    lights = {}
    conc = X.m_concrete("ep1_site_conc", "#8e8a82", 0.8)
    floor = _floor_mat()
    hoard = _hoard_mat()
    steel = X.m_steel("ep1_site_tube", "#6a6e72", 0.42)
    rebar = K.simple("site_rebar", "#5a3a28", 0.7, 0.4)
    # ---- the floor slab (dusty, dry) with an apron to the hoarding
    add(uvbox("site_floor", 20.0, 54.0, 0.0, 46.0, ZF - 0.02, FLOOR, floor, c, 1.0, idx=4))
    # ---- hoarding: street side (two runs either side of the gap), the lane side, the east side; the river side open
    def run(name, a, b, along):
        if along == "x":
            ob = uvbox(name, a, b, -0.06, 0.06, ZF, ZF + HOARD_H, hoard, c, 1.0)
        else:
            ob = uvbox(name, along - 0.06, along + 0.06, a, b, ZF, ZF + HOARD_H, hoard, c, 1.0)
        add(ob); return ob
    run("site_hoard_s0", 20.0, GAP[0], "x")
    run("site_hoard_s1", GAP[1], 54.0, "x")
    run("site_hoard_w", 0.0, 44.0, 20.0)
    run("site_hoard_e", 0.0, 44.0, 54.0)
    for x in list(range(20, 55, 3)) + [GAP[0], GAP[1]]:                  # the frame behind the sheets: posts and two rails
        if GAP[0] < x < GAP[1]: continue
        add(box("site_hpost", (0.12, 0.12, HOARD_H + 0.2), (x, 0.2, ZF + (HOARD_H + 0.2) / 2), steel, c))
    for z in (0.9, HOARD_H - 0.4):
        add(box("site_hrail_a", (GAP[0] - 20.0, 0.08, 0.08), ((20.0 + GAP[0]) / 2, 0.2, ZF + z), steel, c))
        add(box("site_hrail_b", (54.0 - GAP[1], 0.08, 0.08), ((54.0 + GAP[1]) / 2, 0.2, ZF + z), steel, c))
    # the bent panel: hinged on its west edge (x 26), swung 38 degrees into the lot, its free corner bent further
    pw = GAP[1] - GAP[0]
    ang = math.radians(38.0)
    verts = []
    for j in range(3):                                                 # three columns of vertices: hinge, middle, free edge
        u = pw * j / 2.0
        bend = ang + (math.radians(16.0) if j == 2 else 0.0)
        for zz in (0.0, HOARD_H * 0.5, HOARD_H):
            twist = math.radians(10.0) * (1.0 - zz / HOARD_H) if j == 2 else 0.0
            a2 = bend + twist
            verts.append(L(GAP[0] + u * math.cos(a2), u * math.sin(a2) + 0.06, ZF + zz))
    faces = [(0, 3, 4, 1), (1, 4, 5, 2), (3, 6, 7, 4), (4, 7, 8, 5)]
    uvs = [[(0, 0), (pw / 2, 0), (pw / 2, HOARD_H / 2), (0, HOARD_H / 2)], [(0, HOARD_H / 2), (pw / 2, HOARD_H / 2), (pw / 2, HOARD_H), (0, HOARD_H)],
           [(pw / 2, 0), (pw, 0), (pw, HOARD_H / 2), (pw / 2, HOARD_H / 2)], [(pw / 2, HOARD_H / 2), (pw, HOARD_H / 2), (pw, HOARD_H), (pw / 2, HOARD_H)]]
    bp = kit.mesh_obj("site_bent_panel", verts, faces, c, uvs=uvs, mat=hoard); bp.pass_index = 4; add(bp)
    sl = bp.modifiers.new("thick", "SOLIDIFY"); sl.thickness = 0.04
    # ---- the concrete frame: columns through both slabs, slabs with edge beams, rebar stubs on top
    for cx in COLS_X:
        for cy in COLS_Y:
            add(box("site_col", (0.7, 0.7, SLAB_Z[1] + 0.3), (cx, cy, ZF + (SLAB_Z[1] + 0.3) / 2), conc, c))
            for k in range(4):                                         # stubs: four bars out of the column head
                dx, dy = (0.2 if k % 2 else -0.2), (0.2 if k // 2 else -0.2)
                h = rng.uniform(0.9, 1.8)
                add(cyl("site_stub", 0.04, h, (cx + dx, cy + dy, ZF + SLAB_Z[1] + 0.3 + h / 2), rebar, c, segs=5))
    for z in SLAB_Z:
        add(uvbox("site_slab_%d" % int(z), 21.5, 53.6, 3.4, 40.6, ZF + z - 0.45, ZF + z, conc, c, 1.0))
        for (x0, x1, y0, y1) in ((21.5, 53.6, 3.4, 4.0), (21.5, 53.6, 40.0, 40.6), (21.5, 22.1, 3.4, 40.6), (53.0, 53.6, 3.4, 40.6)):
            add(uvbox("site_beam_%d" % int(z), x0, x1, y0, y1, ZF + z - 1.0, ZF + z - 0.45, conc, c, 1.0))
    # a stair void in the first slab with formwork props under it, a few props in the back bays
    wood = K.simple("site_ply", "#8a6a44", 0.8)
    for k in range(10):
        px, py = rng.uniform(40.5, 52.5), rng.uniform(31.5, 39.5)
        add(cyl("site_prop", 0.06, SLAB_Z[0] - 0.6, (px, py, FLOOR + (SLAB_Z[0] - 0.6) / 2), steel, c, segs=6))
    # ---- scaffold on the street face, above the hoarding: standards, ledgers, a few braces
    for x in (30.0, 33.0, 36.0, 39.0, 42.0, 45.0):
        add(cyl("site_std", 0.05, 13.5, (x, 2.6, ZF + 6.75), steel, c, segs=6))
    for z in (2.0, 4.0, 6.0, 8.0, 10.0, 12.0):
        add(box("site_ledger", (15.4, 0.08, 0.08), (37.5, 2.6, ZF + z), steel, c))
    for (xa, za, xb, zb) in ((30.0, 4.0, 36.0, 10.0), (36.0, 4.0, 42.0, 10.0), (42.0, 6.0, 45.0, 12.0)):
        add(K.tube("site_brace", [L(xa, 2.55, ZF + za), L(xb, 2.55, ZF + zb)], 0.04, steel, c=c))
    # ---- the blue tarp on the scaffold (vertices moved by frame())
    T = TARP
    vs = []; fs = []; uv = []
    for j in range(T["nz"] + 1):
        for i in range(T["nx"] + 1):
            vs.append(L(T["x0"] + (T["x1"] - T["x0"]) * i / T["nx"], T["y"], T["z0"] + (T["z1"] - T["z0"]) * j / T["nz"]))
    for j in range(T["nz"]):
        for i in range(T["nx"]):
            a = j * (T["nx"] + 1) + i
            fs.append((a, a + 1, a + T["nx"] + 2, a + T["nx"] + 1))
            uv.append([(i / T["nx"], j / T["nz"]), ((i + 1) / T["nx"], j / T["nz"]), ((i + 1) / T["nx"], (j + 1) / T["nz"]), (i / T["nx"], (j + 1) / T["nz"])])
    tm = K.simple("site_tarp", "#2a5a9a", 0.55)
    tarp = kit.mesh_obj("site_tarp", vs, fs, c, uvs=uv, mat=tm, smooth=True); tarp.pass_index = 4; add(tarp)
    _S["tarp"] = tarp; _S["tarp0"] = [Vector(v) for v in vs]
    # ---- clutter on the floor
    bagm = K.simple("site_cement", "#c8c0a8", 0.9)
    for k in range(7):
        add(box("site_bag_%d" % k, (1.0, 0.6, 0.25), (rng.uniform(42, 50), rng.uniform(8, 12), FLOOR + 0.125 + 0.25 * (k % 3)), bagm, c, rot=(0, 0, rng.uniform(-0.3, 0.3))))
    for k in range(3):
        bars = [cyl("site_rebar_b", 0.035, 9.0, (rng.uniform(33, 37), 30.5 + k * 0.4 + rng.uniform(-0.1, 0.1), FLOOR + 0.05 + 0.06 * (i % 3)), rebar, c,
                    rot=(0, math.pi / 2, rng.uniform(-0.05, 0.05)), segs=5) for i in range(6)]
        add(kit.join(bars, "site_rebar_bundle_%d" % k))
    for k in range(5):                                                 # formwork stacks (ply sheets)
        add(box("site_ply_%d" % k, (2.4, 1.2, 0.04 * rng.randrange(4, 12)), (rng.uniform(46, 51), rng.uniform(16, 26), FLOOR + 0.12), wood, c, rot=(0, 0, rng.uniform(-0.2, 0.2))))
    rub = K.simple("site_rubble", "#6e6a62", 0.95)
    for k in range(40):                                                # broken block and rubble heaps against the lane side
        px, py = rng.uniform(21.2, 23.2) if k < 24 else rng.uniform(24, 52), rng.uniform(16, 44) if k < 24 else rng.uniform(42, 45.5)
        s = rng.uniform(0.15, 0.5)
        add(box("site_rub_%d" % k, (s, s * rng.uniform(0.6, 1.4), s * 0.6), (px, py, FLOOR + s * 0.3), rub, c, rot=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(0, 3))))
    # a ladder against a column, a wheelbarrow
    for sx in (-0.3, 0.3):
        add(K.tube("site_ladder_rail", [L(44.6 + sx, 21.2, FLOOR), L(44.6 + sx, 21.62, FLOOR + 5.6)], 0.04, wood, c=c))
    for k in range(9):
        z = 0.5 + k * 0.6; yy = 21.2 + 0.42 * z / 5.6
        add(box("site_rung", (0.62, 0.05, 0.05), (44.6, yy, FLOOR + z), wood, c))
    wb = K.simple("site_barrow", "#3a6a3a", 0.5, 0.4)
    add(box("site_barrow_tray", (1.0, 1.5, 0.45), (36.0, 18.0, FLOOR + 0.7), wb, c, rot=(math.radians(-8), 0, 0.5), bevel=0.06))
    add(cyl("site_barrow_wheel", 0.24, 0.12, (36.5, 17.2, FLOOR + 0.24), K.simple("site_tyre", "#151515", 0.8), c, rot=(0, math.pi / 2, 0.5), segs=12))
    # ---- puddles on the open parts and under the gap (rain blown in), the river-side apron is wet
    for k, (px, py, w, l) in enumerate(((27.5, 1.6, 2.6, 1.4), (34.0, 43.0, 4.0, 2.0), (46.0, 44.0, 3.0, 1.6), (25.0, 9.0, 1.8, 1.0), (40.0, 26.0, 1.6, 1.0))):
        add(K.puddle("site_puddle_%d" % k, L(px, py, FLOOR + 0.012), w, l, rng.uniform(0, 3), c=c))
    # ---- rain outside the gap: a curtain card just outside the street-side hoarding (seen through the gap)
    rm = K.alpha_card("site_rain", _rain_tex(), (0.70, 0.78, 1.0), strength=0.42, alpha_mul=0.38)
    rc = kit.mesh_obj("site_rain_curtain", [L(20.0, -1.4, ZS), L(36.0, -1.4, ZS), L(36.0, -1.4, ZS + 12.0), L(20.0, -1.4, ZS + 12.0)],
                      [(0, 1, 2, 3)], c, uvs=[[(0, 0), (16.0 / 14.0, 0), (16.0 / 14.0, 12.0 / 28.0), (0, 12.0 / 28.0)]], mat=rm)
    rc.visible_shadow = False; rc.pass_index = 4; add(rc)
    _S["rain_mat"] = rm
    # ---- lights: the river side's cool spill (area, facing south into the hall), the sodium shaft through the gap,
    # a little sodium over the lane-side hoarding
    ld = bpy.data.lights.new("site_river", "AREA"); ld.shape = "RECTANGLE"; ld.size = 30.0; ld.size_y = 8.0
    ld.energy = RIVER_W; ld.color = (0.55, 0.66, 1.0)
    ob = bpy.data.objects.new("site_river", ld); K.lights_coll().objects.link(ob)
    ob.location = L(37.5, 47.5, ZF + 5.0); ob.rotation_euler = (math.radians(90.0), 0.0, math.radians(180.0))   # -Z of the light points -y (south)
    ob.visible_glossy = False
    lights["site_river"] = ob
    gp = L(30.0, -16.0, ZF + 12.4)
    lights["site_gap"] = K.spot("site_gap", gp, L(27.6, 4.0, FLOOR), GAP_W, riv.SODIUM, 16.0, 0.5, 0.12)
    lights["site_lane"] = K.point("site_lane", L(19.0, 18.0, ZF + 6.8), LANE_SPILL_W, riv.SODIUM, 0.6, glossy=False)
    anchors = dict(
        floor=FLOOR + riv.O.z, gap=L(27.3, 0.0, FLOOR), gap_in=L(27.6, 2.4, FLOOR), gap_out=L(27.0, -1.6, ZF),
        cols=[L(x, y, FLOOR) for x in COLS_X for y in COLS_Y],
        # the four inside (S146 - S159): Tos at column (31, 6) east face; Praew, James in front of him; Kong apart west
        tos=L(31.75, 6.6, FLOOR), praew=L(32.6, 8.2, FLOOR), james=L(34.3, 9.4, FLOOR), kong=L(28.4, 9.2, FLOOR),
        cutter_col=L(24.0, 6.0, FLOOR), drops=L(31.5, 7.6, FLOOR + 0.005))
    S = dict(parts=P, lights=lights, anchors=anchors)
    K.REG["site"] = S; _S["S"] = S
    return S


def _rain_tex():
    def fn(d, im):
        g = random.Random(11)
        W, H = im.size
        for i in range(150):
            x = g.randrange(W); y = g.randrange(H); ln = g.randrange(30, 120); a = g.randrange(50, 190)
            d.line((x, y, x, y + ln), fill=(205, 220, 255, a), width=1 if g.random() < 0.8 else 2)
            if y + ln > H: d.line((x, 0, x, y + ln - H), fill=(205, 220, 255, a), width=1)
    return K.draw_tex("und_rain2", (512, 1024), fn)


def frame(g):
    """the tarp's flap (two travelling waves, strongest at the free bottom edge) and the rain's fall; pure functions of g."""
    t = g / 24.0
    tarp = _S.get("tarp")
    if tarp is not None:
        T = TARP; v0 = _S["tarp0"]; me = tarp.data
        for j in range(T["nz"] + 1):
            free = 1.0 - j / T["nz"]                                   # tied along the top ledger, free at the bottom
            for i in range(T["nx"] + 1):
                k = j * (T["nx"] + 1) + i
                xi = i / T["nx"]
                w = 0.55 * free * math.sin(2 * math.pi * (0.9 * t - 1.3 * xi) + 0.8 * free) + 0.18 * free * math.sin(2 * math.pi * (2.3 * t + 0.7 * xi))
                me.vertices[k].co = v0[k] + Vector((0.0, -w, 0.12 * free * math.sin(2 * math.pi * (1.1 * t + xi))))
        me.update()
    rm = _S.get("rain_mat")
    if rm is not None:
        mp = rm.node_tree.nodes.get("MAP")
        if mp: mp.inputs[1].default_value[1] = g * 0.115


def lights(river=1.0, gap=1.0, lane=1.0):
    for nm, w0, gn in (("site_river", RIVER_W, river), ("site_gap", GAP_W, gap), ("site_lane", LANE_SPILL_W, lane)):
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.type != "LIGHT": continue
        ob.data.energy = w0 * max(gn, 0.0); ob.hide_render = gn <= 0
