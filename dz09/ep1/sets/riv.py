"""riv.py -- SCENE 06's riverside (set RIV): a riverside street at night, the hospital's frontage with the tall steel
sliding gate (chained and padlocked), the sodium-lit forecourt, the six-storey hospital block with lit windows and a
plain lit cross (drawn for this film: a green plus, no emblem, no lettering), the public pier lane beside it down to the
river, the river with the far bank's lights and their reflections, shophouses across the street, street lamps.
The building site on the other side of the pier lane is site6.py; sets6.py builds both on the hook Stage as ONE
location ("RIV", alias "SITE").

    R = riv.build(A)                        (A = the hook Stage's anchors; nothing of the hook is moved or edited)
    riv.lamps(gain), riv.forecourt(gain), riv.entrance(gain), riv.cross(gain), riv.booth(gain), riv.lane(gain)
    riv.gate_shake(dx, dy)                  the gate leaf's rattle (Kong shaking the bars), a pure setter
    riv.chain(swing_deg, side_deg)          the chain's hanging tail and the padlock swinging (a pure setter)
    riv.L(x, y, z) -> world tuple           the set's frame (below); riv.local(...) -> Vector

Frame of the set (all numbers in this module are LOCAL):  origin O (world, below) at the middle of the gate's opening
on the old city ground (z 0 = world z -30, the hook's city_ground, which is left alone); x east, y north.  The land is
raised ZS = 1.8 D above that ground so the river's water (z 0.03) lies below the bank without touching the hook's
ground plane.  Street level z = ZS; footpaths, forecourt, the lane and the site's lot z = ZF = ZS + 0.2.
    street (asphalt)             x -180 .. 130, y -16 .. -3
    north footpath               y -3 .. 0;  south footpath y -20 .. -16;  shophouses across, y -36 .. -20.4
    hospital compound            x -46 .. 8, y 0 .. 46: railings on a low wall along y 0 and x 8, the gate x -4.5 .. 4.5
    hospital block               x -40 .. 2, y 26 .. 40, six storeys (34 D), facade facing the street (south)
    pier lane                    x 8 .. 20, y 0 .. 47, a roofed jetty at its end (y 47 .. 56)
    building site (site6.py)     x 20 .. 54, y 0 .. 46, hoarding along y 0 with one panel bent open at x 26 .. 28.6
    river                        y 47.2 .. 345 (water z 0.03), far bank y 340 .. 385 (buildings, lit windows)
The four came along the north footpath from the WEST (screen left looking north); the far street lamps to the west
(x -62 and -118, north kerb) are where the infected wander (S141); the runners of S156 come along the street from there.
"""
import math, random
import bpy
from mathutils import Vector
import core as K
from core import kit, X, hexlin

C = "EP1_RIV"
O = Vector((-420.0, -720.0, -30.0))                         # world position of the local origin (an empty part of the city)
ZS = 1.8                                                    # street level above the hook's city ground
ZF = ZS + 0.2                                               # footpaths, forecourt, the lane, the site's lot
ZW = 0.03                                                   # river water
GATE_W, GATE_H = 9.0, 5.0                                   # opening between the posts, leaf height
LEAF_Y = 0.5                                                # the sliding leaf runs on the inside of the posts
CHAIN_Z = 2.2                                               # the chain round the east post and the leaf's stile (above ZF)
CHAIN_C, CHAIN_AX, CHAIN_AY = (4.92, 0.08), 0.56, 0.62      # its loop (centre, semi-axes), round post AND stile
SODIUM = (1.0, 0.56, 0.24)
FLUO = (0.80, 0.92, 1.0)
LAMP_W = 15000.0                                            # street lamps (spot, 120 deg), as UND's 18 kW at 13.3 D
FORE_W = 7000.0                                             # forecourt pole lamps
LANE_W = 5000.0                                             # the pier lane's two lamps (the jetty's bulb 12 % of it)
ENTR_W = 4200.0                                             # the entrance canopy's down light
CROSS_W = 260.0
BOOTH_W = 70.0
# (x, y, side): side +1 = the lamp stands on the south kerb and leans over the street (north), -1 = north kerb
STREET_LAMPS = ((2.0, -18.6, 1), (30.0, -18.6, 1), (-40.0, -18.6, 1), (-88.0, -18.6, 1), (-62.0, -0.6, -1), (-118.0, -0.6, -1), (60.0, -0.6, -1))
FORE_LAMPS = ((-30.0, 9.0), (-14.0, 15.0), (4.0, 10.0))
LANE_LAMPS = ((19.0, 14.0), (19.0, 34.0), (14.0, 54.5))
_S = {}


def local(x, y=0.0, z=0.0):
    return O + Vector((x, y, z))


def L(x, y, z=0.0):
    return tuple(O + Vector((x, y, z)))


def _lin(c):
    return hexlin(c) if isinstance(c, str) else (tuple(c) + (1.0,))[:4]


def uvbox(name, x0, x1, y0, y1, z0, z1, mat, c, scale=1.0, idx=4):
    """an axis-aligned box (local coords) whose UVs are in set units / scale on every face (tiling textures)."""
    a = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    v = [L(*p) for p in a]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    s = 1.0 / scale
    uv = [[(x0 * s, y0 * s), (x0 * s, y1 * s), (x1 * s, y1 * s), (x1 * s, y0 * s)],
          [(x0 * s, y0 * s), (x1 * s, y0 * s), (x1 * s, y1 * s), (x0 * s, y1 * s)],
          [(x0 * s, z0 * s), (x1 * s, z0 * s), (x1 * s, z1 * s), (x0 * s, z1 * s)],
          [(y0 * s, z0 * s), (y1 * s, z0 * s), (y1 * s, z1 * s), (y0 * s, z1 * s)],
          [(x1 * s, z0 * s), (x0 * s, z0 * s), (x0 * s, z1 * s), (x1 * s, z1 * s)],
          [(y1 * s, z0 * s), (y0 * s, z0 * s), (y0 * s, z1 * s), (y1 * s, z1 * s)]]
    ob = kit.mesh_obj(name, v, f, c, uvs=uv, mat=mat)
    ob.pass_index = idx
    return ob


def quad(name, p0, p1, p2, p3, mat, c, uv=((0, 0), (1, 0), (1, 1), (0, 1)), idx=4):
    ob = kit.mesh_obj(name, [L(*p) for p in (p0, p1, p2, p3)], [(0, 1, 2, 3)], c, uvs=[list(uv)], mat=mat)
    ob.pass_index = idx
    return ob


def box(name, size, loc, mat, c, rot=(0, 0, 0), bevel=0.0, idx=4):
    return K.box(name, size, L(*loc), mat, rot=rot, bevel=bevel, c=c, idx=idx)


def cyl(name, r, h, loc, mat, c, rot=(0, 0, 0), segs=10, idx=4):
    return K.cyl(name, r, h, L(*loc), mat, rot=rot, c=c, segs=segs, idx=idx)


# ------------------------------------------------------------------------------------------------------ materials
def wet_mat(name, col, rough=0.30, coat=0.55, noise=0.25, scale=1.2, bump=0.15):
    """a wet hard surface: base colour with a little noise in value and roughness, a clear coat (the water film)."""
    nm = "ep1_" + name
    m = bpy.data.materials.get(nm)
    if m: return m
    mb = K.MB(nm)
    tc = mb.n("ShaderNodeTexCoord")
    nz = mb.n("ShaderNodeTexNoise", Scale=scale, Detail=6.0, Roughness=0.6); mb.l(tc.outputs["Object"], nz.inputs["Vector"])
    base = _lin(col)
    c2 = tuple(x * 0.62 for x in base[:3]) + (1.0,)
    col_s = mb.mix(mb.math("MULTIPLY", nz.outputs["Fac"], noise * 2.0), base, c2)
    r = mb.math("ADD", rough, mb.math("MULTIPLY", nz.outputs["Fac"], 0.2))
    nrm = kit.bump_node(mb, nz.outputs["Fac"], bump, 0.02)
    b = mb.principled(col_s, r, 0.0, coat, coat_rough=0.05, normal=nrm)
    return mb.out(b)


def _water_mat():
    m = bpy.data.materials.get("ep1_riv_water")
    if m: return m
    mb = K.MB("ep1_riv_water")
    tc = mb.n("ShaderNodeTexCoord")
    mp = mb.n("ShaderNodeMapping", Scale=(0.35, 1.4, 1.0)); mb.l(tc.outputs["Object"], mp.inputs[0])
    nz = mb.n("ShaderNodeTexNoise", Scale=1.6, Detail=8.0, Roughness=0.62); mb.l(mp.outputs[0], nz.inputs["Vector"])
    nrm = kit.bump_node(mb, nz.outputs["Fac"], 0.22, 0.05)
    b = mb.principled((0.006, 0.008, 0.012, 1.0), 0.07, 0.0, 0.0, normal=nrm, spec=0.9, ambient=(0.004, 0.006, 0.012))
    return mb.out(b)


def emit_tex_mat(name, albedo, emitp, emit=1.0, rough=0.8, ext="EXTEND"):
    """facade: albedo texture as the wall, a second texture (black where nothing glows) as the windows' light."""
    nm = "ep1_" + name
    m = bpy.data.materials.get(nm)
    if m: return m
    mb = K.MB(nm)
    uv = mb.n("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    t1 = mb.tex(albedo, uv.outputs[0], ext=ext); t2 = mb.tex(emitp, uv.outputs[0], ext=ext)
    b = mb.principled(t1.outputs["Color"], rough, ambient=None)
    mb.l(t2.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    b.name = "FACADE"
    return mb.out(b)


# ------------------------------------------------------------------------------------------------------- textures
def _facade_tex(kind, cols, rows, seed, lit=0.58):
    """kind "a": the wall (albedo), "e": the windows' light.  One window per bay and storey; the ground floor dark
    (the lobby glass is its own card)."""
    def fn(d, im):
        W, H = im.size
        g = random.Random(seed)
        cw, rh = W / cols, H / rows
        if kind == "a":
            d.rectangle((0, 0, W, H), fill=(142, 138, 128, 255))
            for r in range(rows + 1):
                y = int(r * rh); d.rectangle((0, y - 3, W, y + 3), fill=(112, 108, 100, 255))
        else:
            d.rectangle((0, 0, W, H), fill=(0, 0, 0, 255))
        for r in range(rows):
            for k in range(cols):
                x0, y0 = k * cw + cw * 0.14, r * rh + rh * 0.22
                x1, y1 = (k + 1) * cw - cw * 0.14, (r + 1) * rh - rh * 0.16
                ground = (r == rows - 1)
                on = g.random() < (lit if not ground else 0.0)
                tone = g.choice(((214, 232, 255), (226, 240, 255), (255, 222, 170), (150, 196, 190), (196, 214, 236)))
                blind = g.random() < 0.35
                if kind == "a":
                    d.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), fill=(70, 72, 74, 255))
                    d.rectangle((x0, y0, x1, y1), fill=(18, 22, 28, 255))
                    d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=(70, 72, 74, 255), width=2)
                elif on:
                    f = g.uniform(0.55, 1.0)
                    c = tuple(int(v * f) for v in tone)
                    d.rectangle((x0, y0, x1, y1), fill=c + (255,))
                    if blind:
                        for yy in range(int(y0) + 3, int(y1), 5):
                            d.line((x0, yy, x1, yy), fill=tuple(int(v * 0.55) for v in c) + (255,), width=2)
                    d.line(((x0 + x1) / 2, y0, (x0 + x1) / 2, y1), fill=(10, 10, 12, 255), width=2)
    return K.draw_tex("riv_facade_%s_%d_%d_%d" % (kind, cols, rows, seed), (1024, 832), fn)


def _lobby_tex(kind):
    def fn(d, im):
        W, H = im.size
        if kind == "a":
            d.rectangle((0, 0, W, H), fill=(40, 44, 48, 255))
        else:
            d.rectangle((0, 0, W, H), fill=(205, 228, 246, 255))
            for k in range(0, W, W // 10):
                d.rectangle((k, 0, k + 5, H), fill=(30, 34, 40, 255))
            d.rectangle((0, int(H * 0.78), W, H), fill=(150, 170, 186, 255))
    return K.draw_tex("riv_lobby_%s" % kind, (512, 128), fn)


def _shutter_tex():
    def fn(d, im):
        W, H = im.size
        d.rectangle((0, 0, W, H), fill=(64, 66, 72, 255))
        for y in range(0, H, 12): d.line((0, y, W, y), fill=(36, 38, 44, 255), width=3)
    return K.draw_tex("riv_shutter", (256, 256), fn)


def _cross_tex():
    def fn(d, im):
        W, H = im.size
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, 0))
        d.rectangle((W * 0.36, H * 0.06, W * 0.64, H * 0.94), fill=(255, 255, 255, 255))
        d.rectangle((W * 0.06, H * 0.36, W * 0.94, H * 0.64), fill=(255, 255, 255, 255))
    return K.draw_tex("riv_cross", (256, 256), fn)


# ------------------------------------------------------------------------------------------------------------ build
def build(A=None):
    c = K.coll(C)
    rng = random.Random(606)
    P = []; add = P.append
    lights = {}
    asphalt = wet_mat("riv_asphalt", "#1e1f23", rough=0.26, coat=0.7, noise=0.35, scale=0.9)
    pave = wet_mat("riv_pave", "#6a675f", rough=0.38, coat=0.5, noise=0.22, scale=2.2)
    kerb = K.simple("riv_kerb", "#8c897e", 0.7)
    wallm = K.simple("riv_wall", "#2a2b30", 0.85)
    dark = K.simple("riv_dark", "#141519", 0.9)
    steel = X.m_steel("ep1_riv_steel", "#55595f", 0.38)
    # ---- the land: street, footpaths, the lots, the bank (solid down to the hook's ground, so nothing shows under)
    add(uvbox("riv_street", -180, 130, -16, -3, 0.0, ZS, asphalt, c, 1.0, idx=1))
    add(uvbox("riv_foot_n", -180, 130, -3, 0, 0.0, ZF, pave, c, 1.0, idx=1))
    add(uvbox("riv_foot_s", -180, 130, -20, -16, 0.0, ZF, pave, c, 1.0, idx=1))
    add(box("riv_kerb_n", (310.0, 0.25, 0.26), (-25.0, -3.0, ZS + 0.1), kerb, c))
    add(box("riv_kerb_s", (310.0, 0.25, 0.26), (-25.0, -16.0, ZS + 0.1), kerb, c))
    add(uvbox("riv_lot_h", -46, 8, 0, 46, 0.0, ZF, pave, c, 1.0, idx=1))             # the forecourt (wet paving)
    add(uvbox("riv_lane", 8, 20, 0, 46, 0.0, ZF, pave, c, 1.0, idx=1))               # the pier lane
    add(uvbox("riv_lot_w", -180, -46, 0, 46, 0.0, ZF, dark, c, 1.0))
    add(uvbox("riv_lot_site", 20, 54, 0, 46, 0.0, ZF - 0.02, dark, c, 1.0))          # under the site (site.py lays its floor)
    add(uvbox("riv_lot_e", 54, 130, 0, 46, 0.0, ZF, dark, c, 1.0))
    add(uvbox("riv_lot_s", -180, 130, -60, -20, 0.0, ZF, dark, c, 1.0))
    bankm = X.m_concrete("ep1_riv_bank", "#57565a", 0.6)
    add(uvbox("riv_bankwall", -180, 130, 46, 47.2, 0.0, ZF + 0.5, bankm, c, 1.0))
    railm = X.m_steel("ep1_riv_rail", "#3e4448", 0.4)
    for x0, x1 in ((-46.0, 9.4), (18.6, 54.0)):                    # the railing on the bank wall (open at the jetty)
        posts = [cyl("riv_rail_post", 0.06, 2.0, (x, 46.6, ZF + 1.5), railm, c, segs=6) for x in range(int(x0), int(x1) + 1, 3)]
        add(kit.join(posts, "riv_rail_posts_%d" % int(x0)))
        add(box("riv_rail_top_%d" % int(x0), (x1 - x0, 0.08, 0.08), ((x0 + x1) / 2, 46.6, ZF + 2.5), railm, c))
    # ---- river and far bank
    add(quad("riv_water", (-420, 47.2, ZW), (420, 47.2, ZW), (420, 345, ZW), (-420, 345, ZW), _water_mat(), c, idx=1))
    add(uvbox("riv_far_land", -420, 420, 340, 420, 0.0, 2.4, dark, c, 1.0))
    towers = X.m_towers()
    x = -420.0; k = 0
    while x < 420:
        w = rng.uniform(14, 34); h = rng.choice((12, 18, 26, 34, 48, 62, 80))
        d = rng.uniform(10, 22); y0 = 343 + rng.uniform(0, 14)
        add(uvbox("riv_far_%d" % k, x, x + w - 1.5, y0, y0 + d, 2.4, 2.4 + h, towers, c, 40.0)); k += 1
        x += w
    flamp = K.emit("riv_far_lamp", (1.0, 0.72, 0.42), 30.0)
    for x in range(-400, 420, 22):                         # the far promenade's lamps: warm dots on the water's edge
        add(box("riv_far_lamp", (0.5, 0.5, 0.5), (x + rng.uniform(-3, 3), 341.5, 6.0), flamp, c))
    # ---- shophouses across the street (south), dark, roll shutters, three lit windows upstairs
    shut = K.image_mat("riv_shutter", _shutter_tex(), rough=0.5, ext="REPEAT")
    awn = [K.simple("riv_awn_%d" % i, col, 0.8) for i, col in enumerate(("#3a2222", "#1f3040", "#2c3324"))]
    x = -180.0; k = 0
    while x < 130:
        w = rng.uniform(7.5, 10.5); h = rng.choice((11.0, 14.5, 17.5))
        add(uvbox("riv_house_%d" % k, x, x + w - 0.25, -36.0, -20.4, ZF, ZF + h, wallm, c, 4.0))
        add(uvbox("riv_shut_%d" % k, x + 0.6, x + w - 0.85, -20.42, -20.40, ZF, ZF + 4.3, shut, c, 3.0))
        add(box("riv_awning_%d" % k, (w - 0.6, 2.4, 0.1), (x + w / 2, -19.3, ZF + 5.0), awn[k % 3], c, rot=(math.radians(10), 0, 0)))
        if k in (4, 11, 19, 27):
            add(box("riv_hwin_%d" % k, (1.5, 0.05, 1.8), (x + w * 0.4, -20.38, ZF + 8.2), K.emit("riv_hwin_%d" % k, (1.0, 0.72, 0.40), 1.4), c))
        x += w; k += 1
    # ---- the row north of the street, west of the hospital (dark, closed), and east of the site (a warehouse wall)
    x = -180.0; k = 0
    while x < -48:
        w = rng.uniform(8, 11); h = rng.choice((10.0, 13.0, 16.0))
        x1 = min(x + w - 0.25, -48.0)
        add(uvbox("riv_nhouse_%d" % k, x, x1, 0.4, 16.0, ZF, ZF + h, wallm, c, 4.0))
        if x1 - x > 2.0:
            add(uvbox("riv_nshut_%d" % k, x + 0.6, x1 - 0.6, 0.38, 0.40, ZF, ZF + 4.3, shut, c, 3.0))
        x += w; k += 1
    add(uvbox("riv_warehouse", 56, 130, 0.4, 44, ZF, ZF + 12.0, K.simple("riv_ware", "#26292e", 0.8), c, 4.0))
    for k, (bx0, bx1, bh) in enumerate(((-180, -120, 22.0), (-118, -70, 30.0), (-68, -48, 18.0), (58, 96, 26.0), (98, 130, 20.0))):
        add(uvbox("riv_back_%d" % k, bx0, bx1, 20.0, 44.0, ZF, ZF + bh, wallm, c, 4.0))    # bulk behind the fronts (river side)
    # ---- the hospital compound and the pier lane
    H = _hospital(c, add, lights, rng, steel)
    _lane(c, add, lights, rng, steel)
    # ---- street lamps
    pole = K.simple("riv_pole", "#2d2a27", 0.7)
    bulb = K.emit("riv_lamp_bulb", (1.0, 0.62, 0.30), 40.0)
    for i, (lx, ly, side) in enumerate(STREET_LAMPS):
        add(cyl("riv_lamp_post_%d" % i, 0.14, 12.6, (lx, ly, ZF + 6.3), pole, c, segs=8))
        tip = (lx, ly + side * 2.6, ZF + 12.6)
        add(K.tube("riv_lamp_arm_%d" % i, [L(lx, ly, ZF + 12.4), L(lx, ly + side * 1.2, ZF + 13.0), L(*tip)], 0.08, pole, c=c))
        add(box("riv_lamp_head_%d" % i, (0.55, 1.3, 0.22), tip, pole, c))
        add(box("riv_lamp_bulb_%d" % i, (0.36, 0.9, 0.06), (tip[0], tip[1], tip[2] - 0.14), bulb, c))
        lights["riv_lamp_%d" % i] = K.spot("riv_lamp_%d" % i, L(tip[0], tip[1], tip[2] - 0.2), L(lx, ly + side * 7.5, ZS), LAMP_W, SODIUM, 120.0, 0.45, 0.12)
    # ---- puddles: in the gutters, at the gate apron, on the forecourt and the lane
    for k in range(20):
        px = rng.uniform(-140, 110); py = rng.choice((rng.uniform(-15.5, -13.5), rng.uniform(-5.5, -3.4)))
        add(K.puddle("riv_puddle_%d" % k, L(px, py, ZS + 0.025), rng.uniform(2, 5), rng.uniform(1.0, 2.2), rng.uniform(-0.2, 0.2), c=c))
    for k, (px, py) in enumerate(((-2.5, -4.2), (3.4, -5.0), (-14, 8), (4, 20), (-24, 18), (13, 9), (15, 27))):
        z = ZS + 0.025 if py < -3 else ZF + 0.025
        add(K.puddle("riv_puddle_f%d" % k, L(px, py, z), rng.uniform(2.4, 4.2), rng.uniform(1.4, 2.4), rng.uniform(0, 3), c=c))
    anchors = dict(
        origin=tuple(O), zs=O.z + ZS, zf=O.z + ZF,
        gate=L(0.0, 0.0, ZF), gate_post_e=L(4.95, 0.0, ZF), gate_post_w=L(-4.95, 0.0, ZF),
        chain=tuple(H["chain_at"]), chain_tail=tuple(H["tail_at"]), padlock=tuple(H["lock_at"]),
        guard=L(1.2, 1.7, ZF), booth=L(-10.0, 3.4, ZF),
        kong_gate=L(3.6, -0.75, ZF), praew_gate=L(1.0, -1.2, ZF), james_gate=L(-1.2, -1.05, ZF), tos_gate=L(-2.9, -2.1, ZF),
        arrive_from=L(-30.0, -1.4, ZF), entrance=L(-6.0, 26.0, ZF), cross=tuple(H["cross_at"]),
        far_lamp=L(-118.0, -0.6, ZF), far_lamp_pool=L(-118.0, -6.0, ZS), lamp_gate=L(2.0, -18.6, ZF),
        site_gap=L(27.3, 0.0, ZF), lamp_site=L(30.0, -18.6, ZF), lane=L(14.0, 10.0, ZF),
        forecourt=[L(x, y, ZF) for x, y in ((-31, 5), (-25, 12), (-19, 6), (-12, 11), (-6, 7), (0, 14), (5, 6), (-22, 19), (-3, 20), (4, 18))])
    R = dict(parts=P, lights=lights, anchors=anchors, gate=H)
    K.REG["riv"] = R; _S["R"] = R
    return R


def _fence(c, add, x0, x1, y, rail, low, name, along="x"):
    """a low wall with steel railings on it, from x0 to x1 along `along` at the cross coordinate y."""
    n = max(1, int(abs(x1 - x0) / 0.55))
    if along == "x":
        add(uvbox(name + "_wall", x0, x1, y - 0.25, y + 0.25, ZF, ZF + 0.9, low, c, 1.0))
        bars = [cyl(name + "_bar", 0.035, 3.3, (x0 + i * (x1 - x0) / n, y, ZF + 0.9 + 1.65), rail, c, segs=6) for i in range(n + 1)]
        for z in (ZF + 1.15, ZF + 3.95):
            add(box(name + "_rail", (x1 - x0, 0.06, 0.08), ((x0 + x1) / 2, y, z), rail, c))
        for px in range(int(math.ceil(x0)), int(x1) + 1, 5):
            add(box(name + "_post", (0.22, 0.22, 3.6), (px, y, ZF + 0.9 + 1.8), rail, c))
    else:
        add(uvbox(name + "_wall", y - 0.25, y + 0.25, x0, x1, ZF, ZF + 0.9, low, c, 1.0))
        bars = [cyl(name + "_bar", 0.035, 3.3, (y, x0 + i * (x1 - x0) / n, ZF + 0.9 + 1.65), rail, c, segs=6) for i in range(n + 1)]
        for z in (ZF + 1.15, ZF + 3.95):
            add(box(name + "_rail", (0.06, x1 - x0, 0.08), (y, (x0 + x1) / 2, z), rail, c))
        for py in range(int(math.ceil(x0)), int(x1) + 1, 5):
            add(box(name + "_post", (0.22, 0.22, 3.6), (y, py, ZF + 0.9 + 1.8), rail, c))
    add(kit.join(bars, name + "_bars"))


def _link_mesh(chm):
    me = bpy.data.meshes.get("riv_chain_link")
    if me is not None: return me
    verts, faces = [], []
    seg, tube, rr, a, b = 12, 6, 0.016, 0.085, 0.045
    for j in range(seg):
        t = 2 * math.pi * j / seg
        cx, cz = a * math.cos(t), b * math.sin(t)
        nx, nz = math.cos(t) / a, math.sin(t) / b; ln = math.hypot(nx, nz); nx, nz = nx / ln, nz / ln
        for q in range(tube):
            u = 2 * math.pi * q / tube
            verts.append((cx + nx * rr * math.cos(u), rr * math.sin(u), cz + nz * rr * math.cos(u)))
    for j in range(seg):
        for q in range(tube):
            a0 = j * tube + q; a1 = j * tube + (q + 1) % tube
            b0 = ((j + 1) % seg) * tube + q; b1 = ((j + 1) % seg) * tube + (q + 1) % tube
            faces.append((a0, a1, b1, b0))
    me = bpy.data.meshes.new("riv_chain_link"); me.from_pydata(verts, [], faces); me.update(); me.shade_smooth()
    me.materials.append(chm)
    return me


def _hospital(c, add, lights, rng, steel):
    H = {}
    lowm = X.m_concrete("ep1_riv_lowwall", "#7b7870", 0.7)
    rail = X.m_steel("ep1_riv_rail", "#3e4448", 0.4)
    gate_m = X.m_steel("ep1_riv_gate", "#4a5560", 0.34)
    # frontage: railings on a low wall both sides of the opening; the east side along the lane is the same (see-through)
    _fence(c, add, -46.0, -5.3, 0.0, rail, lowm, "riv_fw")
    _fence(c, add, 5.3, 8.0, 0.0, rail, lowm, "riv_fe")
    _fence(c, add, 0.25, 46.0, 8.0, rail, lowm, "riv_fl", along="y")
    add(uvbox("riv_westwall", -46.5, -46.0, 0.0, 46.0, ZF, ZF + 4.2, lowm, c, 1.0))
    # gate posts (square, capped) and the track
    for sx in (-1, 1):
        add(box("riv_gpost", (0.7, 0.7, 5.8), (sx * 4.95, 0.0, ZF + 2.9), lowm, c, bevel=0.03))
        add(box("riv_gpost_cap", (0.9, 0.9, 0.18), (sx * 4.95, 0.0, ZF + 5.88), lowm, c))
    add(box("riv_gtrack", (21.0, 0.12, 0.05), (-5.5, LEAF_Y, ZF + 0.03), steel, c))
    # the sliding leaf (closed), its own root so it can rattle (gate_shake)
    root = K.empty("riv_gate_root", L(0.0, LEAF_Y, ZF), c=c)
    H["root"] = root; H["root0"] = root.location.copy()
    lw = GATE_W + 0.5
    nb = 24
    bars = [K.cyl("riv_gbar", 0.05, GATE_H - 0.4, (-lw / 2 + i * lw / nb, 0.0, 0.2 + (GATE_H - 0.4) / 2), gate_m, c=c, segs=8) for i in range(nb + 1)]
    leaf = kit.join(bars, "riv_gate_bars"); leaf.parent = root; leaf.pass_index = 4
    for z in (0.22, GATE_H * 0.52, GATE_H - 0.12):
        K.box("riv_grail", (lw, 0.12, 0.14), (0.0, 0.0, z), gate_m, parent=root, c=c)
    for sx in (-1, 1):
        K.box("riv_gstile", (0.16, 0.16, GATE_H), (sx * lw / 2, 0.0, GATE_H / 2), gate_m, parent=root, c=c)
    spikes = [K.cyl("riv_gspike", 0.05, 0.36, (-lw / 2 + i * lw / nb, 0.0, GATE_H + 0.16), gate_m, c=c, segs=4) for i in range(nb + 1)]
    kit.join(spikes, "riv_gate_spikes").parent = root
    for wx in (-lw / 2 + 0.6, lw / 2 - 0.6):
        K.cyl("riv_gwheel", 0.18, 0.1, (wx, 0.0, 0.06), steel, parent=root, rot=(math.pi / 2, 0, 0), c=c, segs=10)
    # the chain: a horizontal loop round the east post AND the leaf's east stile at chest height (it does not move with
    # the leaf's rattle: it is what holds it), a tail of three links hanging from its front, the padlock at the tail's end
    chm = X.m_steel("ep1_riv_chain", "#8a8e92", 0.25)
    me = _link_mesh(chm)
    cx, cy = CHAIN_C; zc = ZF + CHAIN_Z
    per = 2 * math.pi * math.sqrt((CHAIN_AX ** 2 + CHAIN_AY ** 2) / 2.0)
    n = int(round(per / 0.138))
    links = []
    for i in range(n):
        th = 2 * math.pi * i / n
        px, py = cx + CHAIN_AX * math.cos(th), cy + CHAIN_AY * math.sin(th)
        sag = -0.06 * max(0.0, -math.sin(th)) ** 2
        tx, ty = -CHAIN_AX * math.sin(th), CHAIN_AY * math.cos(th)
        ob = bpy.data.objects.new("riv_chain_link_%d" % i, me); c.objects.link(ob)
        ob.location = L(px, py, zc + sag)
        ob.rotation_euler = ((math.pi / 2) * (i % 2), 0.0, math.atan2(ty, tx))
        ob.pass_index = 4; links.append(ob)
    tail = K.empty("riv_chain_tail", L(cx, cy - CHAIN_AY - 0.03, zc - 0.07), c=c)
    for j in range(3):
        ob = bpy.data.objects.new("riv_chain_tlink_%d" % j, me); c.objects.link(ob)
        ob.parent = tail; ob.location = (0.0, 0.0, -0.02 - 0.135 * j)
        ob.rotation_euler = (0.0, math.pi / 2, (math.pi / 2) * (j % 2)); ob.pass_index = 4
        links.append(ob)
    lk = K.empty("riv_lock_root", (0.0, 0.0, 0.0), c=c); lk.parent = tail; lk.location = (0.0, 0.0, -0.40)
    K.tube("riv_lock_shackle", [(-0.055, 0, -0.10), (-0.055, 0, 0.0), (0.0, 0, 0.055), (0.055, 0, 0.0), (0.055, 0, -0.10)], 0.017, chm, parent=lk, c=c)
    K.box("riv_lock_body", (0.21, 0.09, 0.19), (0.0, 0.0, -0.19), K.simple("riv_brass", "#8a7444", 0.35, 0.8), parent=lk, bevel=0.02, c=c)
    H["tail"] = tail; H["tail_rot0"] = tuple(tail.rotation_euler)
    H["chain_at"] = local(cx, cy - CHAIN_AY, zc - 0.03)              # the loop's front link (the cutter's jaws go round it)
    H["tail_at"] = local(cx, cy - CHAIN_AY - 0.03, zc - 0.20)
    H["lock_at"] = local(cx, cy - CHAIN_AY - 0.03, zc - 0.60)
    H["links"] = links; H["lock"] = lk; H["leaf_w"] = lw
    # guard booth inside the gate (west), a lit window toward the gate
    add(uvbox("riv_booth", -12.0, -8.0, 1.6, 5.2, ZF, ZF + 4.0, K.simple("riv_booth", "#b8b4a8", 0.7), c, 1.0))
    add(box("riv_booth_roof", (4.8, 4.4, 0.22), (-10.0, 3.4, ZF + 4.1), K.simple("riv_booth_roof", "#3a5a6a", 0.6), c))
    add(box("riv_booth_win", (2.4, 0.05, 1.3), (-10.0, 1.57, ZF + 2.4), K.emit("riv_booth_win", (1.0, 0.86, 0.62), 1.6), c))
    lights["riv_booth_lamp"] = K.point("riv_booth_lamp", L(-10.0, 1.0, ZF + 2.6), BOOTH_W, (1.0, 0.82, 0.58), 0.4)
    # the block: facade texture quad (south face), side faces, roof parapet, a water tank
    x0, x1, y0, y1, h = -40.0, 2.0, 26.0, 40.0, 34.0
    fa = emit_tex_mat("riv_facade_s", _facade_tex("a", 14, 6, 61), _facade_tex("e", 14, 6, 61), 1.6)
    add(uvbox("riv_block", x0, x1, y0 + 0.05, y1, ZF, ZF + h, K.simple("riv_blockwall", "#8a867c", 0.85), c, 6.0))
    add(quad("riv_facade", (x0, y0, ZF), (x1, y0, ZF), (x1, y0, ZF + h), (x0, y0, ZF + h), fa, c))
    fe = emit_tex_mat("riv_facade_e", _facade_tex("a", 5, 6, 62), _facade_tex("e", 5, 6, 62, lit=0.45), 1.5)
    add(quad("riv_facade_east", (x1 + 0.01, y0, ZF), (x1 + 0.01, y1, ZF), (x1 + 0.01, y1, ZF + h), (x1 + 0.01, y0, ZF + h), fe, c))
    fw = emit_tex_mat("riv_facade_w", _facade_tex("a", 5, 6, 63), _facade_tex("e", 5, 6, 63, lit=0.4), 1.5)
    add(quad("riv_facade_west", (x0 - 0.01, y1, ZF), (x0 - 0.01, y0, ZF), (x0 - 0.01, y0, ZF + h), (x0 - 0.01, y1, ZF + h), fw, c))
    add(uvbox("riv_parapet", x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, ZF + h, ZF + h + 1.2, K.simple("riv_parapet", "#6f6b62", 0.8), c, 4.0))
    add(cyl("riv_tank", 2.2, 3.4, (-28.0, 33.0, ZF + h + 2.9), K.simple("riv_tank", "#9a9a94", 0.6), c, segs=14))
    # the lobby glass across the entrance bays (ground floor), the canopy with its lit underside
    lob = emit_tex_mat("riv_lobby", _lobby_tex("a"), _lobby_tex("e"), 1.2, 0.3)
    add(quad("riv_lobby_glass", (-12.0, y0 - 0.04, ZF), (0.0, y0 - 0.04, ZF), (0.0, y0 - 0.04, ZF + 4.2), (-12.0, y0 - 0.04, ZF + 4.2), lob, c))
    canm = K.simple("riv_canopy", "#d8d6d0", 0.6)
    add(box("riv_canopy", (12.0, 5.0, 0.45), (-6.0, y0 - 2.5, ZF + 4.6), canm, c))
    add(quad("riv_canopy_light", (-11.5, y0 - 0.2, ZF + 4.36), (-0.5, y0 - 0.2, ZF + 4.36), (-0.5, y0 - 4.8, ZF + 4.36), (-11.5, y0 - 4.8, ZF + 4.36),
             K.emit("riv_canopy_light", (0.86, 0.95, 1.0), 4.0), c))
    for px in (-11.4, -0.6):
        add(cyl("riv_canopy_col", 0.18, 4.4, (px, y0 - 4.7, ZF + 2.2), canm, c, segs=10))
    lights["riv_entrance"] = K.spot("riv_entrance", L(-6.0, y0 - 2.5, ZF + 4.2), L(-6.0, y0 - 6.0, ZF), ENTR_W, FLUO, 140.0, 0.6, 1.5)
    # the plain lit cross: a green plus on a dark square, upper right of the facade
    cm = K.alpha_card("riv_cross", _cross_tex(), (0.30, 1.0, 0.55), strength=6.0, alpha_mul=1.0)
    add(box("riv_cross_back", (5.4, 0.3, 5.4), (-3.4, y0 - 0.2, ZF + h - 4.0), K.simple("riv_cross_back", "#16181c", 0.6), c))
    add(quad("riv_cross", (-5.8, y0 - 0.38, ZF + h - 6.4), (-1.0, y0 - 0.38, ZF + h - 6.4), (-1.0, y0 - 0.38, ZF + h - 1.6), (-5.8, y0 - 0.38, ZF + h - 1.6), cm, c))
    H["cross_at"] = local(-3.4, y0 - 0.5, ZF + h - 4.0)
    lights["riv_cross_glow"] = K.point("riv_cross_glow", L(-3.4, y0 - 2.0, ZF + h - 4.0), CROSS_W, (0.30, 1.0, 0.55), 1.2, glossy=False)
    # forecourt pole lamps (sodium), benches, bundles and mats where the people sit
    pole = K.simple("riv_pole", "#2d2a27", 0.7)
    bulb = K.emit("riv_lamp_bulb", (1.0, 0.62, 0.30), 40.0)
    for i, (fx, fy) in enumerate(FORE_LAMPS):
        add(cyl("riv_fpole_%d" % i, 0.12, 9.0, (fx, fy, ZF + 4.5), pole, c, segs=8))
        add(box("riv_fhead_%d" % i, (1.0, 1.0, 0.3), (fx, fy, ZF + 9.1), pole, c))
        add(box("riv_fbulb_%d" % i, (0.7, 0.7, 0.06), (fx, fy, ZF + 8.93), bulb, c))
        lights["riv_fore_%d" % i] = K.spot("riv_fore_%d" % i, L(fx, fy, ZF + 8.85), L(fx, fy - 2.0, ZF), FORE_W, SODIUM, 130.0, 0.5, 0.3)
    for k, (bx, by) in enumerate(((-34.0, 3.0), (-24.0, 3.0), (-16.0, 21.5))):
        add(box("riv_bench_%d" % k, (4.0, 0.9, 0.12), (bx, by, ZF + 0.9), K.simple("riv_bench", "#5a4a3a", 0.7), c))
        add(box("riv_benchleg_%d" % k, (3.6, 0.7, 0.85), (bx, by, ZF + 0.43), K.simple("riv_benchleg", "#2c2c2e", 0.6), c))
    bag = K.simple("riv_bundle", "#3a3c44", 0.8)
    for k in range(9):
        bx, by = rng.uniform(-34, 6), rng.uniform(5, 22)
        add(box("riv_bundle_%d" % k, (rng.uniform(0.6, 1.2), rng.uniform(0.5, 0.9), rng.uniform(0.4, 0.7)), (bx, by, ZF + 0.25), bag, c, rot=(0, 0, rng.uniform(0, 3))))
    mats = [K.simple("riv_mat_%d" % i, col, 0.8) for i, col in enumerate(("#4a5a7a", "#6a4a3a", "#3a5a4a"))]
    for k in range(6):
        bx, by = rng.uniform(-32, 4), rng.uniform(5, 21)
        add(box("riv_mat_%d" % k, (rng.uniform(2.5, 4.0), rng.uniform(1.6, 2.4), 0.03), (bx, by, ZF + 0.02), mats[k % 3], c, rot=(0, 0, rng.uniform(-0.4, 0.4))))
    return H


def _lane(c, add, lights, rng, steel):
    """the public pier lane east of the hospital: two lamps on the site's side, a roofed jetty over the water."""
    pole = K.simple("riv_pole", "#2d2a27", 0.7)
    bulb = K.emit("riv_lamp_bulb", (1.0, 0.62, 0.30), 40.0)
    wood = K.simple("riv_jetty", "#4a3b2e", 0.8)
    roof = K.simple("riv_jetty_roof", "#6a2a22", 0.6)
    for i, (lx, ly) in enumerate(LANE_LAMPS[:2]):
        add(cyl("riv_lane_pole_%d" % i, 0.1, 7.5, (lx, ly, ZF + 3.75), pole, c, segs=8))
        add(box("riv_lane_head_%d" % i, (1.4, 0.5, 0.2), (lx - 0.6, ly, ZF + 7.55), pole, c))
        add(box("riv_lane_bulb_%d" % i, (1.0, 0.36, 0.05), (lx - 0.7, ly, ZF + 7.42), bulb, c))
        lights["riv_lane_%d" % i] = K.spot("riv_lane_%d" % i, L(lx - 0.7, ly, ZF + 7.35), L(lx - 4.0, ly, ZF), LANE_W, SODIUM, 125.0, 0.5, 0.2)
    # the jetty: a deck on piles out over the water, a pavilion roof on four posts, a bare bulb under it
    add(uvbox("riv_jetty_deck", 9.4, 18.6, 47.2, 56.0, ZF - 0.25, ZF, wood, c, 1.0))
    for px in (9.8, 14.0, 18.2):
        for py in (48.0, 52.0, 55.6):
            add(cyl("riv_jetty_pile", 0.14, ZF + 0.2, (px, py, (ZF - 0.25) / 2.0), wood, c, segs=8))
    for px in (10.0, 18.0):
        for py in (49.0, 55.4):
            add(cyl("riv_jetty_post", 0.12, 3.6, (px, py, ZF + 1.8), wood, c, segs=8))
    add(box("riv_jetty_roof_l", (9.6, 4.0, 0.12), (14.0, 50.5, ZF + 4.15), roof, c, rot=(math.radians(-18), 0, 0)))
    add(box("riv_jetty_roof_r", (9.6, 4.0, 0.12), (14.0, 54.2, ZF + 4.15), roof, c, rot=(math.radians(18), 0, 0)))
    add(box("riv_jetty_rail", (8.8, 0.08, 0.08), (14.0, 55.9, ZF + 1.3), wood, c))
    jx, jy = LANE_LAMPS[2]
    add(box("riv_jetty_bulb", (0.18, 0.18, 0.22), (jx, jy, ZF + 3.6), bulb, c))
    lights["riv_lane_2"] = K.point("riv_lane_2", L(jx, jy, ZF + 3.45), LANE_W * 0.12, SODIUM, 0.15)
    # two long-tail boats tied up beside the jetty (dark hulls on the water)
    hull = K.simple("riv_hull", "#2a2420", 0.7)
    for k, (bx, by, ang) in enumerate(((21.5, 51.0, 0.08), (6.0, 53.0, -0.12))):
        add(K.lathe("riv_boat_%d" % k, [(0.02, -5.0), (0.5, -3.6), (0.75, -1.0), (0.78, 1.5), (0.5, 3.8), (0.02, 5.2)], hull,
                    loc=L(bx, by, ZW + 0.18), rot=(math.pi / 2, 0.0, math.pi / 2 + ang), c=c, segs=10, axis="Z", cap=True))


# ------------------------------------------------------------------------------------------------------- setters
def _light(name, energy):
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != "LIGHT": return None
    ad = ob.data.animation_data
    if ad and ad.action: ob.data.animation_data_clear()
    ob.data.energy = max(energy, 0.0); ob.hide_render = energy <= 0
    return ob


def lamps(gain=1.0, only=None):
    for i in range(len(STREET_LAMPS)):
        _light("riv_lamp_%d" % i, LAMP_W * (gain if (only is None or i in only) else 0.0))
    K.set_emit("riv_lamp_bulb", 40.0 if gain > 0 else 0.5)


def forecourt(gain=1.0):
    for i in range(len(FORE_LAMPS)): _light("riv_fore_%d" % i, FORE_W * gain)


def lane(gain=1.0):
    _light("riv_lane_0", LANE_W * gain); _light("riv_lane_1", LANE_W * gain); _light("riv_lane_2", LANE_W * 0.12 * gain)


def entrance(gain=1.0):
    _light("riv_entrance", ENTR_W * gain)
    K.set_emit("riv_canopy_light", 4.0 * max(gain, 0.05))


def cross(gain=1.0):
    _light("riv_cross_glow", CROSS_W * gain)


def booth(gain=1.0):
    _light("riv_booth_lamp", BOOTH_W * gain)


def all_on(gain=1.0):
    lamps(gain); forecourt(gain); lane(gain); entrance(gain); cross(gain); booth(gain)


def gate_shake(dx=0.0, dy=0.0, dz=0.0):
    H = _S["R"]["gate"]; r = H["root"]
    r.location = H["root0"] + Vector((dx, dy, dz))


def chain(swing_deg=0.0, side_deg=0.0):
    """the hanging tail and the padlock: swing toward / away from the street (x axis) and side to side (y axis)."""
    H = _S["R"]["gate"]
    H["tail"].rotation_euler = (math.radians(swing_deg), math.radians(side_deg), 0.0)
