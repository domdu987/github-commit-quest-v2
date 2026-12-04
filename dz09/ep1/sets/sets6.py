"""sets6.py -- scene 06's location and its registration with ep1/pipe/stage_ep.py (its own module: sets.py, the stage
code and the hook are not edited).

    import sets6; sets6.register()          stage_ep.LOCATIONS["RIV"] = builder; stage_ep.ALIASES["SITE"] = "RIV"
    R = sets6.dress(F)                      riv.build + site6.build on the hook Stage (once per process)
    sets6.hook_off(F)                       the hook's deck and its lights out of this process (call in every shot)
    sets6.moon(watts)                       the hook's moon (a sun) at an explicit strength (0 = off)
    sets6.post(key, **more)                 post options a RIV / SITE shot merges into what it returns

RIV (the riverside street, the hospital gate, the pier lane) and SITE (the building site next to it) are one frame
(riv.py), so the two keys share one Blender process.  The hook Stage builds the expressway 450 D north of the hospital;
in this process its deck, the cars on it and its lights are hidden (hook_off) and only the city round it (ground-based
blocks, the far towers) and the hook's night sky stay.  The cast (CAST8), the hook's cutter rig and city_ground are left
alone.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import bpy
import core as K

_DONE = {}
DECK = (-1310.0, 30.0, -270.0, 2620.0)            # world x0, x1, y0, y1 of the hook's deck (and everything on it)
MINE = ("riv_", "site_", "sc06_", "ep1_riv", "ep1_site")
MOON_W = 1.2                                       # the hook's moon_key was 3.6 W/m2 on the deck; 1/3 here (the city's own
                                                   # light is the lamps; the moon only separates roofs and the sky line)

# Post options (see sets.POST): no post sparkle (all this dressing is index 4); the riverside keeps production's rain
# (post11.LEVELS as approved, no override); none under the slab of the site (rain there is the curtain card seen
# through the gap).
POST = {
    "RIV": {"sparkle": 0.0, "flat": {"GLOW": 0.20, "AMB": 0.45}},
    "SITE": {"sparkle": 0.0, "RAIN": 0.0, "SPLASH": 0.0, "flat": {"GLOW": 0.16, "AMB": 0.50}},
}


def post(key, **more):
    d = dict(POST[key]); d["flat"] = dict(d["flat"]); d.update(more); return d


def _in_deck(ob):
    if ob.type == "EMPTY" and ob.instance_collection is None: return False
    try:
        bb = [ob.matrix_world @ __import__("mathutils").Vector(c) for c in ob.bound_box]
    except Exception:
        return False
    x0 = min(p.x for p in bb); x1 = max(p.x for p in bb); y0 = min(p.y for p in bb); y1 = max(p.y for p in bb)
    z0 = min(p.z for p in bb)
    if x1 < DECK[0] or x0 > DECK[1] or y1 < DECK[2] or y0 > DECK[3]: return False
    return z0 > -20.0                               # on the deck (z 0); the city blocks stand on the ground (z -30)


def _deck_list(F):
    keep = set()
    cu = getattr(F, "cutter", None)
    if cu is not None: keep |= {o.name for o in K.tree(cu)}
    for a in list(getattr(F, "cast", [])) + list(getattr(F, "extras", [])):
        aa = getattr(a, "a", None)
        for o in (getattr(aa, "objects", None) or []): keep.add(o.name)
    bpy.context.view_layer.update()
    deck, lights = [], []
    for ob in bpy.data.objects:
        if ob.name in keep or ob.name == "city_ground" or ob.name.startswith(MINE): continue
        cols = {c.name for c in ob.users_collection}
        if "CAST8" in cols: continue
        if ob.type == "LIGHT":
            if ob.name != "moon_key": lights.append(ob.name)
            continue
        if cols & {"VEHICLES", "ROWS"}:
            deck.append(ob.name); continue
        if cols & {"SET", "DETAIL_V9", "DETAIL_V11", "MOON_GLINT_RECEIVERS"} and _in_deck(ob):
            deck.append(ob.name)
    return deck, lights


def hook_off(F):
    """hide the hook's deck and every hook light but the moon (called in each shot's rig AND frame: the hook Stage's own
    per-frame updates may switch its practicals back on)."""
    R = _DONE.get("R")
    if R is None: return
    for nm in R["deck"]:
        ob = bpy.data.objects.get(nm)
        if ob is not None and not ob.hide_render: ob.hide_render = True
    for nm in R["hook_lights"]:
        ob = bpy.data.objects.get(nm)
        if ob is not None and not ob.hide_render: ob.hide_render = True
    for ob in bpy.data.objects:                    # lights the hook Stage makes later (sparks, work lamp) are not ours
        if ob.type == "LIGHT" and not ob.hide_render and ob.name != "moon_key" and not ob.name.startswith(MINE) \
                and ob.name not in R["deck"]:
            ob.hide_render = True


def moon(watts=MOON_W):
    ob = bpy.data.objects.get("moon_key")
    if ob is None: return None
    ad = ob.data.animation_data
    if ad and ad.action: ob.data.animation_data_clear()
    ob.data.energy = max(watts, 0.0); ob.hide_render = watts <= 0
    return ob


def dress(F):
    if "R" in _DONE: return _DONE["R"]
    import riv, site6 as site                     # (site6: the name 'site' is Python's own startup module)
    R = dict(riv=riv.build(F.A), site=site.build(F.A))
    R["deck"], R["hook_lights"] = _deck_list(F)
    _DONE["R"] = R
    print("sets6: RIV + SITE built; %d hook deck objects and %d hook lights hidden in this process" % (len(R["deck"]), len(R["hook_lights"])), flush=True)
    hook_off(F); moon(MOON_W)
    return R


def register():
    PIPE = os.path.join(HERE, "..", "pipe")
    for p in (PIPE, os.path.join(HERE, "..", "..", "v10", "film")):
        if p not in sys.path: sys.path.insert(0, os.path.abspath(p))
    import stage_ep

    def builder(tier, W, H, threads, spp):
        import stage
        F = stage.Stage(tier, W, H, threads=threads, spp=spp)
        stage_ep._neutral_begin(F)
        F.sets = dress(F)
        F.sets_post = post("RIV")
        K.retarget(F.cam)
        return F
    stage_ep.LOCATIONS["RIV"] = builder
    stage_ep.ALIASES["SITE"] = "RIV"
    return stage_ep
