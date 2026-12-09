"""sc03_lib.py -- small library of scene 03 (S062-S097).  Every sNNN.py of this folder loads it with _lib() and lists
L.DEPS.  Nothing in the shared modules changes: the scene-02 helpers (seq_put, take_cached, roof_take, sils, hold,
hang_cutter ...) are used through the scene-02 library module (shots/sc02/s050.py, loaded as "sc02c_lib").

Geography.  X1s (S062-S076): traffic runs +y (north); the rescue truck stands on the shoulder at (-19.3, 21), the sedan
lies on its side 26 D behind it at y -9 .. -1 with its empty windscreen frame to the north-west; the horde comes from
the south.  CAB (S077-S097): the same truck with its cab interior; S077-S080 where the hook parked it ("home"),
S081-S097 at zone 2 (s 194) in front of the box truck.  Seats: Kong drv (right-hand drive), James pas, Tos rr, Praew rl.
Views: actors are set with view=None wherever possible, so the drawing (front / q / side / back) follows where the
character really faces relative to the lens.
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


B = _load("sc02c_lib", os.path.abspath(os.path.join(HERE, "..", "sc02", "s050.py")))
import sets
sets.register()
import core as K
D8, D9, gait9, CT, ST, stage_ep = B.D8, B.D9, B.gait9, B.CT, B.ST, B.stage_ep
DEPS = [LIBF, B.LIBF, B.sc02_faces.FILE]

# ================================================================================================ cast
B._adder("d_kong", "kong_ep1_03", ST.KONG_H, 300)
B._adder("d_praew", "praew_wet", D9.HEIGHTS["praew"], 300)
B._adder("d_tos", "tos_wet", D9.HEIGHTS["tos"], 300)
B._adder("d_james", "james_wet", D9.HEIGHTS["james"], 300)
B._adder("d_jun", "crew_infected", ST.CREW_H, 300)
for _i in range(14):
    B._adder("d_inf%d" % _i, D9.infected(_i), None, 200)
INF = ["d_inf%d" % i for i in range(14)]
LIVING = list(B.CAST_CROWD)
PRINC = ("d_kong", "d_praew", "d_tos", "d_james", "d_jun")
NORTH, SOUTH = Vector((0.0, 1.0, 0.0)), Vector((0.0, -1.0, 0.0))
RIM = (0.55, 0.62, 1.0)


class Geo:
    pass


def clock(F, t):
    """(pose clock on twos, camera clock on ones, stage time on twos), seconds from the shot's first frame."""
    t0 = T0(F); tt = C.on_twos(t)
    return tt - t0, t - t0, tt


def always(F):
    F.door(B.DOOR_OPEN)
    for a in (F.kong, F.crew, F.drv, F.drv_out): a.hide()
    for e in F.extras: e.hide()


def _actors(F):
    for a in F.cast:
        if a.name in PRINC: a.a.pitch_override = 0.0
        elif a.name.startswith(("d_", "c_")): a.a.pitch_override = None


def _props_off(F):
    for ob in bpy.data.objects:
        if ob.name.startswith("sc03_"): ob.hide_render = True


def fin(F, at, acts=(), glow=0.22):
    """late(): no work lamp in this scene, one cast shadow per actor, a thin cool rim on the principals."""
    if once(F):
        B.no_lamp(F)
        F.shadows(Vector(at))
    for a in acts:
        if a.visible: a.a.set_glow(RIM, glow)


def top(F, x, y, floor=0.0):
    """surface height at (x, y): ray cast down, light cones / rain / puppets are not surfaces."""
    dg = bpy.context.evaluated_depsgraph_get()
    bad = ("beam", "steam", "cone", "rain", "shaft", "glow", "halo", "smoke", "spark", "fog", "x1_burst", "_sil")
    o = Vector((x, y, 9.0))
    for _ in range(64):                                     # 12-04: was 8, used up by a puppet's own stacked cards
        hit, loc, nrm, i, ob, m = F.sc.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit: break
        if ob is not None and (any(b in ob.name.lower() for b in bad) or ob.pass_index == 2 or not ob.visible_camera):
            o = loc + Vector((0, 0, -0.01)); continue
        return max(floor, loc.z)
    return floor


def deck_clear(F, x, y, r=0.45):
    """B.deck_clear with 64 steps through skipped objects (12-04: its 6 were used up by stacked puppet cards)."""
    dg = bpy.context.evaluated_depsgraph_get()
    bad = ("beam", "steam", "cone", "rain", "shaft", "glow", "halo", "smoke", "spark", "fog", "x1_burst", "_sil")
    for dx, dy in ((0, 0), (r, 0), (-r, 0), (0, r), (0, -r)):
        o = Vector((x + dx, y + dy, 7.0))
        for _ in range(64):
            hit, loc, nrm, i, ob, m = F.sc.ray_cast(dg, o, Vector((0, 0, -1)))
            if not hit: break
            if ob is not None and (any(b in ob.name.lower() for b in bad) or ob.pass_index == 2 or not ob.visible_camera):
                o = loc + Vector((0, 0, -0.01)); continue
            if loc.z > 0.35: return False
            break
    return True


def path_clear(F, x, y0, y1, step=1.5):
    y = min(y0, y1)
    while y <= max(y0, y1):
        if not deck_clear(F, x, y, 0.4): return False
        y += step
    return True


# ================================================================================================ puppets
def vs(F, loc, face):
    """the drawing the stage will pick for an actor at loc facing `face` (camera must be set): (view, s)."""
    rel = B.rel_side(F, loc, face)
    return ST.S8.view_for(rel), (-1 if rel > 0.5 else 1)


def face_to(a, b):
    d = Vector(b) - Vector(a)
    return math.degrees(math.atan2(d.x, -d.y))


def stand(act, loc, to=None, face=None, view=None, s=None, **pose):
    if face is None: face = face_to(loc, to)
    p = dict(legs="stand"); p.update(pose)
    act.set(loc=tuple(loc), face=face, view=view, s=s, **p); act.a.walk_lock = None
    return act


def both(a, b=None):
    b = a if b is None else b
    return dict(arm_n=a, arm_f=b, arm_r=a, arm_l=b)


def hand_keys(v, s, anat):
    """(arm key, prop key) of Kong's anatomical `anat` hand ("R": the cutter, "L": the phone or the free hand) in drawing
    v, s, by draw9's own rule (label_of): the front drawing's limb labels are anatomical; back, q, side and qb swap them,
    and the near limb is labelled "L" when s > 0 (a figure facing screen-right shows its RIGHT side).  The rule of
    sc05_lib.hand_keys.  (Scene 02's hang_cutter puts the cutter on the far arm facing right and the near arm facing
    left: the anatomical LEFT hand in every drawing but the front one.)"""
    lab = D9.label_of(anat, v, s, back=(v == "back"))
    if v in ("front", "back"):
        return "arm_" + lab.lower(), "prop_" + lab.lower()
    near = "L" if s > 0 else "R"
    return ("arm_n", "prop_n") if lab == near else ("arm_f", "prop_f")


def cutter_hand(v, s):
    """the cutter hanging from Kong's anatomical RIGHT hand in drawing v, s: scene 02's hanging-cutter arm and prop (its
    front drawing) on the keys of hand_keys."""
    hc = B.hang_cutter("front", 1)                         # {arm_r: the hanging-cutter arm, prop_r: the cutter}
    ak, pk = hand_keys(v, s, "R")
    return {ak: hc["arm_r"], pk: hc["prop_r"]}


def kong_cut(F, loc, face, free="down"):
    """Kong with the cutter hanging from his right hand and the left hand `free`, in whatever drawing the lens gets:
    (view, s, pose keys).  12-04 hand audit: the keys come from hand_keys (scene 05's rule); with scene 02's hang_cutter
    keys the cutter was in his LEFT hand in every q / side / qb / back drawing (S062, S068, S110, S112, S114, S115)."""
    v, s = vs(F, loc, face)
    d = cutter_hand(v, s)
    d[hand_keys(v, s, "L")[0]] = free
    return v, s, d


def run(F, act, who, tau, start, d, phase=0.0, key=None, upd=None, sprint=False, style=None, seed=None):
    k = key or act.name
    if sprint:
        cyc = B.take_cached(F, k, lambda: gait9.Sprint(act.a.spec, phase=phase, style=style, seed=seed))
    else:
        cyc = B.take_cached(F, k, lambda: gait9.Run(act.a.spec, who, phase=phase))
    return B.seq_put(F, act, cyc, tau, Vector(start), d, view="side", upd=upd), cyc


def haul(F, tau, loc=None, k=1.0, expr="focused", **kw):
    """Praew braced at the sedan's empty windscreen frame, hauling on Tos's arms in heaves (feet planted)."""
    G = F.d_geo; a = F.d_praew
    loc = Vector(loc) if loc is not None else G.pm
    h = 0.5 - 0.5 * math.cos(2 * math.pi * tau / 0.75)
    pose = dict(expr=expr, blink=0, legs="wide", lean=-9.0 - 9.0 * h * k, hip=(0.0, 0.08 + 0.06 * h),
                arm_n=dict(hand=(0.60 - 0.10 * h, 0.44), elbow=None, hand_shape="grip"),
                arm_f=dict(hand=(0.54 - 0.10 * h, 0.52), elbow=None, hand_shape="grip"),
                arm_r=dict(hand=(-0.20, 0.56 - 0.07 * h), elbow=None, hand_shape="grip"),
                arm_l=dict(hand=(0.20, 0.56 - 0.07 * h), elbow=None, hand_shape="grip"))
    pose.update(kw)
    stand(a, loc, to=G.ws, **pose)
    return h


def roll(act, deg, about=0.0):
    """late(): the whole card stack rolled in its own plane about a point `about` (fraction of the height) up its axis."""
    a = act.a
    e = a.pivot.rotation_euler
    a.pivot.rotation_euler = (e[0], math.radians(deg), e[2])
    c = Vector((0, 0, about * a.height))
    a.pivot.location = c - (a.pivot.rotation_euler.to_matrix() @ c)


def hip_frac(act):
    return (act.a.spec["legs"] + 0.06) * act.a.sc / act.a.height


def tos_pulled(F, hips, expr="panicked", s=1, **kw):
    """Tos half out of the windscreen frame: the cast's `pulled` drawing; late() rolls the card about the hips and the
    legs (inside the car) are not drawn."""
    a = F.d_tos
    p = D9.poses(a.a.spec, "pulled", s=s, expr=expr)
    p.pop("view", None); p.pop("s", None); p["blink"] = 0
    p.update(kw)
    hh = (a.a.spec["legs"] + 0.06) * a.a.sc
    loc = Vector(hips) - Vector((0, 0, hh))
    c = F.cam.location
    a.set(loc=tuple(loc), face=face_to(loc, (c.x, c.y, 0.0)), view="q", s=s, **p); a.a.walk_lock = None
    return loc


def tos_late(F, deg):
    a = F.d_tos
    if not a.visible: return
    roll(a, deg, hip_frac(a))
    for nm, ob in a.a.cards.items():
        if any(k in nm for k in ("leg", "boot", "foot", "shoe")): ob.hide_render = True


def rolled_world(F, act, hips, xy, deg, lz=2.5):
    """figure point xy (x right, y down, D) of the camera-facing card whose hips are at `hips`, after tos_late(F, deg)
    rolled it about the hips -> world (12-04: hands that really meet)."""
    a = act.a; sc = a.sc
    r, nn = B.card_axes(F, hips)
    hh = (a.spec["legs"] + 0.06) * sc
    u, w = xy[0] * sc, -xy[1] * sc - hh
    th = math.radians(deg)
    return Vector(hips) + r * (u * math.cos(th) + w * math.sin(th)) + Z(-u * math.sin(th) + w * math.cos(th)) + nn * (lz * a.gap * sc)


def jump_take(spec, h, dx=2.6):
    """James off a car boot (h D above the road): anticipation crouch, five frames of air, landing crouch, two steps."""
    root = B.keys([(0.0, 0.0, h), (0.30, 0.05, h), (0.42, 0.40, h + 0.10), (0.63, dx - 0.20, 0.0), (0.95, dx + 0.25, 0.0),
                   (1.25, dx + 1.45, 0.0), (1.70, dx + 3.60, 0.0)])
    feet = {"n": [(0.0, 0.42, 0.32, h), (0.63, 1.10, dx + 0.30, 0.0), (1.36, 1.56, dx + 2.75, 0.0)],
            "f": [(0.0, 0.40, -0.22, h), (0.65, 0.95, dx - 0.30, 0.0), (1.15, 1.38, dx + 1.50, 0.0), (1.62, 1.70, dx + 4.0, 0.0)]}
    cr = B.keys([(0.0, 0.05), (0.30, 0.50), (0.42, 0.05), (0.63, 0.10), (0.74, 0.62), (0.95, 0.30), (1.25, 0.12), (1.7, 0.10)])

    def act(t, p, s):
        air = 0.40 < t < 0.65
        if t < 0.40:
            p["lean"] = 8.0 + 16.0 * smooth(t / 0.40)
            p["arm_n"] = dict(hand=(-0.35, 0.55), elbow=1); p["arm_f"] = dict(hand=(-0.25, 0.60), elbow=1)
        elif air:
            p["lean"] = 14.0
            p["arm_n"] = dict(hand=(0.55, -0.45), elbow=None, hand_shape="open"); p["arm_f"] = dict(hand=(0.35, -0.60), elbow=None, hand_shape="open")
        elif t < 0.98:
            p["lean"] = 22.0
            p["arm_n"] = dict(hand=(0.50, 0.55), elbow=None, hand_shape="open"); p["arm_f"] = dict(hand=(0.30, 0.62), elbow=None, hand_shape="open")
        else:
            w = math.sin((t - 0.98) * 2 * math.pi / 0.56)
            p["lean"] = 16.0
            p["arm_n"] = dict(hand=(0.20 + 0.30 * w, 0.52), elbow=-1); p["arm_f"] = dict(hand=(0.20 - 0.30 * w, 0.52), elbow=-1)
        p.setdefault("expr", "terrified")
    return gait9.Seq(spec, 1.70, lambda t: root(t), feet, act, lift=0.35, crouch=lambda t: cr(t)[0])


# ================================================================================================ crowd
def horde(F, tau, rows, stop_y=None, expr=None):
    """infected sprinting north on straight lines.  rows = [(cast key, x, y at the first frame, phase)]; a runner whose
    line is not clear road is left out (checked once per shot by ray casts on the static jam)."""
    for key, x, y0, ph in rows:
        a = getattr(F, key, None)
        if a is None: continue
        ok = B.take_cached(F, "ok_" + key, lambda x=x, y0=y0: path_clear(F, x, y0, (stop_y if stop_y is not None else y0 + 30.0)))
        if not ok:
            a.hide(); continue
        cyc = B.take_cached(F, key, lambda a=a, ph=ph, key=key: gait9.Sprint(a.a.spec, phase=ph, seed=sum(ord(c) for c in key)))
        tg = tau
        if stop_y is not None:
            tg = min(tau, max(0.0, (stop_y - y0) / (cyc.v * a.a.sc)))
        upd = dict(blink=0)
        if expr: upd["expr"] = expr
        B.seq_put(F, a, cyc, tg, Vector((x, y0, 0.0)), NORTH, view="side", upd=upd)


def sil_row(F, tt, tau, rows):
    for sl, (x, y0) in zip(B.sils(F), rows):
        sl.frame(tt, (x, y0 + sl.run.v * sl.sc * tau, 0.0), F.cam)


# ================================================================================================ X1s
def prep_x1s(F):
    import x1
    R = F.sets
    x1.alarm(True)
    G = Geo(); G.A = R["x1"]["anchors"]; G.S = R["sedan"]["anchors"]
    V = lambda k: Vector(G.S[k])
    G.ws, G.nose, G.pm, G.km = V("windscreen"), V("nose"), V("praew_mark"), V("kong_mark")
    G.tin, G.tout, G.gap, G.flank = V("tos_inside"), V("tos_out"), V("door_gap"), V("upper_flank")
    G.nws = V("out_windscreen")
    G.pm.z = 0.0
    F.d_geo = G
    _actors(F); _props_off(F)
    return G


def cutter_rig(F, tip, toward=(-0.92, 0.38)):
    """the hook's modelled cutter (and its S08 macro camera) turned about the jaw point and put at `tip`: returns the
    rotation that maps the hook's offsets (F.fwd, F.right) to this staging."""
    from mathutils import Matrix
    cu = F.cutter
    jaw0 = Vector(F.A["cutter_jaw"])
    off0 = F.fwd * 1.95 + F.right * 1.70
    th = math.atan2(toward[1], toward[0]) - math.atan2(off0.y, off0.x)
    R = Matrix.Rotation(th, 4, "Z")
    if cu is not None:
        for o, m0 in F._moved:
            if o is cu: M0 = m0; break
        else:
            bpy.context.view_layer.update(); M0 = cu.matrix_world.copy(); F._moved.append((cu, M0))
        cu.matrix_world = Matrix.Translation(Vector(tip)) @ R @ Matrix.Translation(-jaw0) @ M0
        bpy.context.view_layer.update()
    return R.to_3x3()


# ================================================================================================ props (scene 03 only)
def _mat(name, col, rough=0.5):
    return K.simple(name, col, rough, 0.0, 0.0)


def _mesh(name, kind, size, mat, idx=4):
    import bmesh
    ob = bpy.data.objects.get(name)
    if ob is not None: return ob
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    if kind == "box": bmesh.ops.create_cube(bm, size=1.0)
    else: bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.5)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    if kind != "box":
        for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.pass_index = idx; ob.hide_render = True
    return ob


def truck_root(F):
    return bpy.data.objects[F.A["rescue_truck"]]


def tw(F, p):
    return truck_root(F).matrix_world @ Vector(p)


def tdir(F, v):
    return (truck_root(F).matrix_world.to_3x3() @ Vector(v)).normalized()


DOOR_Y = (-0.45, 1.45)                                     # truck-local span of the driver's door (east side, x = +1.52)


def door(F, ang):
    """S077: the driver's door of the pickup as its own slab, hinged at the front edge (ang degrees open), and the dark
    doorway behind it.  World-placed (not parented), so cab.exterior() never shows it in another shot."""
    from mathutils import Matrix
    paint = bpy.data.materials.get("paint_pickup_#e9e9e6") or _mat("sc03_paint", "#e9e9e6", 0.35)
    glass = bpy.data.materials.get("glass_dark") or _mat("sc03_glass", "#0a0d12", 0.1)
    L = DOOR_Y[1] - DOOR_Y[0]
    slab = _mesh("sc03_door_skin", "box", (0.05, L, 2.15), paint)
    win = _mesh("sc03_door_win", "box", (0.05, L - 0.36, 0.74), glass)
    hole = _mesh("sc03_door_hole", "box", (0.02, L - 0.04, 2.10), _mat("sc03_black", "#020203", 0.9))
    M = truck_root(F).matrix_world
    H = M @ Matrix.Translation((1.565, DOOR_Y[1], 0.0)) @ Matrix.Rotation(math.radians(ang), 4, "Z")
    slab.matrix_world = H @ Matrix.Translation((0.0, -L / 2, 1.83))
    win.matrix_world = H @ Matrix.Translation((0.014, -L / 2, 2.45))
    hole.matrix_world = M @ Matrix.Translation((1.532, (DOOR_Y[0] + DOOR_Y[1]) / 2, 1.83))
    for o in (slab, win, hole): o.hide_render = False


def finger(F, tip, d, palm=False):
    """S084 / S089: Kong's black glove at the console: a finger (or the flat of the hand) whose tip is at `tip`,
    pointing along d."""
    from mathutils import Matrix
    mat = _mat("sc03_glove", "#16171a", 0.55)
    d = Vector(d).normalized()
    q = d.to_track_quat("Y", "Z").to_matrix().to_4x4()
    fg = _mesh("sc03_finger3", "ball", (0.034, 0.15, 0.032), mat)
    hd = _mesh("sc03_hand3", "ball", (0.105, 0.15, 0.058), mat)
    cuff = _mesh("sc03_cuff3", "ball", (0.10, 0.13, 0.075), _mat("sc03_sleeve", "#c2551c", 0.7))
    tip = Vector(tip)
    if palm:
        fg.hide_render = True; back = 0.11
    else:
        fg.matrix_world = Matrix.Translation(tip - d * 0.14) @ q; fg.hide_render = False; back = 0.37
    hd.matrix_world = Matrix.Translation(tip - d * back) @ q; hd.hide_render = False
    cuff.matrix_world = Matrix.Translation(tip - d * (back + 0.24)) @ q; cuff.hide_render = False


GLOVE_WH = (0.235, 0.376)                                   # m: the glove card (fingertips at the top)
GLOVE_TIP = 64.0 / 640.0                                    # fingertip line, fraction of the card height from the top


def _glove_imgs():
    """12-04: Kong's black glove (back of the left hand, fingers up) with the orange cuff and its reflective band, drawn
    in the puppets' manner (ink outline, flat fills, cool rim) -- the S089 hand that read as a dark blob.  Two images
    made in memory: colour and the fingertip mask the switch lamp lights."""
    if bpy.data.images.get("sc03_glove_col") is not None: return
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    W_, H_ = 400, 640
    def shapes(d, grow, col_hand, col_cuff, col_band):
        g = grow
        d.rounded_rectangle((92 - g, 455 - g, 318 + g, 640 + g), 26, fill=col_cuff)            # sleeve cuff
        if col_band: d.rectangle((92, 520, 318, 556), fill=col_band)                         # reflective band
        d.rounded_rectangle((116 - g, 405 - g, 290 + g, 480 + g), 30, fill=col_hand)           # wrist of the glove
        d.rounded_rectangle((96 - g, 238 - g, 306 + g, 440 + g), 56, fill=col_hand)            # back of the hand
        for cx, top, w in ((122, 108, 52), (176, 66, 54), (231, 76, 54), (284, 116, 50)):    # fingers
            d.rounded_rectangle((cx - w // 2 - g, top - g, cx + w // 2 + g, 300 + g), w // 2 + g, fill=col_hand)
        th = [(290, 410), (338, 330), (362, 262)]                                            # thumb, angled out
        d.line(th, fill=col_hand, width=56 + 2 * g, joint="curve")
        for p in th[1:]: d.ellipse((p[0] - 28 - g, p[1] - 28 - g, p[0] + 28 + g, p[1] + 28 + g), fill=col_hand)
    ink = (8, 8, 10, 255)
    sil = Image.new("L", (W_, H_), 0); shapes(ImageDraw.Draw(sil), 7, 255, 255, None)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rim = sil.filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.55))
    im.paste((150, 172, 214, 255), (0, 0), rim)                                               # cool rim glow
    shapes(d, 7, ink, ink, None)                                                             # ink outline
    shapes(d, 0, (50, 53, 60, 255), (194, 85, 28, 255), (205, 210, 214, 255))
    for cx, top in ((122, 108), (176, 66), (231, 76), (284, 116)):                         # knuckle + edge highlights
        d.line([(cx - 14, top + 30), (cx - 14, top + 120)], fill=(92, 98, 110, 255), width=7)
        d.ellipse((cx - 16, 262, cx + 14, 286), fill=(80, 86, 97, 255))
    for x in (149, 203, 258):                                                                 # finger gaps
        d.line([(x, 150), (x, 296)], fill=ink, width=5)
    d.arc((116, 380, 290, 470), 200, 340, fill=ink, width=5)                                  # glove wrist seam
    d.line([(100, 520), (310, 520)], fill=(120, 52, 16, 255), width=4)
    d.line([(100, 556), (310, 556)], fill=(120, 52, 16, 255), width=4)
    col = np.asarray(im).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:H_, 0:W_]
    m = np.clip(1.0 - np.hypot((xx - 200) / 230.0, (yy - 70) / 200.0), 0, 1) ** 1.4
    mask = np.dstack([m, m, m, np.ones_like(m)]).astype(np.float32)
    for name, arr, cs in (("sc03_glove_col", col, "sRGB"), ("sc03_glove_mask", mask, "Non-Color")):
        img = bpy.data.images.new(name, W_, H_, alpha=True)
        img.colorspace_settings.name = cs
        img.pixels.foreach_set(np.ascontiguousarray(arr[::-1]).ravel())
        try: img.pack()
        except Exception: pass


def _glove_mat():
    m = bpy.data.materials.get("sc03_glove_card")
    if m is not None: return m
    _glove_imgs()
    m = bpy.data.materials.new("sc03_glove_card"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N, Lk = nt.nodes, nt.links.new
    out = N.new("ShaderNodeOutputMaterial")
    tc = N.new("ShaderNodeTexImage"); tc.image = bpy.data.images["sc03_glove_col"]; tc.extension = "CLIP"
    tm = N.new("ShaderNodeTexImage"); tm.image = bpy.data.images["sc03_glove_mask"]; tm.extension = "CLIP"
    lamp = N.new("ShaderNodeRGB"); lamp.name = "lamp"; lamp.outputs[0].default_value = (1.0, 0.10, 0.05, 1.0)
    lk = N.new("ShaderNodeValue"); lk.name = "lamp_k"; lk.outputs[0].default_value = 0.0
    m1 = N.new("ShaderNodeVectorMath"); m1.operation = "MULTIPLY"; Lk(tm.outputs["Color"], m1.inputs[0]); Lk(lamp.outputs[0], m1.inputs[1])
    m2 = N.new("ShaderNodeVectorMath"); m2.operation = "SCALE"; Lk(m1.outputs[0], m2.inputs[0]); Lk(lk.outputs[0], m2.inputs["Scale"])
    m3 = N.new("ShaderNodeVectorMath"); m3.operation = "MULTIPLY"; Lk(m2.outputs[0], m3.inputs[0]); Lk(tc.outputs["Color"], m3.inputs[1])
    m4 = N.new("ShaderNodeVectorMath"); m4.operation = "ADD"; Lk(tc.outputs["Color"], m4.inputs[0]); Lk(m3.outputs[0], m4.inputs[1])
    m5 = N.new("ShaderNodeVectorMath"); m5.operation = "MULTIPLY_ADD"                       # + lamp light on the dark glove itself
    Lk(m2.outputs[0], m5.inputs[0]); m5.inputs[1].default_value = (0.35, 0.35, 0.35); Lk(m4.outputs[0], m5.inputs[2])
    em = N.new("ShaderNodeEmission"); em.name = "em"; Lk(m5.outputs[0], em.inputs["Color"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); Lk(tc.outputs["Alpha"], mx.inputs[0]); Lk(tr.outputs[0], mx.inputs[1]); Lk(em.outputs[0], mx.inputs[2])
    Lk(mx.outputs[0], out.inputs[0])
    if hasattr(m, "blend_method"): m.blend_method = "HASHED"
    return m


def glove_card(F, tip, up, lamp=0.0, k=1.0, exposure=1.9):
    """the drawn glove card facing the lens, fingertips at `tip`, fingers along `up` (projected into the picture
    plane); lamp = 0..1 red light of the switch LED on the fingertips; k = brightness (the card is self-lit like the
    puppets' floor: strength k / exposure)."""
    ob = bpy.data.objects.get("sc03_glovecard")
    if ob is None:
        me = bpy.data.meshes.new("sc03_glovecard")
        me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [], [(0, 1, 2, 3)])
        me.uv_layers.new(name="UVMap")
        for i, uv in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): me.uv_layers["UVMap"].data[i].uv = uv
        me.materials.append(_glove_mat())
        ob = bpy.data.objects.new("sc03_glovecard", me); bpy.context.scene.collection.objects.link(ob)
        ob.visible_shadow = False; ob.pass_index = 4
    c = F.cam.location; tip = Vector(tip)
    nrm = (c - tip).normalized()
    u = Vector(up); u = (u - nrm * u.dot(nrm)).normalized()
    x = u.cross(nrm).normalized()
    w, h = GLOVE_WH
    top = tip + u * (h * GLOVE_TIP); bot = top - u * h
    for i, p in enumerate((bot - x * w / 2, bot + x * w / 2, top + x * w / 2, top - x * w / 2)):
        ob.data.vertices[i].co = p
    ob.data.update()
    nt = ob.data.materials[0].node_tree
    nt.nodes["lamp_k"].outputs[0].default_value = lamp
    nt.nodes["em"].inputs["Strength"].default_value = k / max(exposure, 1e-3)
    ob.hide_render = False
    return ob


def bar(F, at, x_dir, length=1.7, tilt=8.0):
    """S066: the buckled edge of the door frame across Tos (sedan red, scraped)."""
    from mathutils import Matrix
    ob = _mesh("sc03_bar", "box", (1.0, 0.10, 0.20), _mat("sc03_sedan_red", "#5a1418", 0.45))
    x = Vector(x_dir).normalized()
    q = x.to_track_quat("X", "Z").to_matrix().to_4x4()
    ob.matrix_world = Matrix.Translation(Vector(at)) @ q @ Matrix.Rotation(math.radians(tilt), 4, "Y") @ Matrix.Scale(length, 4, (1, 0, 0))
    ob.hide_render = False


def hide_car(F, tag):
    """leave one jam car out of this shot (the camera stands where it is); begin() brings it back."""
    names = [o.name for o in bpy.data.objects if o.parent is None and tag in o.name]
    F.hide_roots(names)
    return names


# ================================================================================================ CAB / X2
_CLOC = {}
HOME = "home"


def cabM():
    import cab
    return cab._S["R"]["root"].matrix_world


def cw(p):
    return cabM() @ Vector(p)


def cdir(v):
    return (cabM().to_3x3() @ Vector(v)).normalized()


def ca(name):
    """a cab anchor at the truck's present place (cab.py stores them for the truck at zone 2)."""
    return cabM() @ _CLOC[name]


def home_pose(F):
    import x2
    M = x2._S["home"]
    s = M.translation.y
    return s, M.translation.x, M.to_euler().z - x2.X.heading(s)


def prep_cab(F, truck="x2", ext=False, beacon=True, siren=False, head=True, brake=0.0, fog=0.0, fogwin="driver", wip=None, radio=True):
    """every set switch of X2 / CAB is put in a known state (Stage.begin() does not reset them)."""
    import x2, cab, gear
    A = F.A
    _actors(F); _props_off(F)
    x2.move_truck(A, x2.TRUCK["s"], x2.TRUCK["o"], x2.TRUCK["yaw"])
    if not _CLOC:
        Mi = cabM().inverted()
        for k, v in cab._S["R"]["anchors"].items():
            if k not in ("fwd", "right") and hasattr(v, "__len__") and len(v) == 3: _CLOC[k] = Mi @ Vector(v)
    if truck == HOME: x2.truck_home(A)
    elif truck != "x2": x2.move_truck(A, *truck)
    cab.exterior(bool(ext))
    x2.beacons(bool(beacon)); x2.headlights(bool(head)); x2.brake(brake); x2.flood(False); x2.gate(0.0)
    cab.switch("beacon", bool(beacon)); cab.switch("siren", bool(siren)); cab.switch("radio", bool(radio))
    try: cab.switch("flood", False)
    except Exception: pass
    cab.wipers(wip); cab.mirror(None); cab.fog(fog, fogwin); cab.crack(0); cab.dome(False); cab.ambient()
    try: gear.shutter(0.0)
    except Exception as ex: print("gear.shutter", ex)
    cab.clear_shoulder(24.0, 70.0)
    bpy.context.view_layer.update()
    G = Geo(); G.x2 = F.sets["x2"]["anchors"]
    G.FL, G.CUSH = cab.F, cab.CUSH
    F.d_geo = G
    return G


WHEEL = dict(arm_r=dict(hand=(-0.22, 0.42), elbow=None, hand_shape="grip"), arm_l=dict(hand=(0.22, 0.42), elbow=None, hand_shape="grip"),
             arm_n="wheel", arm_f="wheel")


def seat(F, act, name, view=None, s=None, **pose):
    import cab
    legs = (act.a.spec["legs"] + 0.06) * act.a.sc
    p = dict(legs=dict(seated=True), arm_r="lap", arm_l="lap", arm_n="lap", arm_f="lap", blink=0)
    p.update(pose)
    act.a.pitch_override = 0.0
    act.set(loc=cab.seat(name, legs), face=facing(cdir((0, 1, 0))), view=view, s=s, **p); act.a.walk_lock = None
    return act


def lean_in(F, act, xy, view=None, s=None, **pose):
    """a rear passenger leaning forward between the front seats (cab-local x, y of the hips)."""
    import cab
    legs = (act.a.spec["legs"] + 0.06) * act.a.sc
    p = dict(legs=dict(seated=True), arm_r="lap", arm_l="lap", arm_n="lap", arm_f="lap", blink=0, lean=10)
    p.update(pose)
    act.a.pitch_override = 0.0
    act.set(loc=tuple(cw((xy[0], xy[1], cab.CUSH + 0.17 - legs))), face=facing(cdir((0, 1, 0))), view=view, s=s, **p); act.a.walk_lock = None
    return act


def head_at(name, dz=0.0):
    import cab
    x, y = cab.SEATS[name]
    return cw((x, y + 0.30, cab.CUSH + 1.42 + dz))


def post_cab(exposure=1.8, lift_kind="c", **kw):
    """lift_kind "c" for shots inside the cab, "x" for the zone-2 / home exteriors shot on the CAB stage."""
    return lift(sets.post("CAB", exposure=exposure, sharp_idx=[2], **kw), lift_kind)


# ================================================================================================ 12-04 look lift
# Director's review of sc03_draft: the night read too dark at phone size and the cab faces blue-grey.  Every shot's
# post goes through lift(): exteriors ("x") exposure x1.4 and a brighter, less blue puppet floor + halo; cab interior
# ("c") exposure x1.2 and a warm neutral skin floor with less directional (teal dash) light, so the faces read white
# as they do outside.  A shot's own "flat" entries win.  The skin part is applied right after stage.tune_skin(),
# which is wrapped below for this process only (only scene-03 shots load this library).
LIFT = {"x": dict(expo=1.4, flat=dict(AMB=0.55, GLOW=0.32, TINT=(0.55, 0.65, 1.0)), skin=dict(tint=(1.0, 0.95, 0.88), amb=1.2)),
        "c": dict(expo=1.2, flat=dict(AMB=0.40, TINT=(0.60, 0.66, 1.0)), skin=dict(tint=(1.0, 0.92, 0.80), amb=2.4, dir=0.3))}
_SKIN = {}


def lift(d, kind="x", expo=None, skin=None, **flat):
    """the post dict d with the scene's lift: exposure x LIFT[kind], the lift's flat look under d's own, skin floor."""
    lk = LIFT[kind]; d = dict(d)
    d["exposure"] = d.get("exposure", 1.6) * (lk["expo"] if expo is None else expo)
    d["flat"] = dict(lk["flat"], **flat, **d.get("flat", {}))
    _SKIN.clear(); _SKIN.update(lk["skin"]); _SKIN.update(skin or {})
    return d


def post_x(kind="x", expo=None, skin=None, flat=None, **kw):
    """B.rig_post(**kw) with the lift (X1s shots)."""
    return lift(B.rig_post(**kw), kind, expo, skin, **(flat or {}))


def _skin_lift():
    if not _SKIN: return
    n = ST.skin_group().nodes
    if "tint" in _SKIN: n["amb_tint"].inputs[7].default_value = tuple(_SKIN["tint"]) + (1.0,)
    if "amb" in _SKIN: n["amb"].inputs["Strength"].default_value *= _SKIN["amb"]
    if "dir" in _SKIN:
        v = n["dir_k"].inputs[7].default_value[0] * _SKIN["dir"]; n["dir_k"].inputs[7].default_value = (v, v, v, 1.0)


if not getattr(ST.tune_skin, "sc03_lift", False):
    _tune_skin0 = ST.tune_skin

    def _tune_skin():
        _tune_skin0(); _skin_lift()
    _tune_skin.sc03_lift = True
    ST.tune_skin = _tune_skin


HDR = None
