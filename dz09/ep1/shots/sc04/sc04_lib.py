"""sc04_lib.py -- small library of scene 04 (S098-S120).  Every sNNN.py of this folder loads it with _lib() and lists
L.DEPS.  It loads the scene-03 library (shots/sc03/sc03_lib.py, NOT changed: cast, clock, seats, the 12-04 look lift,
the glove card) and adds what scene 04 needs.  Nothing in the shared modules changes; every prop here is a new object
named "sc04_*", hidden again by props_off() in each shot's setup.

Geography (as scene 03 at zone 2, s 194): the truck on the shoulder half in lane 3, the taxi 0.5 D off its barrier
side, the lorry across the road at s 214, the gate in the barrier at s 208.1 and the service stair behind it, the
street 30 D below (UND).  The horde beats on the truck's median (+X) side and rear.  The light bar is dark (since S093),
the headlights are on.  The flare lands at x2 anchor flare_land (two lanes toward the median) and lies there.
The crew door is the barrier-side one, drawn here as its own slab hinged at its REAR edge (an extended-cab door), so
the hand-span it opens before it hits the taxi faces forward, toward the gate.
Cast: d_kong (kong_ep1_03) until he has the crowbar (S100), d_kong4 (kong_ep1_04: crowbar through the pack's left
loops, hook over the left shoulder) from S103; Tos d_tos (whole sleeves) until the tear, d_tost (tos_torn) from S109,
d_toss (tos_soaked: the cuff dark and wet) for the S116 insert.
"""
from epbase import *
import os, sys, math, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
LIBF = os.path.abspath(__file__)


def _load(name, path):
    m = sys.modules.get(name)
    if m is None:
        sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp)
        sys.modules[name] = m; sp.loader.exec_module(m)
    return m


L3 = _load("sc03_lib", os.path.abspath(os.path.join(HERE, "..", "sc03", "sc03_lib.py")))
B = L3.B
D9, gait9, ST, K = L3.D9, L3.gait9, L3.ST, L3.K
import sets
DEPS = [LIBF] + list(L3.DEPS)
for _n in ("clock", "always", "stand", "seat", "lean_in", "post_cab", "post_x", "lift", "cw", "cdir", "ca", "tw", "tdir", "fin",
           "run", "vs", "face_to", "both", "WHEEL", "NORTH", "SOUTH", "RIM", "INF", "glove_card", "top", "truck_root", "head_at",
           "Geo", "LIFT", "kong_cut", "rolled_world", "cabM"):
    globals()[_n] = getattr(L3, _n)

# ================================================================================================ cast
B._adder("d_kong4", "kong_ep1_04", ST.KONG_H, 300)
B._adder("d_tost", "tos_torn", D9.HEIGHTS["tos"], 300)
B._adder("d_toss", "tos_soaked", D9.HEIGHTS["tos"], 300)
PRINC4 = tuple(L3.PRINC) + ("d_kong4", "d_tost", "d_toss")


def _actors4(F):
    for a in F.cast:
        if a.name in PRINC4: a.a.pitch_override = 0.0
        elif a.name.startswith(("d_", "c_")): a.a.pitch_override = None


def props_off(F):
    for ob in bpy.data.objects:
        if ob.name.startswith(("sc03_", "sc04_")): ob.hide_render = True


def flick(t, seed=0.0):
    """a burning flare's light: 1 +- about 0.25, a pure function of the time."""
    return 1.0 + 0.13 * math.sin(t * 41.0 + seed) + 0.09 * math.sin(t * 67.0 + 2.1 * seed) + 0.06 * math.sin(t * 113.0 + 0.7)


# ================================================================================================ CAB / X2 states
_GEAR0 = {}


def gear_reset(shutter=0.0, taken=()):
    """every item of the equipment wall back where gear.build put it (shots move them), `taken` hidden."""
    import gear
    G = gear._S["G"]
    if not _GEAR0:
        for k, it in G["items"].items():
            _GEAR0[k] = (it.location.copy(), it.rotation_euler.copy())
        for o in bpy.data.objects:
            if o.name.startswith("gear_radio_knob"): _GEAR0["_knob"] = (o, o.rotation_euler.copy())
    for k, it in G["items"].items():
        it.location = _GEAR0[k][0].copy(); it.rotation_euler = _GEAR0[k][1].copy()
        gear.take(k, k in taken)
    if "_knob" in _GEAR0: _GEAR0["_knob"][0].rotation_euler = _GEAR0["_knob"][1].copy()
    gear.shutter(shutter)


def crack_rr(level=0):
    """the crack of cab.crack() mirrored onto the REAR RIGHT window (median side, where the horde is): a copy of the
    set's crack quads (same mesh and material), so cab.py stays as it is."""
    import cab
    R = cab._S["R"]
    for i, q in enumerate(R["cracks"]):
        nm = "sc04_crack_rr_%d" % (i + 1)
        o = bpy.data.objects.get(nm)
        if o is None:
            o = q.copy(); o.name = nm
            for c in q.users_collection: c.objects.link(o)
            o.parent = q.parent; o.matrix_parent_inverse = q.matrix_parent_inverse.copy()
            o.location = (-q.location.x, q.location.y, q.location.z)
            o.rotation_euler = (q.rotation_euler.x, q.rotation_euler.y, q.rotation_euler.z + math.pi)
        o.hide_render = (i + 1) != level


def prep_cab4(F, shutter=0.0, taken=(), crack=0, beacon=False, **kw):
    """scene 04 on the CAB stage: the light bar dark, gear wall and crack in a known state."""
    import x2
    G = L3.prep_cab(F, beacon=beacon, **kw)
    _actors4(F); props_off(F)
    gear_reset(shutter, taken)
    crack_rr(crack)
    P = x2.V.TYPES["pickup"]; G.a, G.w0 = P["L"] / 2, P["W"] / 2
    bpy.context.view_layer.update()
    return G


def rock(F, tc, hits, amp=0.035, yaw=0.25):
    """the truck rocks on its springs under the blows (times in shot seconds)."""
    import x2
    r = sum(math.exp(-(tc - th) / 0.12) * math.sin((tc - th) * 38.0) for th in hits if tc >= th)
    x2.move_truck(F.A, x2.TRUCK["s"], x2.TRUCK["o"] - amp * r, x2.TRUCK["yaw"] + math.radians(yaw * r))
    return r


# ---------------------------------------------------------------------------------------------- the horde on the truck
BANG = [("d_inf0", "side", 0.00, 1.55, 0.00), ("d_inf1", "side", 0.05, 0.55, 0.31), ("d_inf2", "side", -0.05, -0.45, 0.62),
        ("d_inf3", "side", 0.10, -1.45, 0.17), ("d_inf4", "side", -0.02, -2.30, 0.83), ("d_inf5", "side", 0.95, 0.05, 0.45),
        ("d_inf6", "side", 1.00, -1.90, 0.71), ("d_inf11", "side", 1.10, 1.20, 0.93), ("d_inf7", "rear", -0.85, 0.00, 0.27),
        ("d_inf8", "rear", 0.25, 0.05, 0.58), ("d_inf9", "rear", 1.15, -0.02, 0.09), ("d_inf10", "rear", 0.55, 0.95, 0.40)]


def bang_spot(F, G, side, u, v):
    """(world loc, facing degrees) of a body against the truck: side = "side" (median side, u = out from the panel,
    v = along it) or "rear" (u = across, v = back from the tailgate)."""
    if side == "side":
        p = tw(F, (G.w0 + 0.62 + u, v, 0.0)); d = tdir(F, (-1.0, 0.0, 0.0))
    else:
        p = tw(F, (u, -G.a - 0.62 - v, 0.0)); d = tdir(F, (0.0, 1.0, 0.0))
    p.z = 0.0
    return p, facing(d)


def bang(F, a, loc, face, tau, ph, view=None, s=None, expr="lunging", rate=6.0):
    """one body beating on a panel with both claws, out of step with the others (two beats a second, on twos)."""
    k = int((tau + ph) * rate * 2) % 4
    up_r, up_l = (-0.52 if k < 2 else -0.22), (-0.22 if k < 2 else -0.52)
    stand(a, loc, face=face, view=view, s=s, expr=expr, blink=0, legs="wide", lean=10.0 + (3.0 if k % 2 == 0 else 0.0),
          head=(0, -4 if k % 2 else 2, 0.0, 0.0),
          arm_r=dict(hand=(0.40, up_r), elbow=None, hand_shape="claw"), arm_l=dict(hand=(0.40, up_l), elbow=None, hand_shape="claw"),
          arm_n=dict(hand=(0.62, up_r + 0.08), elbow=None, hand_shape="claw"), arm_f=dict(hand=(0.55, up_l + 0.08), elbow=None, hand_shape="claw"))
    return k


# ================================================================================================ props
def red_light(loc, watts, radius=0.05, name="sc04_red"):
    """a bare red point light (the flare's glow where the flare itself is a drawing, or far away)."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = K.point(name, tuple(loc), watts, (1.0, 0.16, 0.08), radius, glossy=True)
    ob.location = Vector(loc); ob.data.energy = watts; ob.hide_render = False
    return ob


def _flare_objs():
    st = bpy.data.objects.get("sc04_flare")
    if st is None:
        st = L3._mesh("sc04_flare", "box", (0.075, 0.075, 0.55), L3._mat("sc04_flare_red", "#c8322c", 0.5))
        tip = L3._mesh("sc04_flare_tip", "ball", (0.16, 0.16, 0.20), K.emit("sc04_flare_tip_m", (1.0, 0.50, 0.42), 40.0))
        tip.parent = st; tip.matrix_parent_inverse.identity(); tip.location = (0.0, 0.0, 0.32)
        lt = K.point("sc04_flare_light", (0.0, 0.0, 0.42), 0.0, (1.0, 0.16, 0.08), 0.04, parent=st, glossy=True)
        lt.matrix_parent_inverse.identity(); lt.location = (0.0, 0.0, 0.42)
        tip.visible_shadow = False
    return st, bpy.data.objects["sc04_flare_tip"], bpy.data.objects["sc04_flare_light"]


def flare(loc, axis=(0, 0, 1), t=0.0, watts=900.0, on=True):
    """the road flare as a 3D stick: burning end along `axis`, its red light flickering."""
    from mathutils import Matrix
    st, tip, lt = _flare_objs()
    ax = Vector(axis).normalized()
    st.matrix_world = Matrix.Translation(Vector(loc)) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
    lt.data.energy = watts * flick(t) if on else 0.0
    for o in (st, tip, lt): o.hide_render = False
    tip.hide_render = not on
    return st


CREW_Y = (-1.25, 0.55)                                      # truck-local span of the barrier-side crew door (x = -w0)


def crew_door(F, ang, w0):
    """the barrier-side crew door as its own slab, hinged at its rear edge, `ang` degrees open (its front edge swings
    out toward the taxi), and the dark doorway behind it.  World-placed, hidden again by props_off()."""
    from mathutils import Matrix
    paint = bpy.data.materials.get("paint_pickup_#e9e9e6") or L3._mat("sc04_paint", "#e9e9e6", 0.35)
    glass = bpy.data.materials.get("glass_dark") or L3._mat("sc04_glass", "#0a0d12", 0.1)
    Lg = CREW_Y[1] - CREW_Y[0]
    slab = L3._mesh("sc04_cdoor_skin", "box", (0.05, Lg, 2.15), paint)
    win = L3._mesh("sc04_cdoor_win", "box", (0.05, Lg - 0.36, 0.74), glass)
    hole = L3._mesh("sc04_cdoor_hole", "box", (0.02, Lg - 0.04, 2.10), L3._mat("sc04_black", "#020203", 0.9))
    M = truck_root(F).matrix_world
    H = M @ Matrix.Translation((-(w0 + 0.045), CREW_Y[0], 0.0)) @ Matrix.Rotation(math.radians(ang), 4, "Z")
    slab.matrix_world = H @ Matrix.Translation((0.0, Lg / 2, 1.83))
    win.matrix_world = H @ Matrix.Translation((-0.014, Lg / 2, 2.45))
    hole.matrix_world = M @ Matrix.Translation((-(w0 + 0.012), (CREW_Y[0] + CREW_Y[1]) / 2, 1.83))
    for o in (slab, win, hole): o.hide_render = False
    return H


def crew_gap(F, w0, ang, k=0.5, out=0.0):
    """a world point in the door's opening: k = 0 at the hinge .. 1 at the front edge, `out` D outward from the body."""
    a = math.radians(ang); Lg = CREW_Y[1] - CREW_Y[0]
    y = CREW_Y[0] + Lg * k * math.cos(a)
    edge = Lg * k * math.sin(a)
    return tw(F, (-(w0 + 0.045) - edge * out, y, 0.0))


# ---------------------------------------------------------------------------------------------- glove cards (S102)
def _glove_imgs4(key, hand, cuff, band, seam):
    """the scene-03 glove drawing (back of a left hand, fingers up, ink outline, cool rim) in other colours."""
    if bpy.data.images.get(key + "_col") is not None: return
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    W_, H_ = 400, 640

    def shapes(d, grow, col_hand, col_cuff, col_band):
        g = grow
        d.rounded_rectangle((92 - g, 455 - g, 318 + g, 640 + g), 26, fill=col_cuff)
        if col_band: d.rectangle((92, 520, 318, 556), fill=col_band)
        d.rounded_rectangle((116 - g, 405 - g, 290 + g, 480 + g), 30, fill=col_hand)
        d.rounded_rectangle((96 - g, 238 - g, 306 + g, 440 + g), 56, fill=col_hand)
        for cx, top, w in ((122, 108, 52), (176, 66, 54), (231, 76, 54), (284, 116, 50)):
            d.rounded_rectangle((cx - w // 2 - g, top - g, cx + w // 2 + g, 300 + g), w // 2 + g, fill=col_hand)
        th = [(290, 410), (338, 330), (362, 262)]
        d.line(th, fill=col_hand, width=56 + 2 * g, joint="curve")
        for p in th[1:]: d.ellipse((p[0] - 28 - g, p[1] - 28 - g, p[0] + 28 + g, p[1] + 28 + g), fill=col_hand)
    ink = (8, 8, 10, 255)
    sil = Image.new("L", (W_, H_), 0); shapes(ImageDraw.Draw(sil), 7, 255, 255, None)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rim = sil.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.55))
    im.paste((150, 172, 214, 255), (0, 0), rim)
    shapes(d, 7, ink, ink, None)
    shapes(d, 0, hand + (255,), cuff + (255,), (band + (255,)) if band else None)
    hl = tuple(min(255, int(c * 1.45 + 18)) for c in hand) + (255,)
    for cx, top in ((122, 108), (176, 66), (231, 76), (284, 116)):
        d.line([(cx - 14, top + 30), (cx - 14, top + 120)], fill=hl, width=7)
    for x in (149, 203, 258):
        d.line([(x, 150), (x, 296)], fill=ink, width=5)
    d.arc((116, 380, 290, 470), 200, 340, fill=ink, width=5)
    if seam: d.line([(100, 520), (310, 520)], fill=seam + (255,), width=4)
    col = np.asarray(im).astype(np.float32) / 255.0
    img = bpy.data.images.new(key + "_col", W_, H_, alpha=True)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(np.ascontiguousarray(col[::-1]).ravel())
    try: img.pack()
    except Exception: pass


GLOVES = {"kong": ((50, 53, 60), (194, 85, 28), (205, 210, 214), (120, 52, 16)),       # black glove, orange cuff, reflective band
          "praew": ((86, 140, 214), (238, 238, 232), None, None)}                        # blue nitrile, the white coat's cuff


def glove(F, who, tip, up, mirror=False, k=1.0, exposure=1.9, slot=0):
    """a drawn glove card facing the lens, fingertips at `tip`, fingers along `up`; mirror = a right hand."""
    key = "sc04_glove_" + who
    nm = "%s_%d" % (key, slot)
    ob = bpy.data.objects.get(nm)
    if ob is None:
        _glove_imgs4(key, *GLOVES[who])
        m = bpy.data.materials.get(key + "_m")
        if m is None:
            m = bpy.data.materials.new(key + "_m"); m.use_nodes = True
            nt = m.node_tree; nt.nodes.clear(); N, Lk = nt.nodes, nt.links.new
            out = N.new("ShaderNodeOutputMaterial")
            tc = N.new("ShaderNodeTexImage"); tc.image = bpy.data.images[key + "_col"]; tc.extension = "CLIP"
            em = N.new("ShaderNodeEmission"); em.name = "em"; Lk(tc.outputs["Color"], em.inputs["Color"])
            tr = N.new("ShaderNodeBsdfTransparent")
            mx = N.new("ShaderNodeMixShader"); Lk(tc.outputs["Alpha"], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2])
            Lk(mx.outputs[0], out.inputs[0])
            if hasattr(m, "blend_method"): m.blend_method = "HASHED"
        me = bpy.data.meshes.new(nm)
        me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(name="UVMap")
        me.materials.append(m)
        ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob)
        ob.visible_shadow = False; ob.pass_index = 4
    uvs = [(1, 0), (0, 0), (0, 1), (1, 1)] if mirror else [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i, uv in enumerate(uvs): ob.data.uv_layers["UVMap"].data[i].uv = uv
    c = F.cam.location; tip = Vector(tip)
    nrm = (c - tip).normalized()
    u = Vector(up); u = (u - nrm * u.dot(nrm)).normalized()
    x = u.cross(nrm).normalized()
    w, h = L3.GLOVE_WH
    top = tip + u * (h * L3.GLOVE_TIP); bot = top - u * h
    for i, p in enumerate((bot - x * w / 2, bot + x * w / 2, top + x * w / 2, top - x * w / 2)):
        ob.data.vertices[i].co = p
    ob.data.update()
    ob.data.materials[0].node_tree.nodes["em"].inputs["Strength"].default_value = k / max(exposure, 1e-3)
    ob.hide_render = False
    return ob


# ================================================================================================ UND / STAIR
def prep_und(F, gate=70.0, flare_glow=True):
    """scene 04 on the UND stage (the street under the deck, the stair, and zone 2 above): light bar dark (no beacon
    spill), the flare burning where it fell, the gate open."""
    import x2, under, stair
    _actors4(F); props_off(F)
    x2.move_truck(F.A, x2.TRUCK["s"], x2.TRUCK["o"], x2.TRUCK["yaw"])
    x2.beacons(False); x2.headlights(True); x2.brake(0.0); x2.flood(False); x2.gate(gate)
    try: under.strobes(False)
    except Exception as ex: print("under.strobes", ex)
    under.fill(0.0)
    G = Geo(); G.U = under._S["U"]["anchors"]; G.T = stair._S["T"]
    try: G.x2 = F.sets["x2"]["anchors"]
    except Exception: G.x2 = x2._S.get("R", {}).get("anchors", {})
    G.zg = G.U["ground_z"]; G.g = Vector(G.U["group_mark"])
    F.d_geo = G
    if flare_glow and G.x2.get("flare_land"):
        fl = Vector(G.x2["flare_land"]) + Vector((1.0, 0.4, 0.35))
        red_light(fl, 2600.0, 0.06, "sc04_red_deck")
    return G


def post_und(exposure=2.05, expo=1.15, flat=None, **kw):
    """UND post (sets.post) with the scene's exterior lift; the dark-set flat of sets.post is replaced by a brighter one
    (12-04 readability) unless the shot gives its own."""
    d = sets.post("UND", exposure=exposure, **kw); d.pop("flat", None)
    return lift(d, "x", expo, None, **dict(dict(AMB=0.50, GLOW=0.20), **(flat or {})))


def stair_route(G, flights=2):
    """the treads and landings from the gate landing down (world points, top to bottom)."""
    T = G.T; pts = []
    for k in range(flights):
        pts.append(Vector(T["landings"][k])); pts += [Vector(p) for p in T["treads"][k]]
    pts.append(Vector(T["landings"][flights]))
    return pts


def stair_step(F, act, pts, n, expr="scared", rise=0.30, posefn=None, **pose):
    """the actor planted on the stair at step n (float: between points), the trailing foot on the tread above."""
    i = max(0, min(len(pts) - 2, int(math.floor(n))))
    f = max(0.0, min(1.0, n - i))
    p = pts[i].lerp(pts[i + 1], smooth(f))
    d = pts[i + 1] - pts[i]; d.z = 0.0
    if d.length < 1e-6: d = Vector((0.0, -1.0, 0.0))
    fd = facing(d.normalized())
    rel = B.rel_side(F, p, fd); s = -1 if rel > 0 else 1
    sc = act.a.sc; ru = rise / sc
    lead = int(math.floor(n)) % 2
    fn, ff = (s * 0.30, 0.0), (-s * 0.28, -ru)
    if lead: fn, ff = ff, fn
    pp = dict(expr=expr, blink=0, lean=8.0, legs=dict(foot_n=fn, foot_f=ff), arm_n="down", arm_f="down")
    pp.update(pose)
    if posefn is not None: pp.update(posefn(s))
    act.set(loc=tuple(p), face=fd, view="side", s=s, **pp); act.a.walk_lock = 90.0 if rel >= 0 else -90.0
    return p


class _Walk:
    """gait8's walk with the root() that seq_put reads."""

    def __init__(self, spec, **kw):
        self.g = gait9.gait8.Gait(spec, "walk", **kw); self.v = self.g.v

    def root(self, t):
        return (self.g.root_x(t), 0.0)

    def pose(self, t, s=1, view="side", base=None):
        return self.g.pose(t, s=s, view=view, base=base)


def walk_cyc(spec, **kw):
    return _Walk(spec, **kw)


# ================================================================================================ UND: the four at the stair foot
def marks(G):
    """where the four stand after the stair (S112-S119), world: Kong and Praew face each other along +s, Tos a step apart
    on the open side, James behind Praew.  Every camera of the scene stays on the +x (under-deck) side of that line."""
    g = Vector(G.g); g.z = G.zg
    return dict(kong=g.copy(), praew=g + Vector((-0.35, 1.15, 0.0)), tos=g + Vector((0.85, -1.25, 0.0)),
                james=g + Vector((-1.05, 2.10, 0.0)))


def key_light(loc, watts, colour=(1.0, 0.84, 0.66), radius=0.25, name="sc04_key"):
    """a soft point key for the close shots under the deck (the stair-foot lamp's side); props_off hides it per shot."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = K.point(name, tuple(loc), watts, colour, radius, glossy=True)
    ob.location = Vector(loc); ob.data.energy = watts; ob.data.color = colour; ob.hide_render = False
    ob.data.shadow_soft_size = radius                       # wk7: every call (a reused light kept the first caller's radius)
    return ob


def orbit(p, fd, ang, dist, h):
    """a camera point `dist` from p, `ang` degrees off the facing fd toward +x (the camera side), at height h."""
    a = math.radians(ang); f = Vector((fd.x, fd.y, 0.0)).normalized()
    r = Vector((f.y, -f.x, 0.0))
    if r.x < 0: r = -r
    v = f * math.cos(a) + r * math.sin(a)
    return Vector((p.x, p.y, 0.0)) + v * dist + Vector((0.0, 0.0, p.z + h))
