"""sc05_lib.py -- small library of scene 05 (S121-S133): the call under the expressway.  Every sNNN.py of this folder
loads it with _lib() and lists L.DEPS.  It loads the scene-04 library (shots/sc04/sc04_lib.py, read only; it loads
sc03_lib and the scene-02 library) and adds what scene 05 needs.  Nothing shared is changed; every object made here is
named "sc05_*" and hidden again by props_off() in each shot's setup.

Geography (UND, world D, ground z -30).  The four have moved from the stair foot into the dark under the deck, to the
east face of pier 200 (its lamps are dead): Kong stands with his back to the pier (KM), Praew and James in front of
him to the south-east (PM, JM), Tos apart beyond them (TM), arms crossed over the torn left sleeve.  The way out is +s
(north, the pale glow of the hospital at the street's far end); the wides and every shot that shows travel look west,
so +s is screen-right (S122, S129 Kong's stride, S133 the single file), and nobody stands in Kong's way north.

Light (order dependence, ROLLOUT.md): Stage.begin() does not reset the UND switches, the work lamp, shade9's painted
light override or the light linking that F.shadows() leaves.  rig() sets ALL of them in every shot's setup, so a frame
never depends on what the worker rendered before.  The scene's motivated key is one place, KEY below (DEPTH_RECIPE).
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


L4 = _load("sc04_lib", os.path.abspath(os.path.join(HERE, "..", "sc04", "sc04_lib.py")))
L3 = L4.L3
B = L4.B
D9, gait9, ST, K = L4.D9, L4.gait9, L4.ST, L4.K
import sets
DEPS = [LIBF] + list(L4.DEPS) + [os.path.join(HERE, "mouth5.py")]
M5 = _load("sc05_mouth5", os.path.join(HERE, "mouth5.py"))
M5.install(L4.D9)                                         # talk(actor, g, "firm"): a stern / shouting mouth, not the D grin
for _n in ("clock", "always", "stand", "lift", "vs", "face_to", "both", "glove", "key_light", "orbit", "walk_cyc", "post_und",
           "Geo", "RIM"):
    globals()[_n] = getattr(L4, _n)

# ================================================================================================ look switch
# The pending look decision (main, "depth recipe"): False = look2 as approved (scene 04's UND look: cast shadows from
# the dominant light, the 2D lens blur on); True = no lens blur + ONE motivated hard key (KEY) that every posed actor's
# whole-figure shadow casts from.  It is a constant in this file, so flipping it changes every shot's signature.
DEPTH_RECIPE = False
# the street lamp at the stair foot (und_street_211_w, west footpath) is the scene's motivated key: a sodium head
# 13.3 D above the street; about 30 degrees up from pier 200, 38 up from the walk line.
KEY = dict(pos=(-29.0, 211.0, -16.7), energy=60000.0, deg=1.0, cone=80.0, blend=0.35, col=(1.0, 0.60, 0.28))

# ================================================================================================ cast
B._adder("d_kong5", "kong_ep1_05", ST.KONG_H, 300)          # crowbar through the pack's loops, the junior's blood thinned
# two faces the library has no name for (registered in this process only, nothing shared is edited):
D9.D.EXPR.setdefault("sc05_listen", dict(eyes="ring", brows=(-10, 0.05), mouth=("flat", 0.8)))     # eyes wide, mouth shut
D9.D.EXPR.setdefault("sc05_hold", dict(eyes="oval", brows=(-14, 0.035), mouth=("frown", 0.7)))     # holding it in
PRINC5 = tuple(L4.PRINC4) + ("d_kong5",)
ZG = -30.0
KM = Vector((4.6, 199.2, ZG))           # Kong, back to the EAST face of pier 200 (x +2.53, s 198..202; its lamps are dead)
PM = Vector((6.3, 197.6, ZG))           # Praew, in front of him (south-east)
JM = Vector((8.2, 196.4, ZG))           # James, behind her
TM = Vector((10.25, 195.6, ZG))         # Tos, apart (marks searched so S122 and S125 both separate all of them)
PIER_FACE_X = 2.53
PHONE_COL = (0.78, 0.88, 1.0)


def kfd():
    """Kong's facing on the call: toward Praew (south-east), so the phone in front of him throws him onto the pier."""
    d = PM - KM; d.z = 0.0
    return d.normalized()


def turn(d0, d1, w):
    """facing vector from d0 to d1 by w (0..1, eased by the caller), through the shorter way."""
    a0 = math.atan2(d0[1], d0[0]); a1 = math.atan2(d1[1], d1[0])
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    a = a0 + da * max(0.0, min(1.0, w))
    return Vector((math.cos(a), math.sin(a), 0.0))


def _actors5(F):
    for a in F.cast:
        if a.name in PRINC5: a.a.pitch_override = 0.0
        elif a.name.startswith(("d_", "c_")): a.a.pitch_override = None


def props_off(F):
    for ob in bpy.data.objects:
        if ob.name.startswith(("sc03_", "sc04_", "sc05_")): ob.hide_render = True


# ================================================================================================ light rig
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


def _key_obj(name):
    ob = bpy.data.objects.get(name)
    if ob is None:
        ld = bpy.data.lights.new(name, "SPOT")
        ob = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(ob)
        ob.visible_camera = False
    return ob


def depth_key(aim, name="sc05_depth_key", **over):
    """the scene's ONE hard key (DEPTH_RECIPE): KEY's lamp head aimed at `aim`, about 1 degree apparent size."""
    kd = dict(KEY, **over)
    ob = _key_obj(name); Ld = ob.data
    pos = Vector(kd["pos"]); aim = Vector(aim)
    ob.location = pos
    ob.rotation_euler = (aim - pos).to_track_quat("-Z", "Y").to_euler()
    d = (aim - pos).length
    Ld.energy = float(kd["energy"]); Ld.color = tuple(kd["col"])
    Ld.shadow_soft_size = d * math.tan(math.radians(kd["deg"]) / 2.0)
    Ld.spot_size = math.radians(kd["cone"]); Ld.spot_blend = kd["blend"]; Ld.use_shadow = True
    ob.hide_render = False
    return ob


BOUNCE_AT = (9.0, 199.0, ZG + 5.5)      # the street's cool spill, moved with the group (under.bounce default is the stair foot)
FILL_AT = (-14.0, 212.0, ZG + 6.0)      # und_fill where the set built it (off unless a shot asks)


def rig(F, bounce=None, bounce_at=BOUNCE_AT, fill=0.0, fill_at=FILL_AT, lamps=1.0, far=1.0, glow=1.0, signs=True, sky=None,
        soffit=None, edge=1.0):
    """EVERY light this scene can see, set explicitly (call it in setup(); frame() moves only bounce / fill / phone).
    Defaults = the set as built with the beacon spill off (scene 04's UND state); locations are always given, so a
    light another shot moved comes back."""
    import under, stair, shade9, finish11
    shade9.clear_lights()
    link_reset(F)
    B.no_lamp(F)                                           # the hook's work lamp (Stage.begin leaves it)
    U = under._S["U"]
    under.strobes(False); under.lamps(lamps); under.signs(signs); under.far_lamp(far); under.glow(glow)
    under.soffit(under.SOFFIT if soffit is None else soffit); under.sky(under.SKY_SIDE if sky is None else sky)
    under.bounce((under.BOUNCE_W * 0.6) if bounce is None else bounce, tuple(bounce_at))
    bo = bpy.data.objects.get("und_bounce")
    if bo is not None: bo.visible_glossy = False           # moved near the group, its highlight blew out the wet ground
    under.fill(fill, tuple(fill_at))
    eg = U["lights"]["und_edge_sky"]; eg.data.energy = under.EDGE_SKY_W * edge; eg.hide_render = edge <= 0
    ss = U["lights"].get("und_sky_side")
    if ss is not None: ss.visible_glossy = False           # its 24-degree sun disc mirrored in the wet street as a white blob (S122, S129, S133)
    T = stair._S.get("T")
    if T:
        for k in T["lamps"]:
            stair.lamp(k, k in under.STAIR_LIT, under.STAIR_LAMP_W if k else 420.0)
    lf = U["lights"].get("stair_lamp_foot_light")
    if lf is not None: lf.data.energy = under.FOOT_LAMP_W; lf.hide_render = False
    for ob in bpy.data.objects:                            # the deck's own lamps (above the slab) as built
        if ob.type == "LIGHT" and ob.name.startswith(("sodium_", "moon_")):
            finish11.practical(ob.name, 1.0); ob.hide_render = False
    k = bpy.data.objects.get("sc05_depth_key")
    if k is not None: k.hide_render = True


def prep(F):
    """scene 05 on the UND stage: scene 04's state (light bar dark, headlights on, the flare burning on the deck,
    the gate open) and every light set (rig)."""
    G = L4.prep_und(F)                                     # (it also lights the flare's red glow on the deck: sc04_red_deck)
    _actors5(F)
    for ob in bpy.data.objects:
        if ob.name.startswith("sc05_"): ob.hide_render = True
    rig(F)
    return G


def phone_light(loc, watts, name="sc05_phone", glossy=True):
    """the phone screen's own light (a small cool point at the screen).  glossy=False: no highlight of it in the wet
    ground (v2: in S122's wide it was the brightest thing in frame).  The flag is set on every call, so a shot that
    leaves it on gets it back on whatever the worker rendered before."""
    ob = key_light(loc, max(watts, 0.0), colour=PHONE_COL, radius=0.05, name=name)
    try: ob.visible_glossy = bool(glossy)
    except Exception: pass
    return ob


def soft_key(loc, watts, name="sc05_key", colour=(1.0, 0.84, 0.66), radius=0.25):
    return key_light(loc, watts, colour=colour, radius=radius, name=name)


def post(exposure=2.05, flat=None, **kw):
    d = post_und(exposure, flat=flat, **kw)
    if DEPTH_RECIPE: d["dof"] = False
    return d


def cards_coll(F):
    """a collection of every actor's drawn cards (EXCLUDE): a light with it as receiver_collection lights the set only."""
    c = bpy.data.collections.get("sc05_cards") or bpy.data.collections.new("sc05_cards")
    new = False
    for a in F.cast + F.extras:
        aa = getattr(a, "a", None)
        if aa is None: continue
        for ob in aa.objects:
            if ob is aa.proxy or ob.name in c.objects: continue
            c.objects.link(ob); new = True
    if new:
        for co in c.collection_objects: co.light_linking.link_state = "EXCLUDE"
    return c


def throw(F, src, aim, watts, cone=110.0, name="sc05_throw"):
    """the phone screen's throw onto the set (a spot at the screen aimed at `aim`), lighting the set only (the cards
    get the screen from phone_light); it is the shot's shadow key: fin(..., key=throw(...))."""
    ob = _key_obj(name); Ld = ob.data
    src = Vector(src); aim = Vector(aim)
    ob.location = src; ob.rotation_euler = (aim - src).to_track_quat("-Z", "Y").to_euler()
    Ld.energy = max(watts, 0.0); Ld.color = PHONE_COL; Ld.shadow_soft_size = 0.04
    Ld.spot_size = math.radians(cone); Ld.spot_blend = 0.7; Ld.use_shadow = True
    try: ob.light_linking.receiver_collection = cards_coll(F)
    except Exception as ex: print("throw: light linking", ex)
    ob.hide_render = watts <= 0
    return ob


def fin(F, at, acts=(), glow=0.24, aim=None, key=None):
    """late(): one cast shadow per actor, from the dominant light at `at` (look2), from `key` (a light object) or
    from the scene key (DEPTH_RECIPE); the thin cool rim on the visible principals."""
    if once(F):
        B.no_lamp(F)
        if key is not None or DEPTH_RECIPE:
            ob = key if key is not None else depth_key(aim if aim is not None else at)
            posed = [a.a for a in F.cast + F.extras if a.visible and a.posed]
            if posed:
                import stage8 as S8
                S8.shadow_link(posed, ob)
                ob.light_linking.blocker_collection = None
        else:
            F.shadows(Vector(at))
    for a in acts:
        if a.visible: a.a.set_glow(RIM, glow)


# ================================================================================================ Kong's hands
def hand_keys(v, s, anat):
    """(arm key, prop key) of Kong's anatomical `anat` hand ("L": the phone, "R": the cutter) in drawing v, s, by
    draw9's own rule (label_of): the front drawing's limb labels are anatomical; the back, q, side and qb drawings
    swap them, and the near limb is labelled "L" when s > 0 -- a figure facing screen-right shows its RIGHT side.
    v2 (review): v1 used scene 02's convention (hang_cutter: the cutter on the far arm facing right), so in every
    q / side / qb / back drawing the phone and the cutter swapped hands against the front drawings (S129, S133)."""
    lab = D9.label_of(anat, v, s, back=(v == "back"))
    if v in ("front", "back"):
        return "arm_" + lab.lower(), "prop_" + lab.lower()
    near = "L" if s > 0 else "R"
    return ("arm_n", "prop_n") if lab == near else ("arm_f", "prop_f")


def _lkeys(v, s):
    """(arm key, prop key) of Kong's anatomical LEFT hand (the phone) in drawing v, s."""
    return hand_keys(v, s, "L")


def cutter_hand(v, s):
    """the cutter hanging from Kong's anatomical RIGHT hand: scene 02's hang_cutter pose and prop, on the keys of
    hand_keys (hang_cutter's own keys swap the hands in the non-front drawings; scene 02 is not edited)."""
    hc = B.hang_cutter("front", 1)                         # {arm_r: the hanging-cutter arm, prop_r: the cutter}
    ak, pk = hand_keys(v, s, "R")
    return {ak: hc["arm_r"], pk: hc["prop_r"]}


_DARK = []


def dark_screen():
    """the switched-off screen: black glass with a faint cool sheen in the top corner (a data-URI PNG for draw8's
    phone `screen`; with none given draw8 paints the screen mid-blue, which read as lit after S128 showed it dead)."""
    if not _DARK:
        import zlib, struct, base64
        w, h = 8, 16
        rows = b""
        for y in range(h):
            row = b"\x00"
            for x in range(w):
                row += bytes((30, 36, 48) if x + y < 4 else (11, 13, 18))
            rows += row
        def chunk(t, data):
            c = t + data
            return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xffffffff)
        png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))
        _DARK.append("data:image/png;base64," + base64.b64encode(png).decode())
    return _DARK[0]


PHONE_ARMS = {
    # state: (front drawing, q / side / qb drawing) hand targets (x out / forward, y down from the shoulder)
    "chest": (dict(hand=(-0.42, 0.40), elbow=None, hand_shape="press"), dict(hand=(0.18, 0.42), elbow=None, hand_shape="press")),
    "look": (dict(hand=(-0.20, 0.36), elbow=None, hand_shape="grip"), dict(hand=(0.42, 0.34), elbow=None, hand_shape="grip")),
    "ear": (dict(hand=(0.22, -0.50), elbow=1, hand_shape="grip"), dict(hand=(-0.30, -0.55), elbow=None, hand_shape="grip")),
    # S125's OTS (qb, the phone arm near): the elbow out at shoulder height on the camera side, the phone's lit edge at
    # the rim of the head (with 'ear' the hand and phone hid inside the head silhouette)
    "ear_out": (dict(hand=(0.22, -0.50), elbow=1, hand_shape="grip"), dict(hand=(0.15, -0.55), elbow=None, hand_shape="grip")),
    "fist": (dict(hand=(0.07, 0.96), elbow=None, hand_shape="grip"), dict(hand=(0.10, 0.94), elbow=None, hand_shape="grip")),
}


def _mix(a, b, w):
    """two hand-target dicts blended (eased by the caller)."""
    if w <= 0: return dict(a)
    if w >= 1: return dict(b)
    ha, hb = a["hand"], b["hand"]
    d = dict(b if w > 0.5 else a)
    d["hand"] = (ha[0] + (hb[0] - ha[0]) * w, ha[1] + (hb[1] - ha[1]) * w)
    return d


def kong_hands(v, s, phone="chest", to=None, w=0.0, glow=1.0, buzz=(0.0, 0.0), cutter=True):
    """Kong's arms: the cutter hanging from the right hand, the phone in the left in `phone` state (blending to `to`
    by w, eased by the caller), screen glow 0..1, buzz = (dx, dy) jitter in figure D.  phone=None: the phone is put away."""
    d = cutter_hand(v, s) if cutter else {}
    ak, pk = _lkeys(v, s)
    i = 0 if v in ("front", "back") else 1
    if phone is None:
        d[ak] = "down"
        return d
    arm = PHONE_ARMS[phone][i]
    if to is not None: arm = _mix(arm, PHONE_ARMS[to][i], w)
    arm = dict(arm); h = arm["hand"]; arm["hand"] = (h[0] + buzz[0], h[1] + buzz[1])
    d[ak] = arm
    d[pk] = dict(type="phone", glow=glow) if glow > 0.0 else dict(type="phone", screen=dark_screen())   # off: black glass
    return d


def buzz(k, pulses, amp=0.012):
    """phone-in-glove buzz: (dx, dy) on alternate frames inside each pulse (k0, k1) of the shot, else (0, 0)."""
    for k0, k1 in pulses:
        if k0 <= k < k1:
            sg = 1 if k % 2 == 0 else -1
            return (amp * sg, 0.5 * amp * sg)
    return (0.0, 0.0)


def others(F, t, g, look_at=None, expr=None, heads=None, tos_expr="evasive", only=None, face=None):
    """Praew, James and Tos at their marks (or on `only`), looking at `look_at` (default Kong): Tos with his arms
    crossed, his right hand over the torn left sleeve.  expr: dict name -> expression; face: dict name -> facing
    vector (overrides look_at for that one)."""
    at = Vector(look_at) if look_at is not None else KM
    ex = dict(praew="worried", james="worried"); ex.update(expr or {})
    hd = heads or {}; fc = face or {}
    for key, nm, p_ in (("d_praew", "praew", PM), ("d_james", "james", JM)):
        if only is not None and nm not in only: continue
        a = getattr(F, key)
        fd = Vector(fc[nm]) if nm in fc else (at - p_); fd.z = 0; fd.normalize()
        kw = dict(expr=ex[nm], blink=C.blink(key, t), head=hd.get(nm, (0.0, 0.0, 0.0, 0.0)))
        if key == "d_james": kw["visor"] = "up"
        kw.update(talk(nm, g))
        stand(a, p_, face=facing(fd), arm_n="down", arm_f="down", arm_r="down", arm_l="down", **kw)
    if only is None or "tos" in only:
        a = F.d_tost
        if "tos" in fc:
            fd = Vector(fc["tos"]); fd.z = 0; fd.normalize()
        else:
            fd = (at - TM); fd.z = 0; fd.normalize()
            fd = (fd + Vector((0.0, -0.8, 0.0))).normalized()   # half turned away from them
        v, s = vs(F, TM, facing(fd))
        p = D9.poses("tos_torn", "tos_cross", view=v, s=s, expr=tos_expr)
        p.pop("view", None); p.pop("s", None)
        p["blink"] = C.blink("d_tost", t); p["head"] = hd.get("tos", (0.0, 0.0, 0.0, 0.0))
        stand(a, TM, face=facing(fd), view=v, s=s, **p)


# ================================================================================================ walking to a stop (S129-S131)
NORTH_V = Vector((0.0, 1.0, 0.0))
EAST_V = Vector((1.0, 0.0, 0.0))


def walk_clock(tw, t_stop, ease=0.22):
    """a walk's own clock brought to a halt at t_stop: unchanged until t_stop - ease, then eased (slope 1 -> 0) over
    2 * ease of shot time, then held."""
    if tw <= t_stop - ease: return tw
    x = min(tw - (t_stop - ease), 2.0 * ease)
    return t_stop - ease + ease * (1.0 - (1.0 - x / (2.0 * ease)) ** 2)


def stop_time(cyc, sc, length):
    """the first double-support moment (both soles down, mid of the 0.1-cycle window) once the root has covered
    `length` world units: the stride a walker caught mid-step is held in."""
    g = cyc.g; T = g.P["T"]
    t_len = length / (g.v * sc)
    n = math.floor(t_len / T)
    for c in (n + 0.05, n + 0.55, n + 1.05, n + 1.55):
        if c * T >= t_len - 0.25 * T: return c * T
    return t_len


T_KWALK = 12 / 24.0          # S129: Kong's first step (after the turn, k 0-12)
T_PGO = 6 / 24.0             # S129: Praew goes after him
K_LEN = 1.45                 # Kong covers about this before the strap stops him
P_GAIT = dict(T=0.62, step=0.80, lift=0.22, lean=8.0)        # her quick steps


def catch_marks(F):
    """(Kong's stop point, Praew's stop point, Kong's stop time, Praew's stop time, her start) for S129-S131:
    Kong walks north from KM; Praew walks from PM to 0.78 behind him and a hand's width to the camera side.
    Computed from the gait itself so every shot agrees."""
    c = F.__dict__.setdefault("_sc05_catch", {})
    if "m" in c: return c["m"]
    ka = F.d_kong5.a; pa = F.d_praew.a
    kc = walk_cyc(ka.spec); pc = walk_cyc(pa.spec, **P_GAIT)
    tk = stop_time(kc, ka.sc, K_LEN)
    k_stop = KM + NORTH_V * (kc.g.root_x(tk) * ka.sc)
    p_goal = k_stop - NORTH_V * 0.78 + EAST_V * 0.22
    d = p_goal - PM; d.z = 0.0; Ld = d.length; d.normalize()
    tp = stop_time(pc, pa.sc, Ld)
    p_start = p_goal - d * (pc.g.root_x(tp) * pa.sc)        # she lands on the goal exactly: her start is a little off PM
    c["m"] = (k_stop, p_goal, tk, tp, p_start, d)
    return c["m"]
