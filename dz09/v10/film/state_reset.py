"""state_reset.py -- OPT-IN (DZ09_STATE_RESET=1): every Stage.begin() first puts back the scene state the set had when
the process's FIRST begin() started (set built and dressed, no shot run yet), so a shot renders the same whether it is
the first shot of its process or follows any other shot.  Default (variable unset): stage.py never imports this module.

    DZ09_STATE_RESET=1     restore at every begin()
    DZ09_STATE_RESET=dry   restore nothing, only report what differs from the snapshot (what the shot inherits)
    DZ09_STATE_RESET_LOG=/path/x.jsonl   one JSON line per begin() with everything restored (or found, in dry mode)

Snapshot (taken once, at the first begin(), before the shot's setup) and restore (only what differs):
  work lamp     the beauty._WL objects; a moved / rebuilt / hidden lamp is rebuilt with the arguments of the last
                place_work_lamp() call before the snapshot (none: the build's default lamp), then its values set back
  objects       every non-cast object that existed: its exact local transform (rotation mode, location, every rotation
                form, scale, deltas -- written back as numbers, not as a matrix: see _xf), hide_render / hide_viewport, ray visibility,
                pass_index, its mesh datablock and object-level material slots; Stage._hid / _moved entries of those
                objects are dropped (begin() would otherwise move them back to a matrix taken after the snapshot)
  order         the object order of every collection of the scene (CAST8 included, the light-linking ones are not in
                the scene): first the objects of the snapshot in their snapshot order, then every object made since, by
                NAME -- at begin() and again before every render(), because pose() makes cards during frame().  Cycles
                takes the objects in this order (light distribution, BVH): another order = the same picture with
                another noise.  So a card made by an earlier shot and one made by this shot sit in the same place.
  meshes        material slot lists (x1.alarm, x2.beacons, door glass swaps)
  lights        energy, colour, size, spot size/blend, angle, shadow; light-linking BLOCKER collection (a light not in
                the snapshot gets none); CAST8_proxies membership.  receiver_collection is NOT touched (FILM_skin is
                linked lazily at an actor's first apply and must stay)
  collections   hide flags, view-layer exclude / hide / holdout / indirect
  materials     input values and image of every node of every material that existed and is not a cast material;
                world node values; camera data and camera custom properties; scene.camera / scene.world
  animation     the action of an object / light that had one (sets6.moon() clears the moon's)
  render        a list of render / cycles / view settings
  actors        cast + extras: shadow_light None (proxy re-placed), card pitch as built, no walk lock, extras' facing,
                view, side, pass index, breath, glow and ppd, the built spec (a swapped spec forces a re-pose)
  globals       shade9.OVERRIDE, post11.LEVELS, stage8.FLAT / FLAT_DEFAULT, stage.SKIN, beauty.WORK_LAMP / MOON_DIR,
                finish11.P, render state scalars, sc03_lib._SKIN, the scalar / matrix entries of the set modules' _S
                (cab lift, x2 truck home ...); keys a shot added are removed
  stage         lamp_info None
Also, with DZ09_STATE_RESET=1 only:
  unposed actors   an actor no shot of the process has posed yet keeps its proxy (shadow caster) and contact plane
                render-visible at the world origin (Act.apply() hides only posed actors): a fresh process renders them,
                a process that posed the actor before does not.  With the reset an invisible actor is hidden posed or not.
  lazy dressing    sets.dress() of a set first dressed inside a shot's setup() (X1 in sc02): what that call changes and
                makes is folded into the snapshot, so later begin() calls keep it (the cached dress is not called again).
Not restored (reported in the log where seen): objects / materials / lights created after the snapshot (render-visible
ones listed as new_visible), mesh geometry, modifiers, constraints, drivers, parenting, node groups, attributes shots
add to the Stage object, nested set state.
"""
import os, sys, json, time, copy
import bpy
from mathutils import Matrix, Vector, Color, Euler, Quaternion

MODE = os.environ.get("DZ09_STATE_RESET", "")            # "1" restore, "dry" report only
LOG = os.environ.get("DZ09_STATE_RESET_LOG") or ""
EPS = 1e-6
ST = None                                                # the stage module
SNAP = None
_LAMP = {"last": None}                                   # the last place_work_lamp() call: (args, kwargs)
_N = {"begin": 0, "shot": None}
_F = {}                                                  # the Stage of the process (for the lazy-dress fold)

OBJ_FLAGS = ("hide_render", "hide_viewport", "visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission",
             "visible_volume_scatter", "visible_shadow", "pass_index")
LIGHT_VALS = ("energy", "color", "shadow_soft_size", "spot_size", "spot_blend", "angle", "use_shadow")
CAM_VALS = ("type", "lens", "clip_start", "clip_end", "shift_x", "shift_y", "sensor_fit", "sensor_width", "sensor_height", "ortho_scale")
DOF_VALS = ("use_dof", "focus_distance", "aperture_fstop", "aperture_ratio", "aperture_blades")
RENDER_VALS = (("render", ("film_transparent", "use_motion_blur", "filter_size", "use_border", "use_crop_to_border",
                           "border_min_x", "border_max_x", "border_min_y", "border_max_y", "resolution_x", "resolution_y")),
               ("cycles", ("adaptive_threshold", "adaptive_min_samples", "use_adaptive_sampling", "max_bounces", "diffuse_bounces",
                           "glossy_bounces", "transmission_bounces", "volume_bounces", "transparent_max_bounces",
                           "sample_clamp_direct", "sample_clamp_indirect", "caustics_reflective", "caustics_refractive",
                           "blur_glossy", "light_sampling_threshold", "use_denoising", "denoiser", "seed", "use_animated_seed",
                           "filter_width", "volume_step_rate", "use_light_tree")),
               ("view_settings", ("view_transform", "look", "exposure", "gamma")))
ACT_VALS = ("face", "view", "s", "pidx", "breath")
GLOBALS = (("shade9", "OVERRIDE"), ("shade9", "LOOK"), ("shade9", "DEFAULT_LIGHT"), ("post11", "LEVELS"), ("stage8", "FLAT"),
           ("stage8", "FLAT_DEFAULT"), ("stage", "SKIN"), ("beauty", "WORK_LAMP"), ("beauty", "MOON_DIR"), ("finish11", "P"),
           ("sc03_lib", "_SKIN"))
SET_MODS = ("x1", "x2", "cab", "gear", "under", "stair", "sedan", "riv", "site6")
SCALAR = (int, float, bool, str, type(None))
STAGE_OWN = {"_hd", "_begin_n", "post", "pct", "heads", "_lamp_done", "g", "shot", "_door0"}   # set by begin() / frame() themselves


# ================================================================================================ small helpers
def _val(v):
    """a comparable / restorable copy of an RNA value."""
    if isinstance(v, SCALAR): return v
    if isinstance(v, Matrix): return v.copy()
    if isinstance(v, bpy.types.ID): return ("ID", v.name)
    try: return tuple(v)
    except TypeError: return v


XF = ("location", "rotation_euler", "rotation_quaternion", "rotation_axis_angle", "scale",
      "delta_location", "delta_rotation_euler", "delta_rotation_quaternion", "delta_scale")


def _xf(o):
    """the exact local transform: rotation mode + every rotation form + scale + deltas.  It is restored as these numbers
    and not through matrix_basis: a matrix write is decomposed again and leaves last-bit errors (the camera's scale
    becomes 0.99999994) that the shot code never overwrites, and a last-bit camera change alone re-rolls the 2-spp grain."""
    return (o.rotation_mode,) + tuple(tuple(getattr(o, k)) for k in XF)


def _set_xf(o, x):
    if o.rotation_mode != x[0]: o.rotation_mode = x[0]       # converts the rotation values: all forms are written below
    for k, v in zip(XF, x[1:]):
        if tuple(getattr(o, k)) != v: setattr(o, k, v)


def _same(a, b):
    if isinstance(a, Matrix) and isinstance(b, Matrix):
        return all(abs(a[i][j] - b[i][j]) <= EPS for i in range(len(a)) for j in range(len(a[0])))
    if isinstance(a, float) and isinstance(b, (float, int)) or isinstance(b, float) and isinstance(a, (float, int)):
        return abs(a - b) <= EPS * max(1.0, abs(a), abs(b))
    if isinstance(a, tuple) and isinstance(b, tuple):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    return a == b


def _cast_objects():
    out = set()
    for c in bpy.data.collections:
        if c.name.startswith("CAST8"):
            for o in c.all_objects: out.add(o.name)
    return out


def _mod(name):
    return sys.modules.get(name)


def _node_vals(nt):
    """{(node, input index): value} of every plain input and {(node, 'image'): name} of every image node."""
    out = {}
    if nt is None: return out
    for nd in nt.nodes:
        for i, inp in enumerate(nd.inputs):
            if inp.is_linked or not hasattr(inp, "default_value"): continue
            if inp.type not in ("VALUE", "INT", "BOOLEAN", "RGBA", "VECTOR"): continue
            try: out[(nd.name, i)] = _val(inp.default_value)
            except Exception: pass
        if nd.type == "TEX_IMAGE":
            out[(nd.name, "image")] = nd.image.name if nd.image else None
    return out


def _set_node_vals(nt, want, now):
    n = 0
    for key, v in want.items():
        if key in now and _same(now[key], v): continue
        nd = nt.nodes.get(key[0])
        if nd is None: continue
        try:
            if key[1] == "image": nd.image = bpy.data.images.get(v) if v else None
            else: nd.inputs[key[1]].default_value = v
            n += 1
        except Exception: pass
    return n


def _anim(idb):
    ad = getattr(idb, "animation_data", None)
    if ad is None or ad.action is None: return None
    slot = getattr(ad, "action_slot", None)
    return (ad.action.name, getattr(slot, "identifier", None) if slot else None)


def _walk_lc(lc, out):
    out[lc.name] = (lc.exclude, lc.hide_viewport, lc.holdout, lc.indirect_only)
    for c in lc.children: _walk_lc(c, out)


def _lcs(view_layer):
    out = {}
    _walk_lc(view_layer.layer_collection, out)
    return out


def _scene_colls():
    """(key, collection) of the scene's collection tree, depth first: the master collection (key None) and every
    collection linked under it (the ones Cycles gets objects from, in this order)."""
    out, seen = [], set()

    def walk(c, key):
        if key in seen: return
        seen.add(key); out.append((key, c))
        for ch in c.children: walk(ch, ch.name)
    walk(bpy.context.scene.collection, None)
    return out


def _ll_colls():
    """collections used for light / shadow linking: a relink would reset their per-object link state."""
    out = set()
    for ob in bpy.data.objects:
        ll = getattr(ob, "light_linking", None)
        if ll is None: continue
        for c in (ll.receiver_collection, ll.blocker_collection):
            if c is not None: out.add(c.name)
    return out


def _set_lc(lc, want, n):
    w = want.get(lc.name)
    if w is not None and (lc.exclude, lc.hide_viewport, lc.holdout, lc.indirect_only) != w:
        if lc.exclude != w[0]: lc.exclude = w[0]
        lc.hide_viewport, lc.holdout, lc.indirect_only = w[1], w[2], w[3]; n.append(lc.name)
    for c in lc.children: _set_lc(c, want, n)


# ================================================================================================ snapshot
def _lamp_state(B):
    out = {}
    for nm in list(B._WL):
        o = bpy.data.objects.get(nm)
        if o is None: continue
        out[nm] = dict(m=o.matrix_basis.copy(), x=_xf(o), hide=(o.hide_render, o.hide_viewport),
                       light={k: _val(getattr(o.data, k)) for k in LIGHT_VALS if hasattr(o.data, k)} if o.type == "LIGHT" else None)
    return out


def snapshot(F):
    t0 = time.time()
    B = _mod("beauty")
    cast = _cast_objects()
    S = dict(objects={}, meshes={}, lights={}, blockers={}, proxies=None, colls={}, lcs={}, mats={}, world=None, cam={},
             render={}, actors={}, glob={}, setmods={}, lamp=None, lamp_args=None, attrs=set(F.__dict__), anim={})
    if B is not None:
        S["lamp"] = _lamp_state(B); S["lamp_names"] = list(B._WL); S["lamp_args"] = _LAMP["last"]
        S["lamp_head"] = tuple(F.A.get("work_lamp", ())) if hasattr(F, "A") else None
    cast_mats = set()
    for ob in bpy.data.objects:
        if ob.name in cast:
            for sl in ob.material_slots:
                if sl.material: cast_mats.add(sl.material.name)
            continue
        S["objects"][ob.name] = dict(m=ob.matrix_basis.copy(), x=_xf(ob), f=tuple(getattr(ob, k) for k in OBJ_FLAGS),
                                     data=ob.data.name if ob.type == "MESH" and ob.data else None,
                                     oslots={i: (sl.material.name if sl.material else None) for i, sl in enumerate(ob.material_slots) if sl.link == "OBJECT"})
        a = _anim(ob)
        if a: S["anim"][("OB", ob.name)] = a
        if ob.type == "LIGHT":
            S["lights"][ob.name] = {k: _val(getattr(ob.data, k)) for k in LIGHT_VALS if hasattr(ob.data, k)}
            S["blockers"][ob.name] = ob.light_linking.blocker_collection.name if ob.light_linking.blocker_collection else None
            a = _anim(ob.data)
            if a: S["anim"][("LA", ob.name)] = a
    set_meshes = set(ob.data.name for ob in bpy.data.objects if ob.type == "MESH" and ob.data and ob.name not in cast)
    cast_meshes = set(ob.data.name for ob in bpy.data.objects if ob.type == "MESH" and ob.data and ob.name in cast)
    for me in bpy.data.meshes:                               # set meshes only: an actor's proxy gets its material at its
        if me.users and me.name in set_meshes and me.name not in cast_meshes:     # first pose, and keeps it
            S["meshes"][me.name] = [m.name if m else None for m in me.materials]
    px = bpy.data.collections.get("CAST8_proxies")
    S["proxies"] = sorted(o.name for o in px.objects) if px else []
    for c in bpy.data.collections: S["colls"][c.name] = (c.hide_render, c.hide_viewport)
    S["lcs"] = _lcs(bpy.context.view_layer)
    S["ll_colls"] = _ll_colls(); S["corder"] = {}
    for key, c in _scene_colls():
        if key in S["ll_colls"]: continue
        S["corder"][key] = [o.name for o in c.objects]
    for m in bpy.data.materials:
        if m.name in cast_mats or not m.use_nodes or m.node_tree is None: continue
        if any(nd.type == "GROUP" and nd.node_tree and nd.node_tree.name.startswith("DZ8_flat") for nd in m.node_tree.nodes): continue
        S["mats"][m.name] = _node_vals(m.node_tree)
    sc = bpy.context.scene
    S["scene_camera"] = sc.camera.name if sc.camera else None
    S["scene_world"] = sc.world.name if sc.world else None
    if sc.world and sc.world.use_nodes: S["world"] = _node_vals(sc.world.node_tree)
    cam = getattr(F, "cam", None)
    if cam is not None:
        S["cam"] = dict(name=cam.name, data={k: _val(getattr(cam.data, k)) for k in CAM_VALS},
                        dof={k: _val(getattr(cam.data.dof, k)) for k in DOF_VALS},
                        dof_obj=cam.data.dof.focus_object.name if cam.data.dof.focus_object else None,
                        props={k: copy.deepcopy(_val(v)) for k, v in cam.items()})
    for grp, keys in RENDER_VALS:
        o = getattr(sc, grp, None)
        if o is None: continue
        for k in keys:
            if hasattr(o, k): S["render"][(grp, k)] = _val(getattr(o, k))
    for act in list(F.cast) + list(getattr(F, "extras", [])):
        x = act.a
        S["actors"][id(act)] = dict(vals={k: copy.deepcopy(getattr(act, k, None)) for k in ACT_VALS}, spec=x.spec,
                                    pitch=getattr(act, "_sr_pitch0", x.pitch_override), ppd=x.ppd,
                                    glow=(getattr(x, "glow_color", None), getattr(x, "glow_strength", None)))
    for mn, attr in GLOBALS:
        m = _mod(mn)
        if m is not None and hasattr(m, attr): S["glob"][(mn, attr)] = copy.deepcopy(getattr(m, attr))
    X = getattr(B, "X", None) if B is not None else None
    if X is not None and isinstance(getattr(X, "_STATE", None), dict):
        S["xstate"] = {k: copy.deepcopy(v) for k, v in X._STATE.items() if isinstance(v, SCALAR + (tuple,))}
    for mn in SET_MODS:
        m = _mod(mn)
        if m is None or not isinstance(getattr(m, "_S", None), dict): continue
        S["setmods"][mn] = {k: (v.copy() if isinstance(v, (Matrix, Vector)) else v) for k, v in m._S.items()
                            if isinstance(v, SCALAR + (Matrix, Vector))}
    S["t"] = round(time.time() - t0, 3)
    S["counts"] = dict(objects=len(S["objects"]), lights=len(S["lights"]), mats=len(S["mats"]), meshes=len(S["meshes"]))
    return S


# ================================================================================================ diff / restore
def _restore(F, shot):
    """put back everything that differs from SNAP (MODE '1') or only list it (MODE 'dry'); returns the report."""
    S = SNAP; do = MODE == "1"; R = {}
    B = _mod("beauty")
    # ---- module globals
    g = []
    for (mn, attr), v in S["glob"].items():
        m = _mod(mn)
        if m is None or not hasattr(m, attr): continue
        cur = getattr(m, attr)
        if isinstance(v, dict) and isinstance(cur, dict):
            if cur != v:
                g.append("%s.%s" % (mn, attr))
                if do: cur.clear(); cur.update(copy.deepcopy(v))
        elif not _same(_val(cur), _val(v)):
            g.append("%s.%s" % (mn, attr))
            if do: setattr(m, attr, copy.deepcopy(v))
    for (mn, attr) in GLOBALS:                               # a module first imported after the snapshot (sc03_lib, shade9)
        m = _mod(mn)
        if m is None or (mn, attr) in S["glob"] or not hasattr(m, attr): continue
        if attr in ("OVERRIDE", "_SKIN") and getattr(m, attr):
            g.append("%s.%s(new)" % (mn, attr))
            if do: getattr(m, attr).clear()
    X = getattr(B, "X", None) if B is not None else None
    if X is not None and "xstate" in S:
        for k, v in S["xstate"].items():
            if k != "pct" and not _same(_val(X._STATE.get(k)), _val(v)):
                g.append("X._STATE.%s" % k)
                if do: X._STATE[k] = copy.deepcopy(v)
    for mn in SET_MODS:
        m = _mod(mn)
        if m is None or not isinstance(getattr(m, "_S", None), dict): continue
        want = S["setmods"].get(mn, {})
        for k in list(m._S):
            v = m._S[k]
            if not isinstance(v, SCALAR + (Matrix, Vector)): continue
            if k not in want:
                g.append("%s._S[%s](added)" % (mn, k))
                if do: del m._S[k]
            elif not _same(_val(v), _val(want[k])):
                g.append("%s._S[%s]" % (mn, k))
                if do: m._S[k] = want[k].copy() if isinstance(want[k], (Matrix, Vector)) else want[k]
        for k, v in want.items():
            if k not in m._S:
                g.append("%s._S[%s](removed)" % (mn, k))
                if do: m._S[k] = v.copy() if isinstance(v, (Matrix, Vector)) else v
    if g: R["globals"] = g
    # ---- work lamp
    if B is not None and S.get("lamp") is not None:
        now = _lamp_state(B)
        moved = list(B._WL) != S["lamp_names"] or any(nm not in now or not _same(now[nm]["m"], d["m"]) for nm, d in S["lamp"].items())
        vals = [nm for nm, d in S["lamp"].items() if nm in now and (now[nm]["hide"] != d["hide"] or (d["light"] and any(not _same(now[nm]["light"][k], v) for k, v in d["light"].items())))]
        if moved or vals:
            R["work_lamp"] = dict(rebuilt=bool(moved), values=vals,
                                  head=[round(x, 3) for x in F.A.get("work_lamp", ())] if hasattr(F, "A") else None)
            if do and moved:
                args, kw = S["lamp_args"] or ((), {})
                B.place_work_lamp(F.A, *args, **kw)
            if do:
                for nm, d in S["lamp"].items():
                    o = bpy.data.objects.get(nm)
                    if o is None: continue
                    _set_xf(o, d["x"]); o.hide_render, o.hide_viewport = d["hide"]
                    if d["light"]:
                        for k, v in d["light"].items(): setattr(o.data, k, v)
                if S.get("lamp_head"): F.A["work_lamp"] = S["lamp_head"]
    # ---- objects
    om, of, od, oo, gone, ulp = [], [], [], [], 0, 0
    for nm, d in S["objects"].items():
        ob = bpy.data.objects.get(nm)
        if ob is None: gone += 1; continue
        if _xf(ob) != d["x"]:
            if not _same(ob.matrix_basis, d["m"]): om.append(nm)
            else: ulp += 1                                       # last-bit only (a matrix written back somewhere)
            if do: _set_xf(ob, d["x"])
        f = tuple(getattr(ob, k) for k in OBJ_FLAGS)
        if f != d["f"]:
            of.append(nm)
            if do:
                for k, v, c in zip(OBJ_FLAGS, d["f"], f):
                    if v != c: setattr(ob, k, v)
        if d["data"] and ob.data and ob.data.name != d["data"] and bpy.data.meshes.get(d["data"]) is not None:
            od.append(nm)
            if do: ob.data = bpy.data.meshes[d["data"]]
        for i, mn_ in d["oslots"].items():
            if i < len(ob.material_slots) and (ob.material_slots[i].material.name if ob.material_slots[i].material else None) != mn_:
                oo.append(nm)
                if do: ob.material_slots[i].material = bpy.data.materials.get(mn_) if mn_ else None
    if om: R["obj_matrix"] = om
    if ulp: R["obj_last_bit"] = ulp
    if of: R["obj_flags"] = of
    if od: R["obj_mesh"] = od
    if oo: R["obj_slots"] = oo
    if gone: R["obj_gone"] = gone
    if do and hasattr(F, "_hid"):                            # begin() must not re-show / re-move what was restored here
        F._hid = [o for o in F._hid if _alive(o) and o.name not in S["objects"]]
        F._moved = [(o, m) for o, m in F._moved if _alive(o) and o.name not in S["objects"]]
    ms = []
    for nm, want in S["meshes"].items():
        me = bpy.data.meshes.get(nm)
        if me is None: continue
        cur = [m.name if m else None for m in me.materials]
        if cur != want:
            ms.append(nm)
            if do:
                if len(cur) == len(want):
                    for i, w in enumerate(want): me.materials[i] = bpy.data.materials.get(w) if w else None
                else:
                    me.materials.clear()
                    for w in want: me.materials.append(bpy.data.materials.get(w) if w else None)
    if ms: R["mesh_materials"] = ms
    # ---- object order in the collections (see _order); at begin() a snapshot object a shot unlinked is linked back
    ro = _order(S, True, do)
    if ro: R["object_order"] = ro
    # ---- lights, light linking
    lv, lb = [], []
    for ob in bpy.data.objects:
        if ob.type != "LIGHT": continue
        want = S["lights"].get(ob.name)
        if want:
            bad = [k for k, v in want.items() if not _same(_val(getattr(ob.data, k)), v)]
            if bad:
                lv.append("%s:%s" % (ob.name, ",".join(bad)))
                if do:
                    for k in bad: setattr(ob.data, k, want[k])
        wb = S["blockers"].get(ob.name)
        cb = ob.light_linking.blocker_collection.name if ob.light_linking.blocker_collection else None
        if cb != wb:
            lb.append(ob.name)
            if do: ob.light_linking.blocker_collection = bpy.data.collections.get(wb) if wb else None
    if lv: R["light_values"] = lv
    if lb: R["blockers"] = lb
    px = bpy.data.collections.get("CAST8_proxies")
    if px is not None:
        extra = [o for o in px.objects if o.name not in S["proxies"]]
        if extra:
            R["proxy_links"] = len(extra)
            if do:
                for o in extra: px.objects.unlink(o)
    # ---- animation (an action a shot removed)
    an = []
    for (kind, nm), (act, slot) in S["anim"].items():
        ob = bpy.data.objects.get(nm)
        if ob is None: continue
        idb = ob if kind == "OB" else ob.data
        if _anim(idb) != (act, slot) and bpy.data.actions.get(act) is not None:
            an.append("%s:%s" % (kind, nm))
            if do:
                try:
                    ad = idb.animation_data or idb.animation_data_create()
                    ad.action = bpy.data.actions[act]
                    if slot and hasattr(ad, "action_slot"):
                        for s_ in ad.action.slots:
                            if s_.identifier == slot: ad.action_slot = s_
                except Exception as ex: an.append("failed:%s" % ex)
    if an: R["animation"] = an
    # ---- collections
    cl = []
    for c in bpy.data.collections:
        w = S["colls"].get(c.name)
        if w is not None and (c.hide_render, c.hide_viewport) != w:
            cl.append(c.name)
            if do: c.hide_render, c.hide_viewport = w
    if cl: R["collections"] = cl
    lcn = []
    if do: _set_lc(bpy.context.view_layer.layer_collection, S["lcs"], lcn)
    else:
        now = _lcs(bpy.context.view_layer); lcn = [k for k, v in S["lcs"].items() if k in now and now[k] != v]
    if lcn: R["layer_collections"] = lcn
    # ---- materials, world, camera, scene
    mv = []
    for nm, want in S["mats"].items():
        m = bpy.data.materials.get(nm)
        if m is None or m.node_tree is None: continue
        now = _node_vals(m.node_tree)
        if any(k in now and not _same(now[k], v) for k, v in want.items()):
            mv.append(nm)
            if do: _set_node_vals(m.node_tree, want, now)
    if mv: R["material_values"] = mv
    sc = bpy.context.scene
    if (sc.camera.name if sc.camera else None) != S["scene_camera"]:
        R["scene_camera"] = sc.camera.name if sc.camera else None
        if do: sc.camera = bpy.data.objects.get(S["scene_camera"])
    if (sc.world.name if sc.world else None) != S["scene_world"]:
        R["scene_world"] = sc.world.name if sc.world else None
        if do: sc.world = bpy.data.worlds.get(S["scene_world"])
    if S["world"] is not None and sc.world and sc.world.node_tree:
        now = _node_vals(sc.world.node_tree)
        if any(k in now and not _same(now[k], v) for k, v in S["world"].items()):
            R["world_values"] = True
            if do: _set_node_vals(sc.world.node_tree, S["world"], now)
    cam = getattr(F, "cam", None)
    if cam is not None and S["cam"]:
        c = S["cam"]; bad = [k for k, v in c["data"].items() if not _same(_val(getattr(cam.data, k)), v)]
        bad += ["dof." + k for k, v in c["dof"].items() if not _same(_val(getattr(cam.data.dof, k)), v)]
        if (cam.data.dof.focus_object.name if cam.data.dof.focus_object else None) != c["dof_obj"]: bad.append("dof.focus_object")
        now = {k: _val(v) for k, v in cam.items()}
        pk = [k for k in set(now) | set(c["props"]) if k not in now or k not in c["props"] or not _same(now[k], c["props"][k])]
        if bad or pk:
            R["camera"] = bad + ["prop:" + k for k in pk]
            if do:
                for k in c["data"]: setattr(cam.data, k, c["data"][k])
                for k in c["dof"]: setattr(cam.data.dof, k, c["dof"][k])
                cam.data.dof.focus_object = bpy.data.objects.get(c["dof_obj"]) if c["dof_obj"] else None
                for k in list(cam.keys()):
                    if k not in c["props"]: del cam[k]
                for k, v in c["props"].items(): cam[k] = v
    rv = []
    for (grp, k), v in S["render"].items():
        o = getattr(sc, grp)
        if not _same(_val(getattr(o, k)), v):
            rv.append("%s.%s" % (grp, k))
            if do:
                try: setattr(o, k, v)
                except Exception: pass
    if rv: R["render"] = rv
    # ---- actors
    ac = []
    for act in list(F.cast) + list(getattr(F, "extras", [])):
        x = act.a; w = S["actors"].get(id(act)); ch = []
        sl = getattr(x, "shadow_light", None)
        if sl is not None:
            ch.append("shadow_light")
            if do: x.shadow_light = None; x._place_proxy()
        p0 = getattr(act, "_sr_pitch0", w["pitch"] if w else x.pitch_override)
        if x.pitch_override != p0:
            ch.append("pitch")
            if do: x.pitch_override = p0
        if x.walk_lock is not None:
            ch.append("walk_lock")
            if do: x.walk_lock = None
        if w is not None:
            for k, v in w["vals"].items():
                if getattr(act, k, None) != v and act in getattr(F, "extras", []):
                    ch.append(k)
                    if do: setattr(act, k, copy.deepcopy(v))
            if x.spec is not w["spec"]:
                ch.append("spec")
                if do:
                    x.spec = w["spec"]; act.key = None
                    if hasattr(act, "_spec"): delattr(act, "_spec")
            if act in getattr(F, "extras", []):
                if (getattr(x, "glow_color", None), getattr(x, "glow_strength", None)) != w["glow"]:
                    ch.append("glow")
                    if do: x.set_glow(*w["glow"])
                if x.ppd != w["ppd"]:
                    ch.append("ppd")
                    if do: x.ppd = w["ppd"]; act.key = None
        if ch: ac.append("%s:%s" % (act.name, ",".join(ch)))
    if ac: R["actors"] = ac
    if getattr(F, "lamp_info", None) is not None:
        R["lamp_info"] = True
        if do: F.lamp_info = None
    added = sorted(k for k in set(F.__dict__) - S["attrs"] - STAGE_OWN if not k.startswith("_sr"))
    if added: R["stage_attrs_not_restored"] = added
    nv = _new_visible(S)
    if nv: R["new_visible"] = nv
    if do and R: bpy.context.view_layer.update()
    return R


def _order(S, at_begin, do):
    """the object order of every collection of the scene tree: the snapshot's objects in the snapshot order, then the
    objects linked since then sorted by name (a card made by the previous shot and a card made by this shot end up in
    the same place).  at_begin: a snapshot object a shot unlinked from the collection is linked back (before a render
    only the order changes).  Light-linking collections are never relinked (that resets their per-object link state)."""
    ro = []
    skip = S["ll_colls"] | _ll_colls()
    for key, c in _scene_colls():
        if key in skip: continue
        want = S["corder"].get(key, [])
        cur = [o.name for o in c.objects]
        cs, ws = set(cur), set(want)
        if at_begin: head = [n for n in want if n in cs or bpy.data.objects.get(n) is not None]
        else: head = [n for n in want if n in cs]
        target = head + sorted(n for n in cur if n not in ws)
        if cur == target: continue
        i = 0
        while i < min(len(cur), len(target)) and cur[i] == target[i]: i += 1
        ro.append("%s:%d" % (c.name, len(target) - i))
        if do:
            for n in target[i:]:
                o = bpy.data.objects.get(n)
                if o is None: continue
                if c.objects.get(n) is not None: c.objects.unlink(o)
                c.objects.link(o)
    return ro


def _new_visible(S, limit=12):
    """render-visible non-cast objects that did not exist at the snapshot (made by this process's earlier shots):
    NOT hidden (a shot may use what an earlier one made), only reported."""
    cast = _cast_objects()
    hid = set(c.name for c in bpy.data.collections if c.hide_render)
    out = [o.name for o in bpy.data.objects if o.name not in S["objects"] and o.name not in cast and not o.hide_render
           and o.type not in ("EMPTY", "CAMERA") and o.users_collection and not any(c.name in hid for c in o.users_collection)]
    return (sorted(out)[:limit] + (["... %d in all" % len(out)] if len(out) > limit else [])) if out else None


def _fold(pre, post):
    """fold what a lazy dress call changed / made (post vs pre) into SNAP."""
    n = 0
    for sec in ("objects", "meshes", "lights", "blockers", "anim", "colls", "lcs", "mats", "corder", "setmods"):
        a, b = pre.get(sec) or {}, post.get(sec) or {}
        for k, v in b.items():
            if k not in a or a[k] != v:
                SNAP[sec][k] = v; n += 1
    SNAP["ll_colls"] = SNAP["ll_colls"] | post.get("ll_colls", set())
    if post.get("world") is not None and post["world"] != pre.get("world"): SNAP["world"] = post["world"]; n += 1
    if post.get("proxies") != pre.get("proxies"): SNAP["proxies"] = post["proxies"]; n += 1
    return n


def _wrap_lazy():
    """sets.dress(): a set first dressed inside a shot's setup() (cached in sets._DONE) -> fold it into the snapshot."""
    m = sys.modules.get("sets")
    if m is None or not callable(getattr(m, "dress", None)) or getattr(m.dress, "_sr", False): return
    d0 = m.dress

    def dress(A, key, *a, **k):
        kk = {"X1S": "X1s", "X2C": "X2c"}.get(key, key)
        F = _F.get("F")
        if not isinstance(SNAP, dict) or F is None or kk in getattr(m, "_DONE", {}):
            return d0(A, key, *a, **k)
        t0 = time.time(); pre = snapshot(F)
        r = d0(A, key, *a, **k)
        n = _fold(pre, snapshot(F))
        rec = dict(kind="fold", shot=_N["shot"], dress=kk, items=n, t=round(time.time() - t0, 3))
        print("STATE_RESET lazy dress %s (in %s) folded into the snapshot: %d items" % (kk, _N["shot"], n), flush=True)
        _log(rec)
        return r
    dress._sr = True
    m.dress = dress


def _log(rec):
    if LOG:
        try:
            with open(LOG, "a") as fh: fh.write(json.dumps(rec, default=str) + "\n")
        except OSError as ex:                                # never stop a render for the log (a relative path breaks after the runner's chdir)
            if not _N.get("log_warned"):
                _N["log_warned"] = True
                print("STATE_RESET WARNING: cannot write DZ09_STATE_RESET_LOG=%r (%r): no log" % (LOG, ex), flush=True)


def _alive(o):
    try:
        o.name; return True
    except ReferenceError:
        return False


def _reset(F, shot):
    global SNAP
    _N["begin"] += 1
    sid = getattr(shot, "ID", getattr(shot, "__name__", "?"))
    _N["shot"] = sid; _F["F"] = F
    t0 = time.time()
    if SNAP is False: return
    _wrap_lazy()
    if SNAP is None:
        try:
            SNAP = snapshot(F)
        except Exception as ex:
            import traceback; traceback.print_exc()
            print("STATE_RESET ERROR: no snapshot (%r): nothing will be restored in this process" % ex, flush=True)
            SNAP = False
        if SNAP is False: return
        rec = dict(begin=_N["begin"], shot=sid, mode=MODE, snapshot=SNAP["counts"], t=SNAP["t"])
        print("STATE_RESET snapshot at first begin (%s): %s in %.2f s" % (sid, SNAP["counts"], SNAP["t"]), flush=True)
    else:
        try:
            R = _restore(F, shot)
        except Exception as ex:                              # never stop a render: report loudly, render what is there
            import traceback; traceback.print_exc()
            R = {"ERROR": repr(ex)}
            print("STATE_RESET ERROR before %s: %r (state only partly restored)" % (sid, ex), flush=True)
        rec = dict(begin=_N["begin"], shot=sid, mode=MODE, restored=R, t=round(time.time() - t0, 3))
        short = {k: (v if isinstance(v, (bool, int, dict)) else (len(v) if len(v) > 4 else v)) for k, v in R.items()}
        print("STATE_RESET %s %s (%.2f s): %s" % ("restored before" if MODE == "1" else "DRY: inherited by", sid, rec["t"],
                                                  json.dumps(short, default=str) if R else "nothing"), flush=True)
    _log(rec)


def _before_render(F):
    """the cards pose() made during frame() go to their place in the order (MODE '1')."""
    if not isinstance(SNAP, dict): return
    t0 = time.time()
    up = _N.pop("unposed", None)
    if up:                                                   # MODE 1 hid them; dry / OFF renders them at the origin
        _log(dict(kind="unposed", shot=_N["shot"], g=getattr(F, "g", None), mode=MODE, actors=up))
        print("STATE_RESET never-posed actors %s (%s): %s" % ("hidden" if MODE == "1" else "render-visible", _N["shot"],
                                                              sorted(up)), flush=True)
    try:
        ro = _order(SNAP, False, MODE == "1")
    except Exception as ex:
        import traceback; traceback.print_exc(); ro = ["ERROR %r" % ex]
    if ro:
        rec = dict(kind="render_order", shot=_N["shot"], g=getattr(F, "g", None), mode=MODE, object_order=ro,
                   t=round(time.time() - t0, 3))
        print("STATE_RESET order before render (%s): %s" % (_N["shot"], ro), flush=True)
        _log(rec)


# ================================================================================================ install
def install(st):
    """called by stage.py (DZ09_STATE_RESET set): wrap Stage.begin (restore) and Stage.render (object order), record the
    built pitch of every Act and the arguments of every place_work_lamp() call, hide never-posed invisible actors
    (Act.apply), fold a lazy sets.dress() into the snapshot (wrapped at begin(), once the module is loaded)."""
    global ST
    if getattr(st.Stage, "_sr_installed", False): return
    ST = st
    begin0 = st.Stage.begin

    def begin(self, shot):
        if MODE in ("1", "dry"): _reset(self, shot)
        return begin0(self, shot)
    st.Stage.begin = begin
    init0 = st.Act.__init__

    def init(self, *a, **k):
        init0(self, *a, **k)
        self._sr_pitch0 = self.a.pitch_override
    st.Act.__init__ = init
    apply0 = st.Act.apply

    def apply(self, cam):
        if not self.visible and not self.posed:              # never posed: proxy + contact sit at the origin
            vis = [o.name for o in self.a.objects if not o.hide_render]
            if vis: _N.setdefault("unposed", {})[self.name] = vis
            if MODE == "1":
                for o in self.a.objects:
                    if not o.hide_render: o.hide_render = True
                return
        return apply0(self, cam)
    st.Act.apply = apply
    render0 = st.Stage.render

    def render(self, *a, **k):
        _before_render(self)
        return render0(self, *a, **k)
    st.Stage.render = render
    B = st.B
    pwl0 = B.place_work_lamp

    def place_work_lamp(A, *args, **kw):
        _LAMP["last"] = (args, dict(kw))
        return pwl0(A, *args, **kw)
    B.place_work_lamp = place_work_lamp
    st.Stage._sr_installed = True
    print("STATE_RESET installed (mode %s)" % MODE, flush=True)
