"""sc06_lib.py -- small library of scene 06 (S134-S161): the riverside hospital gate and the building site next to it.
Every sNNN.py of this folder loads it with _lib() and lists L.DEPS.  It loads the scene-04 library (shots/sc04/sc04_lib.py,
read only; it loads sc03_lib and the scene-02 library), the scene-05 mouth (shots/sc05/mouth5.py, read only) and the
location RIV (+ its alias SITE) from ep1/sets/sets6.py.  Nothing shared is changed; every object made here is named
"sc06_*" and hidden again by props_off() in each shot's setup.

Geography (riv.py local D: x east, y north, z up from the old city ground; world = riv.O + local).  The street runs
east-west (y -16 .. -3) with a footpath each side; the hospital compound is north of it behind railings, its sliding gate
(x -4.75 .. 4.75, the leaf at y 0.5) chained to the EAST post (x 4.92); the block at y 26 .. 40, the river north of
everything (y 47 ..).  The pier lane (x 8 .. 20) runs down to the river between the hospital and the building site
(x 20 .. 54; the gap in its hoarding at x 26 .. 28.6).  The four came from the west (screen-left in every shot that
looks north); the infected are west down the street (the far lamp at x -118).
Inside the site: column A (31, 6).  Kong puts the cutter down against its west face and gets his breath; Tos stands just
north-east of him and bleeds onto the floor; Praew comes from the north; Tos backs into column A's north face; Kong
stays apart to the west.  From Kong (facing north), Tos is on his right and the gap is behind him on his left.

Light (order dependence): rig6() sets EVERY light this scene can see in every shot's setup (the hook's deck lights off,
the moon at an explicit strength, every RIV / SITE lamp at an explicit gain, no blocker collections, no actor shadow
light, the gate and the chain at rest, every actor's rim glow back to the default); fin6() gives the shot ONE named
shadow light.
"""
from epbase import *
import os, sys, math, json, time, bisect, hashlib, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
LIBF = os.path.abspath(__file__)
SETS = os.path.abspath(os.path.join(HERE, "..", "..", "sets"))
if SETS not in sys.path: sys.path.insert(0, SETS)


def _load(name, path):
    m = sys.modules.get(name)
    if m is None:
        sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp)
        sys.modules[name] = m; sp.loader.exec_module(m)
    return m


L4 = _load("sc04_lib", os.path.abspath(os.path.join(HERE, "..", "sc04", "sc04_lib.py")))
L3 = L4.L3
B = L4.B
D8, D9, gait9, ST, K = B.D8, L4.D9, L4.gait9, L4.ST, L4.K
import sets6
sets6.register()
import riv
import site6 as site                                       # (not 'site': that name is Python's own startup module)
MOUTH5 = os.path.abspath(os.path.join(HERE, "..", "sc05", "mouth5.py"))
M5 = _load("sc05_mouth5", MOUTH5)
M5.install(L4.D9)                                          # talk(actor, g, "firm"): a stern / shouting mouth
BAR6 = os.path.join(HERE, "bar6.py")
BAR = _load("sc06_bar6", BAR6)                             # Kong's crowbar poses (S154 on): pure pose dicts
shoulder_bar, raise_bar = BAR.shoulder_bar, BAR.raise_bar
DEPS = [LIBF, BAR6] + list(L4.DEPS) + [MOUTH5] + [os.path.join(SETS, f) for f in ("sets6.py", "riv.py", "site6.py")]
for _n in ("clock", "stand", "vs", "face_to", "both", "RIM", "walk_cyc", "key_light", "orbit", "Geo"):
    globals()[_n] = getattr(L4, _n)

# ================================================================================================ cast
B._adder("d_kong6", "kong_ep1_06", ST.KONG_H, 300)          # crowbar through the pack's loops, hook over the left shoulder
B._adder("d_kong6b", "kong_ep1_06b", ST.KONG_H, 300)        # the crowbar in his hands (S154 on: bar6.py's poses)
B._adder("d_tosb", "tos_bleed", D9.HEIGHTS["tos"], 300)     # the torn sleeve, blood running off the arm (the site)
B._adder("d_guard", "guard", D9.HEIGHTS["guard"], 300)      # the hospital guard (behind the bars only)
PRINC6 = tuple(L4.PRINC4) + ("d_kong6", "d_kong6b", "d_tosb", "d_guard")
WANDER = ("d_inf1", "d_inf3", "d_inf8")                     # S141: three far off under the lamp (sc03_lib's crowd)
# a shout whose own mouth is SHUT (the lip-sync "firm" mouth opens it on the syllables: no snap to draw8's open "shouting"
# mouth between them); and a listening face, eyes wide and mouth shut
D9.D.EXPR.setdefault("sc06_shout", dict(eyes="squint", brows=(26, -0.01), mouth=("frown", 0.9)))
D9.D.EXPR.setdefault("sc06_alarm", dict(eyes="ring", brows=(-14, 0.07), mouth=("flat", 0.7)))
WARM = (1.0, 0.70, 0.42)                                     # rim colour where a sodium lamp is behind someone
COOL = tuple(L3.RIM)

# ================================================================================================ places
O = riv.O
ZF_W, ZS_W, FL_W = O.z + riv.ZF, O.z + riv.ZS, O.z + site.FLOOR


def RL(x, y, z):
    """riv local (x, y, z) -> world Vector."""
    return Vector(riv.L(x, y, z))


def gp(x, y, dz=0.0):
    """a point on the footpaths / forecourt / lane (local x, y)."""
    return RL(x, y, riv.ZF + dz)


def stp(x, y, dz=0.0):
    """a point on the carriageway."""
    return RL(x, y, riv.ZS + dz)


def sp(x, y, dz=0.0):
    """a point on the site's floor slab."""
    return RL(x, y, site.FLOOR + dz)


# at the gate (local x, y): Kong at the bars by the chained post, Praew and James along the bars, Tos half a step behind
GATE = dict(kong=(3.3, -0.35), praew=(2.2, -1.0), james=(1.2, -0.7), tos=(1.8, -2.2))
GUARD = (1.2, 1.9)                                          # the guard inside, a step back from the leaf
GUARD_BACK = (0.4, 4.2)                                      # S142: he has stepped back
CHAIN = RL(riv.CHAIN_C[0], riv.CHAIN_C[1] - riv.CHAIN_AY, riv.ZF + riv.CHAIN_Z - 0.03)    # the loop's front link
CUT_REST = (3.95, -0.55)                                     # the 3D cutter standing on its battery while he holds the bars
# inside the site (local x, y)
COL_A = (31.0, 6.0)
SITE = dict(kong=(28.8, 7.4), kong_col=(29.85, 6.45), tos0=(30.5, 7.7), tos=(31.0, 6.68), praew0=(30.75, 10.1),
            praew=(30.95, 8.3), james=(32.2, 9.2), james_back=(32.9, 9.8), cutter=(30.42, 6.02), drops=(30.32, 7.32))
TOS_COL = (30.55, 6.62)                                      # S150 on: Tos's back against column A's north-west corner
PRAEW_REACH = ((30.85, 7.95), (30.72, 7.42))                 # S151: Praew steps in reaching for the arm
JAMES_OFF = ((32.3, 7.9), (32.9, 7.6))                       # S151: James backs off a step, east of them (S157 there)
GAP_IN = (27.6, 2.4)
GAP_MOUTH = (27.3, -0.6)


def W2(p):
    """world point -> (x, y) local."""
    return (p[0] - O.x, p[1] - O.y)


def toward(a, b):
    """facing degrees from local point a to local point b."""
    return facing(Vector((b[0] - a[0], b[1] - a[1], 0.0)).normalized())


def fdir(a, b):
    d = Vector((b[0] - a[0], b[1] - a[1], 0.0))
    return d.normalized() if d.length > 1e-6 else Vector((0.0, 1.0, 0.0))


# ================================================================================================ light rig
def props_off(F):
    for ob in bpy.data.objects:
        if ob.name.startswith(("sc03_", "sc04_", "sc05_", "sc06_")): ob.hide_render = True


def link_reset(F):
    """no light keeps a blocker collection, no actor a shadow light (what a fresh worker has)."""
    for ob in bpy.data.objects:
        if ob.type == "LIGHT":
            try: ob.light_linking.blocker_collection = None
            except Exception: pass
    for a in F.cast + F.extras:
        aa = getattr(a, "a", None)
        if aa is not None and getattr(aa, "shadow_light", None) is not None:
            aa.shadow_light = None
            try: aa._place_proxy()
            except Exception: pass


def rig6(F, lamps=1.0, fore=1.0, lane=1.0, entr=1.0, cross=1.0, booth=1.0, river=1.0, gap=1.0, slane=1.0, moon=None, only=None):
    """EVERY light of RIV / SITE at an explicit gain (call it in setup(); frame() may change gains per frame)."""
    import shade9
    shade9.clear_lights()
    link_reset(F)
    B.no_lamp(F)                                           # the hook's work lamp
    sets6.hook_off(F)                                      # the hook's deck and its lights
    sets6.moon(sets6.MOON_W if moon is None else moon)
    riv.lamps(lamps, only=only); riv.forecourt(fore); riv.lane(lane); riv.entrance(entr); riv.cross(cross); riv.booth(booth)
    site.lights(river, gap, slane)
    riv.gate_shake(0.0, 0.0, 0.0); riv.chain(0.0, 0.0)


def _actors6(F):
    for a in F.cast:
        if a.name in PRINC6: a.a.pitch_override = 0.0
        elif a.name.startswith(("d_", "c_")): a.a.pitch_override = None
        if a.name.startswith(("d_", "c_")):
            try: a.a.set_glow(None, None)                   # the default halo (a shot's fin6 sets its own)
            except Exception: pass


def prep6(F, **rig):
    """scene 06 on the RIV stage: own actors upright, every scene object hidden, the hook's cutter parked, every light set."""
    G = Geo(); F.d_geo = G
    _actors6(F); props_off(F)
    try: F.cutter3d(False)
    except Exception: pass
    rig6(F, **rig)
    return G


def always6(F, g):
    """every frame: the hook's own actors and extras hidden, its deck lights kept off, the tarp and the rain curtain."""
    L3.always(F)
    sets6.hook_off(F)
    site.frame(g)


def post6(key="RIV", exposure=2.05, expo=1.15, flat=None, **kw):
    """the set's post (sets6.POST) with the scene's exterior lift (sc03_lib.lift, as scene 05's post_und)."""
    d = sets6.post(key, exposure=exposure, **kw)
    fl = d.pop("flat", {})
    return L3.lift(d, "x", expo, None, **dict(fl, **(flat or {})))


MACRO_EXPO = 1.25                                           # the hook's S08 / S070 macro exposure (S139, S143)


def post_macro(exposure=None):
    """the jaw macro's post (S070's): its own exposure, the cutter (index 2) kept sharp, no post sparkle."""
    return L3.lift({"exposure": MACRO_EXPO if exposure is None else exposure, "tilt": 0.0, "sharp_idx": [2], "sparkle": 0.0},
                   "x", expo=1.2)


def fin6(F, key, acts=(), glow=0.22, col=None):
    """late(): every posed actor casts its one shadow from the light `key` (an object or its name); a thin rim on acts."""
    if once(F):
        B.no_lamp(F)
        ob = bpy.data.objects.get(key) if isinstance(key, str) else key
        posed = [a.a for a in F.cast + F.extras if a.visible and a.posed]
        if ob is not None and posed:
            import stage8 as S8
            S8.shadow_link(posed, ob)
            ob.light_linking.blocker_collection = None
    for a in acts:
        if a.visible: a.a.set_glow(col or COOL, glow)


def bdir(b):
    """facing-convention degrees -> horizontal unit vector (0 = south / -y, 90 = east, 180 = north)."""
    return Vector((math.sin(math.radians(b)), -math.cos(math.radians(b)), 0.0))


def cu_place(F, a, loc, face, bearing, dist, lens, est=2.55, dz=0.0, look_dz=0.0, view=None, s=None, **pose):
    """a close shot without order dependence: a provisional camera from an estimated head height (est above loc), the
    actor posed in the drawing that camera gets (or view / s), then his real head point.  The shot then sets its camera
    from the returned head: F.camera(h + d * dist + Z(dz), h + Z(look_dz), lens, ...).  Returns (head, d, view, s)."""
    d = bdir(bearing)
    h0 = Vector(loc) + Vector((0.0, 0.0, est))
    F.camera(h0 + d * dist + Vector((0.0, 0.0, dz)), h0 + Vector((0.0, 0.0, look_dz)), lens)
    v0, s0 = vs(F, loc, face)
    v = view or v0; s_ = s if s is not None else s0
    stand(a, loc, face=face, view=v, s=s_, **pose)
    # the head from the drawing's anchors (a.head() needs the card posed, which only happens at render time)
    an = B.anchors(a.a.spec, {k: val for k, val in a.pose_d.items() if k not in ("view", "s")}, v, s_)
    return Vector(fig_world6(F, a, Vector(loc), an["head"])), d, v, s_


def spot6(name, src, aim, watts, colour=(1.0, 0.84, 0.66), cone=60.0, blend=0.5, radius=0.2):
    """a shot's own spot key (props_off hides it in the next shot's setup)."""
    ob = bpy.data.objects.get(name)
    if ob is None:
        ld = bpy.data.lights.new(name, "SPOT")
        ob = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(ob)
        ob.visible_camera = False
    src = Vector(src); aim = Vector(aim)
    ob.location = src; ob.rotation_euler = (aim - src).to_track_quat("-Z", "Y").to_euler()
    Ld = ob.data
    Ld.energy = max(watts, 0.0); Ld.color = colour; Ld.shadow_soft_size = radius
    Ld.spot_size = math.radians(cone); Ld.spot_blend = blend; Ld.use_shadow = True
    ob.hide_render = watts <= 0
    return ob


def point6(name, loc, watts, colour=(1.0, 0.84, 0.66), radius=0.25):
    return key_light(loc, watts, colour=colour, radius=radius, name=name)


# ================================================================================================ helpers: poses
def tos_pose(view, s, expr="evasive", spec="tos_torn"):
    """Tos clamping the torn left forearm (the cast's tos_cross), for drawing (view, s)."""
    p = D9.poses(spec, "tos_cross", view=view, s=s, expr=expr)
    p.pop("view", None); p.pop("s", None)
    return p


def mix_hand(a, b, w):
    """two arm dicts (hand targets) blended by w (eased by the caller)."""
    if w <= 0: return dict(a)
    if w >= 1: return dict(b)
    ha, hb = a["hand"], b["hand"]
    d = dict(b if w > 0.5 else a)
    d["hand"] = (ha[0] + (hb[0] - ha[0]) * w, ha[1] + (hb[1] - ha[1]) * w)
    return d


def ease(x, a, b):
    return smooth(ramp(x, a, b))


def jabber(tau, seed, rate=5.5, shape="firm"):
    """a silent argument's mouth (no line in the narration): syllables of varying loudness, on the twos clock tau.
    Returns {"mouth": (shape, level)} or {} between syllables (the face's own shut mouth)."""
    x = tau * rate + 0.37 * seed
    i = int(math.floor(x)); f = x - i
    if (i * 7 + seed * 3) % 5 == 0:                         # a breath between phrases
        return {}
    amp = 0.38 + 0.50 * (((i * 7919 + seed * 31) % 13) / 12.0)
    lvl = amp * math.sin(math.pi * f) ** 0.7
    return {"mouth": (shape, lvl)} if lvl > 0.08 else {}


# ================================================================================================ walking
def walk_clock(tw, t_stop, ease_=0.22):
    """a walk's own clock brought to a halt at t_stop (eased over 2 * ease_ of shot time), then held."""
    if tw <= t_stop - ease_: return tw
    x = min(tw - (t_stop - ease_), 2.0 * ease_)
    return t_stop - ease_ + ease_ * (1.0 - (1.0 - x / (2.0 * ease_)) ** 2)


def stop_time(cyc, sc, length):
    """the first double-support moment once the root has covered `length` world units (a stride held still)."""
    g = cyc.g; T = g.P["T"]
    t_len = length / (g.v * sc)
    n = math.floor(t_len / T)
    for c in (n + 0.05, n + 0.55, n + 1.05, n + 1.55):
        if c * T >= t_len - 0.25 * T: return c * T
    return t_len


class Path6:
    """a walking line through points (world or local, z ignored), corners rounded (Chaikin), arc-length parameter."""

    def __init__(self, pts, passes=3):
        P = [Vector((p[0], p[1], 0.0)) for p in pts]
        for _ in range(passes):
            Q = [P[0]]
            for a, b in zip(P, P[1:]):
                Q += [a.lerp(b, 0.25), a.lerp(b, 0.75)]
            Q.append(P[-1]); P = Q
        self.P = P
        self.S = [0.0]
        for a, b in zip(P, P[1:]): self.S.append(self.S[-1] + (b - a).length)
        self.length = self.S[-1]

    def at(self, s):
        s = max(0.0, min(self.length, s))
        i = bisect.bisect_right(self.S, s) - 1; i = max(0, min(len(self.P) - 2, i))
        a, b = self.P[i], self.P[i + 1]; seg = max(self.S[i + 1] - self.S[i], 1e-9)
        return a.lerp(b, (s - self.S[i]) / seg), (b - a).normalized()


def path_put(F, act, cyc, tw, path, z, s0=0.0, view=None, upd=None, lock=True, s_force=None):
    """a gait take along a Path6 (world xy): position from the gait's own root, facing = the path's direction, the
    drawing the lens gets (side cards locked in the motion plane).  Returns (loc, view, s, pose)."""
    sc = act.a.sc
    x = s0 + cyc.root(tw)[0] * sc
    p, tg = path.at(x)
    fd = facing(tg)
    loc = Vector((p.x, p.y, z))
    v, s = vs(F, loc, fd)
    if view is not None: v = view
    if s_force is not None: s = s_force
    pose = cyc.pose(tw, s=s, view=v)
    pose.pop("_planted", None); pose.pop("view", None); pose.pop("s", None)
    if upd: pose.update(upd)
    act.set(loc=tuple(loc), face=fd, view=v, s=s, **pose)
    rel = B.rel_side(F, loc, fd)
    act.a.walk_lock = ((90.0 if rel >= 0 else -90.0) if (lock and v == "side") else None)
    return loc, v, s, pose


def cutter_hang(v, s):
    """Kong's cutter hanging from his right hand in drawing (v, s) (qb / back included)."""
    if v in ("front", "back"):
        return dict(arm_r="hold_cutter", prop_r=dict(type="cutter", bars=3, wet=True))
    return dict(B.hang_cutter(v, s))


# ================================================================================================ silhouettes
SIL_DIR = os.path.join(HERE, "tmp_sil")


def _s9():
    import raster8
    c0 = raster8.CACHE
    import stage9 as S9                                    # (stage9 imports rast9, which moves raster8's cache: put it back)
    raster8.CACHE = c0
    return S9


class Sil6:
    """a far figure: ONE flat dark card with a thin rim (stage9.Sil's look) for any list of poses; the images are
    cached in shots/sc06/tmp_sil with atomic writes (two workers may build the same card at once)."""

    def __init__(self, name, spec, poses, height, ppd=70, col=(8, 10, 16), rim=((95, 115, 160), 1), emit=0.02):
        from PIL import Image
        S9 = _s9(); R = S9.R; S8 = S9.S8
        if isinstance(spec, dict):
            D8.SPECS.setdefault(spec["name"], spec); spec = spec["name"]
        self.name = name; self.sp = D8.get_spec(spec)
        tot = self.sp["legs"] + self.sp["torso"] + 1.0 + self.sp["hair"]["top"]
        self.sc = height / tot
        os.makedirs(SIL_DIR, exist_ok=True)
        self.paths = []; cv = None
        for k, p in enumerate(poses):
            key = hashlib.sha1(json.dumps([spec, p, ppd, col, rim], sort_keys=True, default=str).encode()).hexdigest()[:12]
            pth = os.path.join(SIL_DIR, "%s_%02d_%s.png" % (name, k, key))
            for attempt in range(4):
                try:
                    im, cv, fig = R.flat(spec, p, ppd); break
                except Exception as ex:
                    print("sil retry", name, ex, flush=True); time.sleep(0.5)
            else:
                raise RuntimeError("Sil6 %s: raster failed" % name)
            if not os.path.exists(pth):
                tmp = "%s.p%d.tmp.png" % (pth[:-4], os.getpid())
                Image.fromarray(R.silhouette(im, col, rim)).save(tmp); os.replace(tmp, pth)
            self.paths.append(pth)
        self.cv = cv
        self.ob = S8._quad(name + "_sil", S8._coll())
        S8._set_quad(self.ob, cv, self.sc, 0.0)
        self.ob.data.materials.append(S9._flat_mat(name + "_sil_m", self.paths[0], emit=emit))
        self.ob.visible_shadow = False
        self.ob.pass_index = 5
        self.ob.hide_render = True

    def put(self, k, loc, cam, flip=False):
        k = int(k) % len(self.paths)
        self.ob.data.materials[0].node_tree.nodes["col"].image = bpy.data.images.load(self.paths[k], check_existing=True)
        self.ob.location = Vector(loc)
        c = cam.matrix_world.translation
        self.ob.rotation_euler = (0.0, 0.0, math.atan2(c.x - loc[0], -(c.y - loc[1])))
        self.ob.scale = (-1.0 if flip else 1.0, 1.0, 1.0)
        self.ob.hide_render = False

    def hide(self):
        self.ob.hide_render = True


def _extra(role, nm):
    sp_ = dict(B._EXTRAS[role], name=nm)
    D8.SPECS.setdefault(nm, sp_)
    return nm


def _sit_pose(spec, s, head, arm_n="lap", arm_f="lap", slump=0.3):
    import specs9
    p = specs9._sit(spec, s, slump)
    p["head"] = (0.0, head, 0.0, 0.0)
    p.update(arm_n=arm_n, arm_f=arm_f, expr="neutral", blink=0)
    return p


# the families on the forecourt (local x, y, extras role, s, height): lifted heads in S142 come from images 0 -> 2
SITTERS = [(-2.6, 7.2, 1, 1, 2.6), (-1.6, 7.6, 4, -1, 2.5), (2.4, 9.8, 2, -1, 2.7), (-4.6, 11.5, 6, 1, 2.6),
           (0.8, 13.6, 7, 1, 2.6), (-6.8, 8.0, 3, -1, 2.7), (4.4, 6.4, 9, 1, 2.6), (-3.4, 16.5, 5, -1, 2.6),
           (3.6, 15.2, 8, 1, 2.55), (-9.5, 12.5, 2, 1, 2.6), (-12.0, 9.0, 7, -1, 2.6), (6.0, 12.0, 1, -1, 2.6)]
CHILD = dict(near=1, x=-1.05, y=7.75, role=6, s=-1, height=1.55)            # beside sitter 1: pulled close in S142
STANDERS = [(-8.6, 22.6, 3, 2.7), (-3.2, 23.0, 5, 2.65), (-5.4, 23.4, 8, 2.6)]   # under the canopy, against the lit lobby


def crowd6(F):
    """the forecourt's seated families and the three standing under the canopy (built once per process)."""
    c = F.__dict__.get("_sc06_crowd")
    if c is not None: return c
    c = dict(sit=[], stand=[], child=None)
    for i, (x, y, role, s, h) in enumerate(SITTERS):
        nm = _extra(role, "sc06_fam%02d" % i)
        poses = [_sit_pose(nm, s, 26.0), _sit_pose(nm, s, 12.0), _sit_pose(nm, s, -6.0)]
        if i == CHILD["near"]:
            poses.append(_sit_pose(nm, s, -2.0, arm_n=dict(hand=(0.55 * 1, 0.20), elbow=None, hand_shape="open")))
        c["sit"].append((Sil6("sc06_fam%02d" % i, nm, poses, h, ppd=60), (x, y, s)))
    nm = _extra(CHILD["role"], "sc06_child")
    c["child"] = Sil6("sc06_child", nm, [_sit_pose(nm, CHILD["s"], 10.0), _sit_pose(nm, CHILD["s"], -4.0)], CHILD["height"], ppd=60)
    for i, (x, y, role, h) in enumerate(STANDERS):
        nm = _extra(role, "sc06_std%02d" % i)
        c["stand"].append((Sil6("sc06_std%02d" % i, nm, [dict(view="front", s=1, legs="stand", arm_r="down", arm_l="down", expr="neutral")], h, ppd=60), (x, y)))
    F._sc06_crowd = c
    return c


def crowd_put(F, lift=0.0, pull=0.0, only=None):
    """place the crowd: lift 0..1 = every head from down to up (staggered per sitter), pull 0..1 = the child drawn in."""
    c = crowd6(F)
    for i, (sl, (x, y, s)) in enumerate(c["sit"]):
        if only is not None and i not in only: sl.hide(); continue
        li = smooth(min(1.0, max(0.0, lift * 1.6 - 0.06 * i)))
        k = 0 if li < 0.33 else (1 if li < 0.66 else 2)
        if i == CHILD["near"] and pull > 0.5: k = 3
        sl.put(k, gp(x, y), F.cam)
    ch = c["child"]
    pw = smooth(pull)
    ch.put(1 if lift > 0.4 else 0, gp(CHILD["x"] + 0.32 * pw, CHILD["y"] - 0.10 * pw), F.cam)
    for sl, (x, y) in c["stand"]:
        sl.put(0, gp(x, y), F.cam)
    return c


def runners6(F, n=6):
    """the infected sprinting in the dark (S156): silhouettes, eight sprint phases each, built once per process."""
    c = F.__dict__.get("_sc06_run")
    if c is not None: return c
    c = []
    for i in range(n):
        spec = D9.infected((2, 6, 9, 11, 4, 12)[i % 6])
        G = gait9.Sprint(spec, phase=(0.23 * i) % 1.0, seed=31 + i)
        poses = []
        for k in range(8):
            p = G.pose(G.T * k / 8.0, s=1, view="side"); p.pop("_planted", None); poses.append(p)
        sl = Sil6("sc06_run%02d" % i, spec, poses, 2.62 + 0.12 * ((i * 7) % 3) / 2.0, ppd=60, rim=((150, 120, 90), 1))
        sl.T = G.T; sl.v = G.v * sl.sc
        c.append(sl)
    F._sc06_run = c
    return c


# ================================================================================================ the cutter on the chain
def world_fig6(F, act, loc, T):
    """B.world_fig measured from the actor's own feet: the hook's figure y is -z / sc with the deck at z 0; this ground
    is at riv.O.z + ZF (z -28), so the feet's z is taken off."""
    x, y = B.world_fig(F, act, loc, T)
    return x, y + Vector(loc).z / act.a.sc


def fig_world6(F, act, loc, xy):
    """figure point (x right, y down from the feet) -> world, for an actor standing at loc (B.fig_world is relative
    to loc already)."""
    return B.fig_world(F, act, loc, xy)


def chain_grip(F, act, loc0, face, tilt0=112.0, along=1.06, iters=4, target=None):
    """the near-hand grip (figure units) that puts the drawn jaws of a two-handed hold (tilt0) on `target` (default the
    chain's front link) as the lens sees it (camera set first).  Returns (grip, tilt, view, s)."""
    v, s = vs(F, loc0, face)
    if v not in ("q", "side"): v = "q"
    tgt = world_fig6(F, act, loc0, CHAIN if target is None else target)    # the figure point that covers it on screen
    grip = [0.44, 0.40]; tilt = tilt0
    for _ in range(iters):
        h = B.hold(act, v, s, grip=tuple(grip), tilt=tilt, jaw=0.55)
        bx, by = B.jaw_fig(h, act.a.spec, v, s, along=along)
        grip[0] += (tgt[0] - bx) * s
        grip[1] += tgt[1] - by
    return tuple(grip), tilt, v, s


def cutter_on_chain(F, act, loc0, face, cam_side=None, tilt0=112.0, along=1.06, iters=4):
    """Kong's two-handed cutter pose (q / side drawing) with the drawn jaws on the chain's front link as the lens sees it.
    loc0 = where he stands (world), face = facing degrees.  Returns (loc, pose, view, s)."""
    grip, tilt, v, s = chain_grip(F, act, loc0, face, tilt0, along, iters)
    h = B.hold(act, v, s, grip=grip, tilt=tilt, jaw=0.55)
    return loc0, h, v, s


# ================================================================================================ the blood drops (S147)
def _drop_objs(i):
    nm = "sc06_drop_%d" % i
    ob = bpy.data.objects.get(nm)
    red = bpy.data.materials.get("sc06_blood") or K.simple("sc06_blood", "#9e1319", 0.18, 0.0, 0.0)   # read as red in the night grade (#7a0e12 went black)
    if ob is None:
        ob = L3._mesh(nm, "ball", (0.035, 0.035, 0.07), red)
        ob.visible_shadow = False
    st = bpy.data.objects.get("sc06_splat_%d" % i)
    if st is None:
        import random as _r
        rnd = _r.Random(70 + i)
        verts = [(0.0, 0.0, 0.0)]
        n = 14
        for j in range(n):
            a = 2 * math.pi * j / n
            r = (0.075 if j % 2 == 0 else 0.032) * rnd.uniform(0.7, 1.35)
            verts.append((r * math.cos(a), r * math.sin(a), 0.0))
        faces = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
        me = bpy.data.meshes.new("sc06_splat_%d" % i); me.from_pydata(verts, [], faces); me.update()
        me.materials.append(red)
        st = bpy.data.objects.new("sc06_splat_%d" % i, me); bpy.context.scene.collection.objects.link(st)
        st.visible_shadow = False; st.pass_index = 4
        for j in range(5):                                  # a few flecks thrown out of the star
            a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.09, 0.16)
            fl = L3._mesh("sc06_fleck_%d_%d" % (i, j), "ball", (0.012, 0.012, 0.004), red)
            fl.parent = st; fl.location = (r * math.cos(a), r * math.sin(a), 0.0); fl.visible_shadow = False
    return ob, st


DROP_XY = ((0.0, 0.0), (0.075, -0.05), (-0.06, 0.055), (0.03, 0.07))     # local offsets from SITE["drops"]


def drop_hits(ks):
    """the drops' (landing time in shot seconds, world point) for landing frames ks of this shot (negative = they
    landed in an earlier shot: S147 lands three, S148 sees them and a fourth)."""
    dx, dy = SITE["drops"]
    return [(k / 24.0, sp(dx + ox, dy + oy, 0.0)) for k, (ox, oy) in zip(ks, DROP_XY)]


def drops(F, tc, hits, fall_h=1.3, dur=0.16):
    """blood drops: hits = [(t_land, world point)]: each falls fall_h in `dur` s, lands, and its star stays."""
    for i, (tl, p) in enumerate(hits):
        ob, st = _drop_objs(i)
        p = Vector(p)
        if tc < tl - dur:
            ob.hide_render = True; st.hide_render = True
            for c in st.children: c.hide_render = True
        elif tc < tl:
            f = (tc - (tl - dur)) / dur
            ob.location = p + Vector((0.0, 0.0, fall_h * (1.0 - f * f) + 0.04))
            ob.scale = (1.0, 1.0, 1.0 + 1.5 * f)
            ob.hide_render = False; st.hide_render = True
            for c in st.children: c.hide_render = True
        else:
            ob.hide_render = True
            w = min(1.0, (tc - tl) / 0.06)
            st.location = p + Vector((0.0, 0.0, 0.003)); st.rotation_euler = (0.0, 0.0, 0.7 * i)
            st.scale = (0.55 + 0.45 * w, 0.55 + 0.45 * w, 1.0)
            st.hide_render = False
            for c in st.children: c.hide_render = w < 0.9
